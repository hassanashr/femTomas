from dataclasses import dataclass
from enum import Enum, auto
from typing import Optional

class Opcode(Enum):
    LOAD  = auto()
    STORE = auto()
    BEQ   = auto()
    CALL  = auto()
    RET   = auto()
    ADD   = auto()
    SUB   = auto()
    AND   = auto()
    MUL   = auto()

@dataclass
class Instruction:
    opcode: Opcode
    rd: Optional[int] = None   # destination register index (0-7), None if no dest
    rs1: Optional[int] = None  # first source register index
    rs2: Optional[int] = None  # second source register index
    imm: Optional[int] = None  # immediate / offset value
    label: Optional[int] = None  # for CALL (absolute target or offset)
    original_text: str = ""    # raw assembly text for display
    pc: int = 0                # address this instruction was assembled at

class ParseError(Exception):
    def __init__(self, message: str, line_number: int):
        super().__init__(f"Line {line_number}: {message}")
        self.line_number = line_number

def parse_program(lines: list[str], start_pc: int = 0) -> list[Instruction]:
    """Parse assembly lines into Instruction objects."""
    import re
    instructions = []
    labels = {}
    
    # First pass: find labels and clean lines
    cleaned_lines = []
    current_pc = start_pc
    for line_num, line in enumerate(lines, start=1):
        # Strip comments
        line = line.split('#')[0].split(';')[0].strip()
        if not line:
            continue
            
        # Check for label
        if ':' in line:
            parts = line.split(':', 1)
            label = parts[0].strip()
            labels[label] = current_pc
            line = parts[1].strip()
            if not line:
                continue
                
        cleaned_lines.append((line_num, current_pc, line))
        current_pc += 1

    # Second pass: parse instructions
    for line_num, pc, line in cleaned_lines:
        parts = line.replace(',', ' ').split()
        if not parts: continue
        
        op_str = parts[0].upper()
        try:
            opcode = Opcode[op_str]
        except KeyError:
            raise ParseError(f"Unknown opcode: {op_str}", line_num)
            
        def parse_reg(reg_str: str) -> int:
            reg_str = reg_str.strip().upper()
            if not reg_str.startswith('R') or not reg_str[1:].isdigit():
                raise ParseError(f"Invalid register: {reg_str}", line_num)
            return int(reg_str[1:])
            
        instr = Instruction(opcode=opcode, original_text=line, pc=pc)
        
        try:
            if opcode in [Opcode.ADD, Opcode.SUB, Opcode.AND, Opcode.MUL]:
                if len(parts) != 4: raise ParseError("Expected 3 registers", line_num)
                instr.rd = parse_reg(parts[1])
                instr.rs1 = parse_reg(parts[2])
                instr.rs2 = parse_reg(parts[3])
                
            elif opcode == Opcode.LOAD or opcode == Opcode.STORE:
                if len(parts) != 3: raise ParseError("Expected 2 operands", line_num)
                reg_a = parse_reg(parts[1])
                mem_op = parts[2]
                
                # Parse offset(rB) or (rB)
                match = re.match(r"^(-?\d+)?\((r\d+|R\d+)\)$", mem_op)
                if not match: raise ParseError("Invalid memory operand", line_num)
                
                offset_str, base_reg_str = match.groups()
                offset = int(offset_str) if offset_str else 0
                
                if opcode == Opcode.LOAD:
                    instr.rd = reg_a
                    instr.rs1 = parse_reg(base_reg_str)
                    instr.imm = offset
                else: 
                    instr.rs1 = parse_reg(base_reg_str)  # base
                    instr.rs2 = reg_a                    # value to store
                    instr.imm = offset
                    
            elif opcode == Opcode.BEQ:
                if len(parts) != 4: raise ParseError("Expected 3 operands", line_num)
                instr.rs1 = parse_reg(parts[1])
                instr.rs2 = parse_reg(parts[2])
                target = parts[3]
                if target in labels:
                    instr.imm = labels[target] - (pc + 1)
                else:
                    instr.imm = int(target)
                    
            elif opcode == Opcode.CALL:
                if len(parts) != 2: raise ParseError("Expected 1 operand", line_num)
                target = parts[1]
                if target in labels:
                    instr.label = labels[target] - (pc + 1)
                else:
                    instr.label = int(target)
                    
            elif opcode == Opcode.RET:
                if len(parts) != 1: raise ParseError("Expected 0 operands", line_num)
                
        except Exception as e:
            if isinstance(e, ParseError): raise e
            raise ParseError(f"Syntax error: {str(e)}", line_num)
            
        instructions.append(instr)
        
    return instructions
