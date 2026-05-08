import tkinter as tk
from tkinter import ttk

class InputPanel(ttk.LabelFrame):
    def __init__(self, parent, on_load_callback):
        super().__init__(parent, text="INPUT PANEL")
        self.on_load_callback = on_load_callback
        
        # Text area for assembly
        self.text_area = tk.Text(self, width=40, height=15, font=("Courier", 10))
        self.text_area.grid(row=0, column=0, rowspan=4, padx=5, pady=5)
        
        # Start PC
        ttk.Label(self, text="Start PC:").grid(row=0, column=1, sticky=tk.W, padx=5)
        self.pc_var = tk.IntVar(value=0)
        self.pc_spin = ttk.Spinbox(self, from_=0, to=65535, textvariable=self.pc_var, width=8)
        self.pc_spin.grid(row=0, column=2, sticky=tk.W, padx=5)
        
        # Memory init table
        self.mem_tree = ttk.Treeview(self, columns=("Address", "Value"), show="headings", height=6)
        self.mem_tree.heading("Address", text="Address")
        self.mem_tree.heading("Value", text="Value")
        self.mem_tree.column("Address", width=80)
        self.mem_tree.column("Value", width=80)
        self.mem_tree.grid(row=1, column=1, columnspan=2, padx=5, pady=5)
        
        btn_frame = ttk.Frame(self)
        btn_frame.grid(row=2, column=1, columnspan=2)
        
        ttk.Label(btn_frame, text="Addr:").pack(side=tk.LEFT)
        self.addr_var = tk.StringVar()
        ttk.Entry(btn_frame, textvariable=self.addr_var, width=6).pack(side=tk.LEFT, padx=2)
        
        ttk.Label(btn_frame, text="Val:").pack(side=tk.LEFT)
        self.val_var = tk.StringVar()
        ttk.Entry(btn_frame, textvariable=self.val_var, width=6).pack(side=tk.LEFT, padx=2)
        
        ttk.Button(btn_frame, text="Set", command=self._set_row, width=4).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Del Selected", command=self._del_row).pack(side=tk.LEFT, padx=4)
        
        # Load Button
        ttk.Button(self, text="Load Program", command=self._load).grid(row=3, column=1, columnspan=2, pady=10)

    def _set_row(self):
        addr_str = self.addr_var.get().strip()
        val_str = self.val_var.get().strip()
        if not addr_str or not val_str:
            return
        try:
            addr = int(addr_str)
            val = int(val_str)
        except ValueError:
            return # Ignore invalid inputs
            
        # Check if address already exists in the table to update it
        for item in self.mem_tree.get_children():
            row_addr = int(self.mem_tree.item(item, "values")[0])
            if row_addr == addr:
                self.mem_tree.item(item, values=(addr, val))
                return
                
        # If it doesn't exist, insert new row
        self.mem_tree.insert("", "end", values=(addr, val))
        
    def _del_row(self):
        selected = self.mem_tree.selection()
        if selected:
            self.mem_tree.delete(selected[0])

    def _load(self):
        code = self.text_area.get("1.0", tk.END).strip().split('\n')
        start_pc = self.pc_var.get()
        mem_data = {}
        for item in self.mem_tree.get_children():
            v = self.mem_tree.item(item, "values")
            try:
                mem_data[int(v[0])] = int(v[1])
            except ValueError:
                pass
        self.on_load_callback(code, start_pc, mem_data)
