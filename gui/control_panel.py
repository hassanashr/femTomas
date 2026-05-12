from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton
from PyQt6.QtCore import Qt

class ControlPanel(QWidget):
    def __init__(self, on_step, on_run, on_pause, on_reset):
        super().__init__()
        
        layout = QVBoxLayout()
        layout.addWidget(QLabel("CONTROL PANEL"))
        
        btn_layout = QHBoxLayout()
        
        btn_step = QPushButton("Step ▶")
        btn_step.clicked.connect(on_step)
        btn_layout.addWidget(btn_step)
        
        btn_run = QPushButton("Run ▶▶")
        btn_run.clicked.connect(on_run)
        btn_layout.addWidget(btn_run)
        
        btn_pause = QPushButton("Pause ⏸")
        btn_pause.clicked.connect(on_pause)
        btn_layout.addWidget(btn_pause)
        
        btn_reset = QPushButton("Reset")
        btn_reset.clicked.connect(on_reset)
        btn_layout.addWidget(btn_reset)
        
        layout.addLayout(btn_layout)
        
        self.cycle_label = QLabel("Cycle: 0")
        font = self.cycle_label.font()
        font.setPointSize(16)
        font.setBold(True)
        self.cycle_label.setFont(font)
        self.cycle_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.cycle_label)
        
        self.setLayout(layout)
        
    def update_cycle(self, cycle: int):
        self.cycle_label.setText(f"Cycle: {cycle}")
