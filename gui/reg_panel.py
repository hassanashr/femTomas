import tkinter as tk
from tkinter import ttk

class RegPanel(ttk.LabelFrame):
    def __init__(self, parent, color_waiting, color_changed):
        super().__init__(parent, text="REGISTER FILE")
        self.color_waiting = color_waiting
        self.color_changed = color_changed
        self.prev_vals = [0] * 8
        
        self.tree = ttk.Treeview(self, columns=("Reg", "Value", "Qi"), show="headings", height=9)
        self.tree.heading("Reg", text="Reg")
        self.tree.heading("Value", text="Value (hex/dec)")
        self.tree.heading("Qi", text="Qi")
        self.tree.column("Reg", width=50)
        self.tree.column("Value", width=120)
        self.tree.column("Qi", width=80)
        self.tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.tree.tag_configure("waiting", background=self.color_waiting)
        self.tree.tag_configure("changed", background=self.color_changed)
        
    def update_regs(self, reg_file):
        self.tree.delete(*self.tree.get_children())
        for i in range(8):
            val = reg_file.values[i]
            qi = reg_file.qi[i]
            
            tags = ()
            if qi is not None:
                tags = ("waiting",)
            elif val != self.prev_vals[i]:
                tags = ("changed",)
                
            self.prev_vals[i] = val
            hex_val = f"0x{val:04X}"
            self.tree.insert("", "end", values=(f"R{i}", f"{hex_val} ({val})", qi if qi else ""), tags=tags)
