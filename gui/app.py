import sys
from PyQt6.QtWidgets import QApplication, QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QMessageBox
from PyQt6.QtCore import QTimer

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

class App(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("femTomas — Tomasulo Algorithm Simulator")
        self.resize(1400, 900)
        
        # Color constants
        self.COLOUR_BUSY     = "#dbeafe"
        self.COLOUR_CHANGED  = "#dcfce7"
        self.COLOUR_WAITING  = "#fef9c3"
        self.COLOUR_COMPLETE = "#f0fdf4"
        self.COLOUR_ERROR    = "#fee2e2"
        
        self.processor = None
        self.running = False
        
        self.timer = QTimer()
        self.timer.timeout.connect(self._run_loop_step)
        
        self._setup_ui()

    def _setup_ui(self):
        main_widget = QWidget()
        main_layout = QVBoxLayout()
        
        top_layout = QHBoxLayout()
        self.input_panel = InputPanel(self.load_program)
        top_layout.addWidget(self.input_panel, 1)
        
        self.control_panel = ControlPanel(self.step, self.run_sim, self.pause, self.reset)
        top_layout.addWidget(self.control_panel, 2)
        
        main_layout.addLayout(top_layout)
        
        self.timing_table = TimingTable(self.COLOUR_CHANGED)
        main_layout.addWidget(self.timing_table)
        
        mid_layout = QHBoxLayout()
        self.rs_panel = RSPanel(self.COLOUR_BUSY)
        mid_layout.addWidget(self.rs_panel, 2)
        
        self.reg_panel = RegPanel(self.COLOUR_WAITING, self.COLOUR_CHANGED)
        mid_layout.addWidget(self.reg_panel, 1)
        
        main_layout.addLayout(mid_layout)
        
        bottom_layout = QHBoxLayout()
        self.mem_panel = MemPanel()
        bottom_layout.addWidget(self.mem_panel, 1)
        
        self.metrics_panel = MetricsPanel()
        bottom_layout.addWidget(self.metrics_panel, 1)
        
        main_layout.addLayout(bottom_layout)
        
        main_widget.setLayout(main_layout)
        self.setCentralWidget(main_widget)

    def load_program(self, code_lines, start_pc, mem_data):
        try:
            program = parse_program(code_lines, start_pc)
            memory = Memory()
            for addr, val in mem_data.items():
                memory.write(addr, val)
                
            self.processor = Processor(program, memory)
            self.update_gui()
            QMessageBox.information(self, "Success", "Program loaded successfully!")
        except ParseError as pe:
            QMessageBox.critical(self, "Parse Error", str(pe))

    def step(self):
        if not self.processor:
            return
        if self.processor.is_done():
            self.pause()
            QMessageBox.information(self, "Done", "Simulation has completed.")
            return
            
        try:
            self.processor.step()
            self.update_gui()
        except Exception as e:
            QMessageBox.critical(self, "Simulation Error", str(e))
            self.pause()

    def run_sim(self):
        if not self.processor or self.processor.is_done():
            return
        self.running = True
        self.timer.start(200) # 200 ms interval
        
    def _run_loop_step(self):
        if self.running and not self.processor.is_done():
            self.step()
        elif self.processor.is_done() and self.running:
            self.pause()
            QMessageBox.information(self, "Done", "Simulation finished to completion.")

    def pause(self):
        self.running = False
        self.timer.stop()

    def reset(self):
        self.pause()
        self.processor = None
        self.input_panel._load()
        
    def update_gui(self):
        snap = self.processor.get_state_snapshot()
        self.control_panel.update_cycle(snap.cycle)
        self.timing_table.update_timing(snap.timing_records)
        self.rs_panel.update_rs(snap.rs_entries)
        self.reg_panel.update_regs(snap.register_file)
        self.mem_panel.update_mem(snap.memory.data)
        self.metrics_panel.update_metrics(snap.metrics, snap.cycle)

def launch_gui():
    app_inst = QApplication(sys.argv)
    window = App()
    window.show()
    sys.exit(app_inst.exec())
