from PyQt6 import QtWidgets

class MessageBubble(QtWidgets.QTextEdit):
    def __init__(self):
        super().__init__()
        self.setReadOnly(True)
        self.setStyleSheet("""
            QTextEdit {
                background-color: #7289da;
                color: white;
                border-radius: 10px;
                padding: 5px;
            }
        """)
