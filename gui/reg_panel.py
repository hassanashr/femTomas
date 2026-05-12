from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QTableWidget, QTableWidgetItem, QHeaderView
from PyQt6.QtGui import QColor

class RegPanel(QWidget):
    def __init__(self, color_waiting, color_changed):
        super().__init__()
        self.color_waiting = QColor(color_waiting)
        self.color_changed = QColor(color_changed)
        self.prev_vals = [0] * 8
        
        layout = QVBoxLayout()
        layout.addWidget(QLabel("REGISTER FILE"))
        
        self.tree = QTableWidget(0, 3)
        self.tree.setHorizontalHeaderLabels(["Reg", "Value (hex/dec)", "Qi"])
        self.tree.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.tree)
        
        self.setLayout(layout)
        
    def update_regs(self, reg_file):
        self.tree.setRowCount(0)
        for i in range(8):
            val = reg_file.values[i]
            qi = reg_file.qi[i]
            
            row = self.tree.rowCount()
            self.tree.insertRow(row)
            
            hex_val = f"0x{val:04X}"
            items = [f"R{i}", f"{hex_val} ({val})", qi if qi else ""]
            
            for col, val_str in enumerate(items):
                item = QTableWidgetItem(val_str)
                if qi is not None:
                    item.setBackground(self.color_waiting)
                elif val != self.prev_vals[i]:
                    item.setBackground(self.color_changed)
                self.tree.setItem(row, col, item)
                
            self.prev_vals[i] = val
