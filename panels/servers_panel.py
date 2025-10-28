from PyQt5 import QtWidgets, QtCore

class ServersPanel(QtWidgets.QWidget):
    server_selected = QtCore.pyqtSignal(str)
    
    def __init__(self):
        super().__init__()
        self.setFixedWidth(72)
        self.setStyleSheet("background-color: #202225;")
        
        layout = QtWidgets.QVBoxLayout()
        layout.setContentsMargins(0, 8, 0, 8)
        layout.setSpacing(8)
        self.setLayout(layout)
        
        home_btn = QtWidgets.QPushButton("🏠")
        home_btn.setFixedSize(48, 48)
        home_btn.setStyleSheet("""
            QPushButton {
                background-color: #36393f;
                border: none;
                border-radius: 50%;
                color: white;
                font-size: 18px;
            }
            QPushButton:hover {
                background-color: #3ba55d;
                border-radius: 35%;
            }
            QPushButton:pressed {
                background-color: #2d7d46;
            }
        """)
        home_btn.clicked.connect(lambda: self.server_selected.emit("home"))
        layout.addWidget(home_btn)
        
        separator = QtWidgets.QFrame()
        separator.setFixedHeight(2)
        separator.setStyleSheet("background-color: #36393f; margin: 4px 16px;")
        layout.addWidget(separator)
        
        self.servers_list = QtWidgets.QListWidget()
        self.servers_list.setStyleSheet("""
            QListWidget {
                background-color: #202225;
                border: none;
                outline: none;
            }
            QListWidget::item {
                background-color: #36393f;
                border-radius: 50%;
                margin: 4px 8px;
                padding: 12px;
                color: white;
                text-align: center;
                font-size: 16px;
                qproperty-alignment: AlignCenter;
            }
            QListWidget::item:selected {
                background-color: #5865f2;
                border-radius: 35%;
            }
            QListWidget::item:hover:!selected {
                background-color: #3ba55d;
                border-radius: 35%;
            }
        """)
        self.servers_list.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
        self.servers_list.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
        layout.addWidget(self.servers_list)
        
        layout.addStretch()
        
        add_btn = QtWidgets.QPushButton("+")
        add_btn.setFixedSize(48, 48)
        add_btn.setStyleSheet("""
            QPushButton {
                background-color: #36393f;
                border: none;
                border-radius: 50%;
                color: #3ba55d;
                font-size: 24px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #3ba55d;
                color: white;
                border-radius: 35%;
            }
        """)
        layout.addWidget(add_btn)

    def update_servers(self, servers):
        self.servers_list.clear()
        for server in servers:
            item = QtWidgets.QListWidgetItem(server[:2].upper())
            self.servers_list.addItem(item)