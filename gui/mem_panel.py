from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QTableWidget, QTableWidgetItem, QHeaderView

class MemPanel(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout()
        layout.addWidget(QLabel("MEMORY VIEWER"))
        
        self.tree = QTableWidget(0, 2)
        self.tree.setHorizontalHeaderLabels(["Address", "Value (hex/dec)"])
        self.tree.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.tree)
        
        self.setLayout(layout)
        
    def update_mem(self, mem_data):
        self.tree.setRowCount(0)
        for addr in sorted(mem_data.keys()):
            val = mem_data[addr]
            hex_val = f"0x{val:04X}"
            
            row = self.tree.rowCount()
            self.tree.insertRow(row)
            self.tree.setItem(row, 0, QTableWidgetItem(str(addr)))
            self.tree.setItem(row, 1, QTableWidgetItem(f"{hex_val} ({val})"))
