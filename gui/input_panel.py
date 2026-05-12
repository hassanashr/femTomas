from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTextEdit, QSpinBox, QTableWidget, QTableWidgetItem, QPushButton, QHeaderView
from PyQt6.QtCore import Qt

class InputPanel(QWidget):
    def __init__(self, on_load_callback):
        super().__init__()
        self.on_load_callback = on_load_callback
        
        layout = QVBoxLayout()
        layout.addWidget(QLabel("INPUT PANEL"))
        
        # Text area
        self.text_area = QTextEdit()
        self.text_area.setPlaceholderText("Enter Assembly here...")
        self.text_area.setFontFamily("Courier")
        layout.addWidget(self.text_area)
        
        # Start PC
        pc_layout = QHBoxLayout()
        pc_layout.addWidget(QLabel("Start PC:"))
        self.pc_spin = QSpinBox()
        self.pc_spin.setRange(0, 65535)
        pc_layout.addWidget(self.pc_spin)
        layout.addLayout(pc_layout)
        
        # Memory Init Table
        self.mem_tree = QTableWidget(0, 2)
        self.mem_tree.setHorizontalHeaderLabels(["Address", "Value"])
        self.mem_tree.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(QLabel("Initial Memory:"))
        layout.addWidget(self.mem_tree)
        
        # Controls for memory table
        btn_layout = QHBoxLayout()
        self.add_btn = QPushButton("Add Row")
        self.add_btn.clicked.connect(self._add_row)
        btn_layout.addWidget(self.add_btn)
        self.del_btn = QPushButton("Del Row")
        self.del_btn.clicked.connect(self._del_row)
        btn_layout.addWidget(self.del_btn)
        layout.addLayout(btn_layout)
        
        # Load Button
        self.load_btn = QPushButton("Load Program")
        self.load_btn.clicked.connect(self._load)
        layout.addWidget(self.load_btn)
        
        self.setLayout(layout)

    def _add_row(self):
        row = self.mem_tree.rowCount()
        self.mem_tree.insertRow(row)
        self.mem_tree.setItem(row, 0, QTableWidgetItem("0"))
        self.mem_tree.setItem(row, 1, QTableWidgetItem("0"))

    def _del_row(self):
        for item in self.mem_tree.selectedItems():
            self.mem_tree.removeRow(item.row())

    def _load(self, reload=False):
        code = self.text_area.toPlainText().strip().split('\n')
        start_pc = self.pc_spin.value()
        mem_data = {}
        for row in range(self.mem_tree.rowCount()):
            addr_item = self.mem_tree.item(row, 0)
            val_item = self.mem_tree.item(row, 1)
            if addr_item and val_item:
                try:
                    mem_data[int(addr_item.text())] = int(val_item.text())
                except ValueError:
                    pass
        self.on_load_callback(code, start_pc, mem_data)
