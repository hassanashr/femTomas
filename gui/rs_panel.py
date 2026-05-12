from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QTableWidget, QTableWidgetItem, QHeaderView
from PyQt6.QtGui import QColor

class RSPanel(QWidget):
    def __init__(self, color_busy):
        super().__init__()
        self.color_busy = QColor(color_busy)
        
        layout = QVBoxLayout()
        layout.addWidget(QLabel("RESERVATION STATIONS"))
        
        cols = ["Name", "Busy", "Op", "Vj", "Vk", "Qj", "Qk", "Dest", "Imm", "ExecLeft"]
        self.tree = QTableWidget(0, len(cols))
        self.tree.setHorizontalHeaderLabels(cols)
        self.tree.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.tree)
        
        self.setLayout(layout)
        
    def update_rs(self, rs_entries):
        self.tree.setRowCount(0)
        for rs in rs_entries:
            row = self.tree.rowCount()
            self.tree.insertRow(row)
            
            items = [
                rs.name,
                "YES" if rs.busy else "NO",
                rs.op if rs.busy else "",
                str(rs.vj) if rs.vj is not None else "",
                str(rs.vk) if rs.vk is not None else "",
                rs.qj if rs.qj is not None else "",
                rs.qk if rs.qk is not None else "",
                str(rs.dest_reg) if rs.dest_reg is not None else "",
                str(rs.imm) if rs.imm is not None else "",
                str(rs.exec_cycles_remaining) if rs.busy else ""
            ]
            
            for col, val in enumerate(items):
                item = QTableWidgetItem(val)
                if rs.busy:
                    item.setBackground(self.color_busy)
                self.tree.setItem(row, col, item)
