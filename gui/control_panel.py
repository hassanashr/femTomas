import tkinter as tk
from tkinter import ttk

class ControlPanel(ttk.LabelFrame):
    def __init__(self, parent, on_step, on_run, on_pause, on_reset):
        super().__init__(parent, text="CONTROL PANEL")
        
        btn_frame = ttk.Frame(self)
        btn_frame.pack(padx=10, pady=10)
        
        ttk.Button(btn_frame, text="Step ▶", command=on_step).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Run ▶▶", command=on_run).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Pause ⏸", command=on_pause).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Reset", command=on_reset).pack(side=tk.LEFT, padx=5)
        
        self.cycle_label = ttk.Label(self, text="Cycle: 0", font=("Helvetica", 16, "bold"))
        self.cycle_label.pack(pady=5)
        
    def update_cycle(self, cycle: int):
        self.cycle_label.config(text=f"Cycle: {cycle}")
