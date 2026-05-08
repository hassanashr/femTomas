import tkinter as tk
from tkinter import ttk

class MemPanel(ttk.LabelFrame):
    def __init__(self, parent):
        super().__init__(parent, text="MEMORY VIEWER")
        self.tree = ttk.Treeview(self, columns=("Address", "Value"), show="headings", height=8)
        self.tree.heading("Address", text="Address")
        self.tree.heading("Value", text="Value (hex/dec)")
        self.tree.column("Address", width=80)
        self.tree.column("Value", width=120)
        self.tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
    def update_mem(self, mem_data):
        self.tree.delete(*self.tree.get_children())
        # Sort and display existing memory
        for addr in sorted(mem_data.keys()):
            val = mem_data[addr]
            hex_val = f"0x{val:04X}"
            self.tree.insert("", "end", values=(addr, f"{hex_val} ({val})"))
