import tkinter as tk
from tkinter import ttk

class TimingTable(ttk.LabelFrame):
    def __init__(self, parent, color_changed):
        super().__init__(parent, text="TIMING TABLE")
        self.color_changed = color_changed
        
        cols = ("#", "Instruction", "Issued", "Exec Start", "Exec End", "Write")
        self.tree = ttk.Treeview(self, columns=cols, show="headings", height=10)
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=80 if c != "Instruction" else 150, anchor="center")
            
        self.tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.tree.tag_configure("changed", background=self.color_changed)
        
        self.prev_records = {} # Keep track of last state to detect changes
        
    def update_timing(self, records):
        self.tree.delete(*self.tree.get_children())
        for r in records:
            vals = (
                r.cycle_issue,
                r.cycle_exec_start,
                r.cycle_exec_end,
                r.cycle_write
            )
            
            # Simple change detection
            changed = False
            if r.instr_index in self.prev_records:
                if self.prev_records[r.instr_index] != vals:
                    changed = True
            else:
                if any(v is not None for v in vals): changed = True
                
            self.prev_records[r.instr_index] = vals
            tags = ("changed",) if changed else ()
            
            self.tree.insert("", "end", values=(
                r.instr_index,
                r.instr_text,
                r.cycle_issue if r.cycle_issue is not None else "",
                r.cycle_exec_start if r.cycle_exec_start is not None else "",
                r.cycle_exec_end if r.cycle_exec_end is not None else "",
                r.cycle_write if r.cycle_write is not None else ""
            ), tags=tags)
            
        if records:
            # Autoscroll to bottom slightly if large
            last_item = self.tree.get_children()[-1]
            self.tree.see(last_item)
