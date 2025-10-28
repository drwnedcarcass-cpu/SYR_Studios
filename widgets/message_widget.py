from PyQt5 import QtWidgets, QtCore

class MessageWidget(QtWidgets.QWidget):
    def __init__(self, author, content, message_type):
        super().__init__()
        self.author = author
        self.content = content
        self.message_type = message_type
        self.setup_ui()

    def setup_ui(self):
        layout = QtWidgets.QHBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)
        self.setLayout(layout)

        avatar = QtWidgets.QLabel("👤")
        avatar.setStyleSheet("""
            QLabel {
                font-size: 16px;
                padding: 4px;
                background-color: transparent;
            }
        """)
        avatar.setFixedSize(40, 40)
        layout.addWidget(avatar)

        content_widget = QtWidgets.QWidget()
        content_widget.setStyleSheet("background-color: transparent;")
        content_layout = QtWidgets.QVBoxLayout(content_widget)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(4)

        author_label = QtWidgets.QLabel(self.author)
        author_label.setStyleSheet("""
            QLabel {
                color: #ffffff;
                font-weight: bold;
                font-size: 14px;
                background-color: transparent;
            }
        """)
        content_layout.addWidget(author_label)

        message_label = QtWidgets.QLabel(self.content)
        message_label.setStyleSheet("""
            QLabel {
                color: #dcddde;
                font-size: 14px;
                background-color: transparent;
            }
        """)
        message_label.setWordWrap(True)
        content_layout.addWidget(message_label)

        layout.addWidget(content_widget, 1)
        
        self.setStyleSheet("background-color: transparent;")