from PyQt6.QtWidgets import QWidget, QGridLayout, QLabel

class MetricsPanel(QWidget):
    def __init__(self):
        super().__init__()
        layout = QGridLayout()
        layout.addWidget(QLabel("METRICS"), 0, 0, 1, 2)
        
        self.lbl_cycles = QLabel("Total Cycles: 0")
        layout.addWidget(self.lbl_cycles, 1, 0)
        
        self.lbl_instr = QLabel("Instructions Completed: 0")
        layout.addWidget(self.lbl_instr, 2, 0)
        
        self.lbl_ipc = QLabel("IPC: 0.00")
        layout.addWidget(self.lbl_ipc, 3, 0)
        
        self.lbl_branches = QLabel("Branch Count: 0")
        layout.addWidget(self.lbl_branches, 1, 1)
        
        self.lbl_mispred = QLabel("Mispredictions: 0")
        layout.addWidget(self.lbl_mispred, 2, 1)
        
        self.lbl_mispred_pct = QLabel("Misprediction %: N/A")
        layout.addWidget(self.lbl_mispred_pct, 3, 1)
        
        self.setLayout(layout)
        
    def update_metrics(self, metrics, total_cycles):
        self.lbl_cycles.setText(f"Total Cycles: {total_cycles}")
        self.lbl_instr.setText(f"Instructions Completed: {metrics.instructions_completed}")
        
        ipc = metrics.instructions_completed / total_cycles if total_cycles > 0 else 0.0
        self.lbl_ipc.setText(f"IPC: {ipc:.2f}")
        
        self.lbl_branches.setText(f"Branch Count: {metrics.branch_count}")
        self.lbl_mispred.setText(f"Mispredictions: {metrics.mispredictions}")
        
        pct = (metrics.mispredictions / metrics.branch_count * 100) if metrics.branch_count > 0 else 0.0
        self.lbl_mispred_pct.setText(f"Misprediction %: {pct:.1f}%" if metrics.branch_count > 0 else "Misprediction %: N/A")
