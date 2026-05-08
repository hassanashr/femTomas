import tkinter as tk
from tkinter import ttk

class RSPanel(ttk.LabelFrame):
    def __init__(self, parent, color_busy):
        super().__init__(parent, text="RESERVATION STATIONS")
        self.color_busy = color_busy
        
        cols = ("Name", "Busy", "Op", "Vj", "Vk", "Qj", "Qk", "Dest", "Imm", "ExecLeft")
        self.tree = ttk.Treeview(self, columns=cols, show="headings", height=15)
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=70, anchor="center")
            
        self.tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.tree.tag_configure("busy", background=self.color_busy)
        
    def update_rs(self, rs_entries):
        self.tree.delete(*self.tree.get_children())
        for rs in rs_entries:
            tags = ("busy",) if rs.busy else ()
            self.tree.insert("", "end", values=(
                rs.name,
                "YES" if rs.busy else "NO",
                rs.op if rs.busy else "",
                rs.vj if rs.vj is not None else "",
                rs.vk if rs.vk is not None else "",
                rs.qj if rs.qj is not None else "",
                rs.qk if rs.qk is not None else "",
                rs.dest_reg if rs.dest_reg is not None else "",
                rs.imm if rs.imm is not None else "",
                rs.exec_cycles_remaining if rs.busy else ""
            ), tags=tags)
