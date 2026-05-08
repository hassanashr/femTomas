from copy import deepcopy
from dataclasses import dataclass, field
from typing import Optional
from core.isa import Instruction, Opcode
from core.registers import RegisterFile
from core.memory import Memory
from core.reservation import RSEntry
from core.functional_units import FUType, HW_CONFIG, get_fu_type
from core.metrics import Metrics

@dataclass
class TimingRecord:
    instr_index: int
    instr_text:  str
    cycle_issue:      Optional[int] = None
    cycle_exec_start: Optional[int] = None
    cycle_exec_end:   Optional[int] = None
    cycle_write:      Optional[int] = None

@dataclass
class ProcessorSnapshot:
    cycle: int
    rs_entries: list[RSEntry]
    register_file: RegisterFile
    memory: "Memory"
    timing_records: list["TimingRecord"]
    metrics: "Metrics"
    issue_pointer: int

class Processor:
    def __init__(self, program: list[Instruction], memory: "Memory"):
        self.program       = program
        self.memory        = memory
        self.reg_file      = RegisterFile()
        self.cycle         = 0
        self.issue_pointer = 0
        self.rs_entries: list[RSEntry] = self._build_rs_entries()
        self.timing: list[TimingRecord] = [
            TimingRecord(i, instr.original_text)
            for i, instr in enumerate(program)
        ]
        self.metrics = Metrics()
        self._done   = False

    def _build_rs_entries(self) -> list[RSEntry]:
        """Instantiate all reservation stations from HW_CONFIG."""
        entries = []
        for fu_type, cfg in HW_CONFIG.items():
            prefix = fu_type.name[:3]   # e.g. "LOA", "ADD"
            for i in range(1, cfg.num_stations + 1):
                entries.append(RSEntry(
                    name=f"{prefix}{i}",
                    fu_type=fu_type,
                    exec_cycles_total=cfg.exec_cycles,
                ))
        return entries

    def is_done(self) -> bool:
        return self._done

    def step(self) -> ProcessorSnapshot:
        """Advance simulation by exactly one clock cycle."""
        if self._done: return self.get_state_snapshot()
        self.cycle += 1
        self._stage_write()
        self._stage_execute()
        self._stage_issue()
        self._check_done()
        return self.get_state_snapshot()

    def run_to_completion(self) -> ProcessorSnapshot:
        """Run until done. Returns final snapshot."""
        while not self._done:
            self.step()
        return self.get_state_snapshot()

    def _stage_write(self):
        # 1. Collect all instructions that finished execution this cycle or earlier
        # and are waiting to write. 
        # For non-store: they broadcast on CDB (only 1 per cycle, oldest wins).
        # For store: they write to memory if value is ready (store_tag is None). Address is ready since execute ended.
        
        # Separate ready-to-write candidates
        cdb_candidates = []
        store_candidates = []
        
        for rs in self.rs_entries:
            if rs.busy and rs.exec_cycles_remaining == 0:
                if rs.op == Opcode.STORE.name:
                    if rs.store_tag is None:
                        store_candidates.append(rs)
                else:
                    cdb_candidates.append(rs)
                    
        # Sort by program order (instr_index) to favor older instructions
        cdb_candidates.sort(key=lambda r: r.instr_index if r.instr_index is not None else 999999)
        store_candidates.sort(key=lambda r: r.instr_index if r.instr_index is not None else 999999)
        
        # Process the single CDB broadcast
        if cdb_candidates:
            winner = cdb_candidates[0]
            val = winner.result
            tag = winner.name
            
            # Broadcast to other RS
            for rs in self.rs_entries:
                if rs.busy:
                    if rs.qj == tag:
                        rs.vj = val
                        rs.qj = None
                    if rs.qk == tag:
                        rs.vk = val
                        rs.qk = None
                    if rs.store_tag == tag:
                        rs.store_val = val
                        rs.store_tag = None
                        
            # Write to Register File
            if winner.dest_reg is not None:
                self.reg_file.write(winner.dest_reg, val, tag)
                
            # Finish up winner
            winner.busy = False
            if winner.instr_index is not None:
                self.timing[winner.instr_index].cycle_write = self.cycle
            self.metrics.instructions_completed += 1
            
        # Process STORE writes (does not use CDB, can happen in parallel according to spec, but usually 1 mem port. Spec only mentions "STORE does not broadcast...". Let's allow all ready stores to commit for simplicity, or 1 per cycle? "A STORE can only enter the write... Record cycle_write when the store commits... Mark RS as not busy")
        # Let's commit all ready stores (or just limit to 1 if we assume 1 memory port)
        for store_entry in store_candidates:
            self.memory.write(store_entry.addr, store_entry.store_val)
            store_entry.busy = False
            if store_entry.instr_index is not None:
                self.timing[store_entry.instr_index].cycle_write = self.cycle
            self.metrics.instructions_completed += 1

    def _stage_execute(self):
        for rs in self.rs_entries:
            if not rs.busy: continue
            
            # Check if ready to start executing
            if rs.exec_cycles_remaining == rs.exec_cycles_total:
                # Need all operands
                op_ready = (rs.qj is None and rs.qk is None)
                
                # Check load-store hazards for LOAD
                if rs.op == Opcode.LOAD.name:
                    my_addr = (rs.vj + (rs.imm or 0)) & 0xFFFF if rs.vj is not None else None
                    hazard = False
                    for other in self.rs_entries:
                        if other.busy and other.op == Opcode.STORE.name and other.instr_index is not None and rs.instr_index is not None and other.instr_index < rs.instr_index:
                            # older store
                            if other.addr is None:
                                hazard = True
                                break
                            if my_addr is not None and other.addr == my_addr:
                                hazard = True
                                break
                    if hazard:
                        op_ready = False
                        
                if op_ready:
                    if rs.instr_index is not None:
                        self.timing[rs.instr_index].cycle_exec_start = self.cycle
                    # actually compute addr for LOAD/STORE right away to resolve hazards for younger loads
                    if rs.op in (Opcode.LOAD.name, Opcode.STORE.name):
                        rs.addr = ((rs.vj or 0) + (rs.imm or 0)) & 0xFFFF
                        
                    # transition to "executing"
                    rs.exec_cycles_remaining -= 1
                    # If 0 cycle instruction (not common but possible), handled below
            
            elif rs.exec_cycles_remaining > 0:
                rs.exec_cycles_remaining -= 1
                
            # If execution just finished
            if rs.exec_cycles_remaining == 0 and sum(1 for c in str(rs.result)) > -1: # check if already finished by seeing if result is None? No, use execution cycles
                if rs.result is None: # compute only once
                    if rs.instr_index is not None:
                        self.timing[rs.instr_index].cycle_exec_end = self.cycle
                    
                    # Compute result
                    op = rs.op
                    if op == Opcode.ADD.name:
                        rs.result = ((rs.vj or 0) + (rs.vk or 0)) & 0xFFFF
                    elif op == Opcode.SUB.name:
                        rs.result = ((rs.vj or 0) - (rs.vk or 0)) & 0xFFFF
                    elif op == Opcode.AND.name:
                        rs.result = ((rs.vj or 0) & (rs.vk or 0)) & 0xFFFF
                    elif op == Opcode.MUL.name:
                        rs.result = ((rs.vj or 0) * (rs.vk or 0)) & 0xFFFF
                    elif op == Opcode.LOAD.name:
                        rs.result = self.memory.read(rs.addr or 0)
                    elif op == Opcode.BEQ.name:
                        taken = (rs.vj == rs.vk)
                        rs.result = 1 if taken else 0
                        
                        # Handle misprediction
                        if taken:
                            self.metrics.mispredictions += 1
                            target_pc = (self.program[rs.instr_index].pc + 1 + (rs.imm or 0)) & 0xFFFF if rs.instr_index is not None else 0
                            
                            # Flush all issued instructions AFTER this branch
                            for other_rs in self.rs_entries:
                                if other_rs.busy and other_rs.instr_index is not None and rs.instr_index is not None and other_rs.instr_index > rs.instr_index:
                                    if self.timing[other_rs.instr_index].cycle_exec_start is None:
                                        # Has not started execution -> flush
                                        other_rs.busy = False
                                        # Clear their timing records and register Qi updates
                                        # (Technically, register renaming needs snapshot restoration or walking back,
                                        # let's just clear Qi if it points to flushed RS)
                                        for i in range(8):
                                            if self.reg_file.qi[i] == other_rs.name:
                                                self.reg_file.qi[i] = None
                                                
                            # Update issue pointer to the branch target
                            # find instruction with pc == target_pc
                            new_issue_ptr = len(self.program)
                            for idx, inst in enumerate(self.program):
                                if inst.pc == target_pc:
                                    new_issue_ptr = idx
                                    break
                            self.issue_pointer = new_issue_ptr
                            
                    elif op == Opcode.CALL.name:
                        rs.result = (self.program[rs.instr_index].pc + 1) & 0xFFFF if rs.instr_index is not None else 0
                    elif op == Opcode.RET.name:
                        # jump to vj
                        new_issue_ptr = len(self.program)
                        for idx, inst in enumerate(self.program):
                            if inst.pc == (rs.vj or 0):
                                new_issue_ptr = idx
                                break
                        self.issue_pointer = new_issue_ptr
                        rs.result = 0

                    elif op == Opcode.STORE.name:
                        rs.result = 0 # No result

    def _stage_issue(self):
        if self.issue_pointer >= len(self.program):
            return
            
        instr = self.program[self.issue_pointer]
        fu_req = get_fu_type(instr.opcode)
        
        # Find free RS
        free_rs = None
        for rs in self.rs_entries:
            if rs.fu_type == fu_req and not rs.busy:
                free_rs = rs
                break
                
        if free_rs is None:
            return  # stall
            
        # Issue
        free_rs.busy = True
        free_rs.op = instr.opcode.name
        free_rs.instr_index = self.issue_pointer
        free_rs.exec_cycles_remaining = free_rs.exec_cycles_total
        free_rs.result = None
        free_rs.addr = None
        free_rs.vj = None
        free_rs.vk = None
        free_rs.qj = None
        free_rs.qk = None
        free_rs.dest_reg = None
        free_rs.imm = instr.imm if instr.imm is not None else instr.label
        free_rs.store_val = None
        free_rs.store_tag = None
        
        self.timing[self.issue_pointer].cycle_issue = self.cycle
        
        if instr.opcode in (Opcode.ADD, Opcode.SUB, Opcode.AND, Opcode.MUL):
            v, q = self.reg_file.read(instr.rs1 or 0)
            if q is None: free_rs.vj = v
            else: free_rs.qj = q
            
            v, q = self.reg_file.read(instr.rs2 or 0)
            if q is None: free_rs.vk = v
            else: free_rs.qk = q
            
            free_rs.dest_reg = instr.rd
            if instr.rd is not None:
                self.reg_file.qi[instr.rd] = free_rs.name
            
        elif instr.opcode == Opcode.LOAD:
            v, q = self.reg_file.read(instr.rs1 or 0)
            if q is None: free_rs.vj = v
            else: free_rs.qj = q
            
            free_rs.dest_reg = instr.rd
            if instr.rd is not None:
                self.reg_file.qi[instr.rd] = free_rs.name
            
        elif instr.opcode == Opcode.STORE:
            v, q = self.reg_file.read(instr.rs1 or 0) # base
            if q is None: free_rs.vj = v
            else: free_rs.qj = q
            
            v, q = self.reg_file.read(instr.rs2 or 0) # value
            if q is None: free_rs.store_val = v
            else: free_rs.store_tag = q
            
        elif instr.opcode == Opcode.BEQ:
            v, q = self.reg_file.read(instr.rs1 or 0)
            if q is None: free_rs.vj = v
            else: free_rs.qj = q
            
            v, q = self.reg_file.read(instr.rs2 or 0)
            if q is None: free_rs.vk = v
            else: free_rs.qk = q
            
            self.metrics.branch_count += 1
            
        elif instr.opcode == Opcode.CALL:
            free_rs.dest_reg = 1
            self.reg_file.qi[1] = free_rs.name
            
        elif instr.opcode == Opcode.RET:
            v, q = self.reg_file.read(1) # reads R1
            if q is None: free_rs.vj = v
            else: free_rs.qj = q
            
        self.issue_pointer += 1

    def _check_done(self):
        all_rs_empty = all(not rs.busy for rs in self.rs_entries)
        if self.issue_pointer >= len(self.program) and all_rs_empty:
            self._done = True

    def get_state_snapshot(self) -> ProcessorSnapshot:
        return ProcessorSnapshot(
            cycle          = self.cycle,
            rs_entries     = deepcopy(self.rs_entries),
            register_file  = deepcopy(self.reg_file),
            memory         = deepcopy(self.memory),
            timing_records = deepcopy(self.timing),
            metrics        = deepcopy(self.metrics),
            issue_pointer  = self.issue_pointer,
        )
