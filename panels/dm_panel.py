from PyQt5 import QtWidgets

class DMPanel(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        layout = QtWidgets.QVBoxLayout()
        self.setLayout(layout)
        
        title = QtWidgets.QLabel("Direct Messages")
        title.setStyleSheet("font-weight: bold; font-size: 14px; padding: 5px;")
        layout.addWidget(title)
        
        self.list_widget = QtWidgets.QListWidget()
        self.list_widget.setStyleSheet("""
            QListWidget {
                background-color: #2c2f33;
                color: #ffffff;
                border: 1px solid #23272a;
                border-radius: 5px;
            }
            QListWidget::item {
                padding: 8px;
                border-bottom: 1px solid #23272a;
            }
            QListWidget::item:selected {
                background-color: #7289da;
            }
        """)
        layout.addWidget(self.list_widget)