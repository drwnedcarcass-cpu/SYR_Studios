from PyQt5 import QtWidgets

class MessageLog(QtWidgets.QTextEdit):
    def __init__(self):
        super().__init__()
        self.setReadOnly(True)
        self.setStyleSheet("""
            QTextEdit {
                background-color: #23272a;
                color: #99aab5;
                font-size: 12px;
                border: 1px solid #2c2f33;
                border-radius: 5px;
            }
        """)
        self.setFixedHeight(150)