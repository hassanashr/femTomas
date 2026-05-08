import tkinter as tk
from tkinter import ttk

class MetricsPanel(ttk.LabelFrame):
    def __init__(self, parent):
        super().__init__(parent, text="METRICS")
        
        self.lbl_cycles = ttk.Label(self, text="Total Cycles: 0")
        self.lbl_cycles.grid(row=0, column=0, sticky=tk.W, padx=10, pady=5)
        
        self.lbl_instr = ttk.Label(self, text="Instructions Completed: 0")
        self.lbl_instr.grid(row=1, column=0, sticky=tk.W, padx=10, pady=5)
        
        self.lbl_ipc = ttk.Label(self, text="IPC: 0.00")
        self.lbl_ipc.grid(row=2, column=0, sticky=tk.W, padx=10, pady=5)
        
        self.lbl_branches = ttk.Label(self, text="Branch Count: 0")
        self.lbl_branches.grid(row=0, column=1, sticky=tk.W, padx=10, pady=5)
        
        self.lbl_mispred = ttk.Label(self, text="Mispredictions: 0")
        self.lbl_mispred.grid(row=1, column=1, sticky=tk.W, padx=10, pady=5)
        
        self.lbl_mispred_pct = ttk.Label(self, text="Misprediction %: N/A")
        self.lbl_mispred_pct.grid(row=2, column=1, sticky=tk.W, padx=10, pady=5)
        
    def update_metrics(self, metrics, total_cycles):
        self.lbl_cycles.config(text=f"Total Cycles: {total_cycles}")
        self.lbl_instr.config(text=f"Instructions Completed: {metrics.instructions_completed}")
        
        ipc = metrics.instructions_completed / total_cycles if total_cycles > 0 else 0.0
        self.lbl_ipc.config(text=f"IPC: {ipc:.2f}")
        
        self.lbl_branches.config(text=f"Branch Count: {metrics.branch_count}")
        self.lbl_mispred.config(text=f"Mispredictions: {metrics.mispredictions}")
        
        pct = (metrics.mispredictions / metrics.branch_count * 100) if metrics.branch_count > 0 else 0.0
        self.lbl_mispred_pct.config(text=f"Misprediction %: {pct:.1f}%" if metrics.branch_count > 0 else "Misprediction %: N/A")
