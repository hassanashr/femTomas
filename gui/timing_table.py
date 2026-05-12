from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QTableWidget, QTableWidgetItem, QHeaderView
from PyQt6.QtGui import QColor

class TimingTable(QWidget):
    def __init__(self, color_changed):
        super().__init__()
        self.color_changed = QColor(color_changed)
        
        layout = QVBoxLayout()
        layout.addWidget(QLabel("TIMING TABLE"))
        
        cols = ["#", "Instruction", "Issued", "Exec Start", "Exec End", "Write"]
        self.tree = QTableWidget(0, len(cols))
        self.tree.setHorizontalHeaderLabels(cols)
        self.tree.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.tree)
        
        self.setLayout(layout)
        self.prev_records = {}
        
    def update_timing(self, records):
        self.tree.setRowCount(0)
        for r in records:
            vals = (
                r.cycle_issue,
                r.cycle_exec_start,
                r.cycle_exec_end,
                r.cycle_write
            )
            
            changed = False
            if r.instr_index in self.prev_records:
                if self.prev_records[r.instr_index] != vals:
                    changed = True
            else:
                if any(v is not None for v in vals): changed = True
                
            self.prev_records[r.instr_index] = vals
            
            row = self.tree.rowCount()
            self.tree.insertRow(row)
            items = [
                str(r.instr_index),
                r.instr_text,
                str(r.cycle_issue) if r.cycle_issue is not None else "",
                str(r.cycle_exec_start) if r.cycle_exec_start is not None else "",
                str(r.cycle_exec_end) if r.cycle_exec_end is not None else "",
                str(r.cycle_write) if r.cycle_write is not None else ""
            ]
            
            for col, val_str in enumerate(items):
                item = QTableWidgetItem(val_str)
                if changed:
                    item.setBackground(self.color_changed)
                self.tree.setItem(row, col, item)
            
        if records:
            self.tree.scrollToBottom()
