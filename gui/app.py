import tkinter as tk
from tkinter import ttk, messagebox
from core.processor import Processor
from core.memory import Memory
from core.isa import parse_program, ParseError

from gui.input_panel import InputPanel
from gui.control_panel import ControlPanel
from gui.timing_table import TimingTable
from gui.rs_panel import RSPanel
from gui.reg_panel import RegPanel
from gui.mem_panel import MemPanel
from gui.metrics_panel import MetricsPanel

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("femTomas — Tomasulo Algorithm Simulator")
        self.geometry("1400x900")
        
        # Color constants
        self.COLOUR_BUSY     = "#dbeafe"
        self.COLOUR_CHANGED  = "#dcfce7"
        self.COLOUR_WAITING  = "#fef9c3"
        self.COLOUR_COMPLETE = "#f0fdf4"
        self.COLOUR_ERROR    = "#fee2e2"
        
        self.processor = None
        self.running = False
        
        try:
            self._setup_ui()
        except Exception as e:
            print(f"Error starting UI layout: {e}")

    def _setup_ui(self):
        # Layout Frames
        top_frame = ttk.Frame(self)
        top_frame.pack(fill=tk.X, padx=10, pady=5)
        
        mid1_frame = ttk.Frame(self)
        mid1_frame.pack(fill=tk.X, padx=10, pady=5)
        
        mid2_frame = ttk.Frame(self)
        mid2_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        bottom_frame = ttk.Frame(self)
        bottom_frame.pack(fill=tk.X, padx=10, pady=5)

        # Populate top_frame
        self.input_panel = InputPanel(top_frame, self.load_program)
        self.input_panel.pack(side=tk.LEFT, fill=tk.Y)
        
        self.control_panel = ControlPanel(top_frame, self.step, self.run_sim, self.pause, self.reset)
        self.control_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10)

        # Populate mid1_frame
        self.timing_table = TimingTable(mid1_frame, self.COLOUR_CHANGED)
        self.timing_table.pack(fill=tk.BOTH, expand=True)

        # Populate mid2_frame
        self.rs_panel = RSPanel(mid2_frame, self.COLOUR_BUSY)
        self.rs_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        self.reg_panel = RegPanel(mid2_frame, self.COLOUR_WAITING, self.COLOUR_CHANGED)
        self.reg_panel.pack(side=tk.LEFT, fill=tk.Y, padx=10)

        # Populate bottom_frame
        self.mem_panel = MemPanel(bottom_frame)
        self.mem_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        self.metrics_panel = MetricsPanel(bottom_frame)
        self.metrics_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10)

    def load_program(self, code_lines, start_pc, mem_data):
        try:
            program = parse_program(code_lines, start_pc)
            memory = Memory()
            for addr, val in mem_data.items():
                memory.write(addr, val)
                
            self.processor = Processor(program, memory)
            self.update_gui()
            messagebox.showinfo("Success", "Program loaded successfully!")
        except ParseError as pe:
            messagebox.showerror("Parse Error", str(pe))

    def step(self):
        if not self.processor:
            return
        if self.processor.is_done():
            messagebox.showinfo("Done", "Simulation has completed.")
            return
            
        try:
            self.processor.step()
            self.update_gui()
        except Exception as e:
            messagebox.showerror("Simulation Error", str(e))
            self.pause()

    def run_sim(self):
        if not self.processor or self.processor.is_done():
            return
        self.running = True
        self._run_loop()
        
    def _run_loop(self):
        if self.running and not self.processor.is_done():
            self.step()
            self.after(200, self._run_loop)
        elif self.processor.is_done() and self.running:
            self.running = False
            messagebox.showinfo("Done", "Simulation finished to completion.")

    def pause(self):
        self.running = False

    def reset(self):
        self.pause()
        self.processor = None
        self.input_panel._load() # trigger reload
        
    def update_gui(self):
        snap = self.processor.get_state_snapshot()
        self.control_panel.update_cycle(snap.cycle)
        self.timing_table.update_timing(snap.timing_records)
        self.rs_panel.update_rs(snap.rs_entries)
        self.reg_panel.update_regs(snap.register_file)
        self.mem_panel.update_mem(snap.memory.data)
        self.metrics_panel.update_metrics(snap.metrics, snap.cycle)

def launch_gui():
    app = App()
    app.mainloop()
