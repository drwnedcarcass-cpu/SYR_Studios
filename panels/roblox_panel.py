from PyQt5 import QtWidgets, QtCore

class RobloxPanel(QtWidgets.QWidget):
    send_roblox_message = QtCore.pyqtSignal(str, str)
    connect_roblox = QtCore.pyqtSignal(str)
    refresh_friends = QtCore.pyqtSignal()
    
    def __init__(self):
        super().__init__()
        self.setup_ui()

    def setup_ui(self):
        layout = QtWidgets.QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        
        connection_group = QtWidgets.QGroupBox("🤖 Roblox Account")
        connection_group.setStyleSheet("""
            QGroupBox {
                color: #b9bbbe;
                font-weight: bold;
                border: 1px solid #40444b;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
            }
        """)
        connection_layout = QtWidgets.QVBoxLayout(connection_group)
        
        cookie_layout = QtWidgets.QHBoxLayout()
        cookie_label = QtWidgets.QLabel("ROBLOSECURITY:")
        cookie_label.setStyleSheet("color: #b9bbbe;")
        cookie_layout.addWidget(cookie_label)
        
        self.cookie_input = QtWidgets.QLineEdit()
        self.cookie_input.setPlaceholderText("Paste .ROBLOSECURITY cookie here...")
        self.cookie_input.setEchoMode(QtWidgets.QLineEdit.Password)
        self.cookie_input.setStyleSheet("""
            QLineEdit {
                background-color: #40444b;
                border: 1px solid #72767d;
                border-radius: 3px;
                color: white;
                padding: 8px;
            }
        """)
        cookie_layout.addWidget(self.cookie_input)
        connection_layout.addLayout(cookie_layout)
        
        self.connect_btn = QtWidgets.QPushButton("Connect to Roblox")
        self.connect_btn.setStyleSheet("""
            QPushButton {
                background-color: #5865f2;
                border: none;
                border-radius: 3px;
                color: white;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #4752c4;
            }
            QPushButton:disabled {
                background-color: #4f545c;
                color: #72767d;
            }
        """)
        self.connect_btn.clicked.connect(self.on_connect)
        connection_layout.addWidget(self.connect_btn)
        
        self.status_label = QtWidgets.QLabel("Not connected")  # FIXED: QLabel not QQLabel
        self.status_label.setStyleSheet("color: #ed4245; font-size: 12px;")
        connection_layout.addWidget(self.status_label)
        
        layout.addWidget(connection_group)
        
        message_group = QtWidgets.QGroupBox("💬 Send Roblox Message")
        message_group.setStyleSheet("""
            QGroupBox {
                color: #b9bbbe;
                font-weight: bold;
                border: 1px solid #40444b;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }
        """)
        message_layout = QtWidgets.QVBoxLayout(message_group)
        
        target_layout = QtWidgets.QHBoxLayout()
        target_label = QtWidgets.QLabel("To:")
        target_label.setStyleSheet("color: #b9bbbe;")
        target_layout.addWidget(target_label)
        
        self.target_input = QtWidgets.QLineEdit()
        self.target_input.setPlaceholderText("Roblox username")
        self.target_input.setStyleSheet("""
            QLineEdit {
                background-color: #40444b;
                border: 1px solid #72767d;
                border-radius: 3px;
                color: white;
                padding: 8px;
            }
        """)
        target_layout.addWidget(self.target_input)
        message_layout.addLayout(target_layout)
        
        self.message_input = QtWidgets.QTextEdit()
        self.message_input.setMaximumHeight(80)
        self.message_input.setPlaceholderText("Type your message...")
        self.message_input.setStyleSheet("""
            QTextEdit {
                background-color: #40444b;
                border: 1px solid #72767d;
                border-radius: 3px;
                color: white;
                padding: 8px;
            }
        """)
        message_layout.addWidget(self.message_input)
        
        self.send_btn = QtWidgets.QPushButton("Send Message")
        self.send_btn.setStyleSheet("""
            QPushButton {
                background-color: #3ba55d;
                border: none;
                border-radius: 3px;
                color: white;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2d7d46;
            }
            QPushButton:disabled {
                background-color: #4f545c;
                color: #72767d;
            }
        """)
        self.send_btn.clicked.connect(self.on_send_message)
        self.send_btn.setEnabled(False)
        message_layout.addWidget(self.send_btn)
        
        layout.addWidget(message_group)
        
        friends_group = QtWidgets.QGroupBox("👥 Friends")
        friends_group.setStyleSheet("""
            QGroupBox {
                color: #b9bbbe;
                font-weight: bold;
                border: 1px solid #40444b;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }
        """)
        friends_layout = QtWidgets.QVBoxLayout(friends_group)
        
        self.friends_list = QtWidgets.QListWidget()
        self.friends_list.setStyleSheet("""
            QListWidget {
                background-color: #2f3136;
                border: 1px solid #40444b;
                border-radius: 3px;
                color: #b9bbbe;
                outline: none;
            }
            QListWidget::item {
                padding: 8px;
                border-bottom: 1px solid #40444b;
            }
            QListWidget::item:selected {
                background-color: #4752c4;
                color: white;
            }
            QListWidget::item:hover {
                background-color: #3a3c42;
            }
        """)
        self.friends_list.itemDoubleClicked.connect(self.on_friend_double_click)
        friends_layout.addWidget(self.friends_list)
        
        refresh_btn = QtWidgets.QPushButton("Refresh Friends")
        refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #5865f2;
                border: none;
                border-radius: 3px;
                color: white;
                padding: 8px 16px;
            }
            QPushButton:hover {
                background-color: #4752c4;
            }
        """)
        refresh_btn.clicked.connect(self.on_refresh_friends)
        friends_layout.addWidget(refresh_btn)
        
        layout.addWidget(friends_group)
        
        layout.addStretch()
        self.setLayout(layout)

    def on_connect(self):
        cookie = self.cookie_input.text().strip()
        if cookie:
            self.connect_roblox.emit(cookie)

    def on_send_message(self):
        target = self.target_input.text().strip()
        message = self.message_input.toPlainText().strip()
        if target and message:
            self.send_roblox_message.emit(target, message)
            self.message_input.clear()

    def on_refresh_friends(self):
        self.refresh_friends.emit()

    def on_friend_double_click(self, item):
        username = item.text().replace("👤 ", "")
        self.target_input.setText(username)
        self.message_input.setFocus()

    def update_status(self, connected, status_text):
        if connected:
            self.status_label.setText(f"✅ {status_text}")
            self.status_label.setStyleSheet("color: #3ba55d; font-size: 12px;")
            self.send_btn.setEnabled(True)
            self.connect_btn.setEnabled(False)
            self.connect_btn.setText("Connected")
        else:
            self.status_label.setText(f"❌ {status_text}")
            self.status_label.setStyleSheet("color: #ed4245; font-size: 12px;")
            self.send_btn.setEnabled(False)
            self.connect_btn.setEnabled(True)
            self.connect_btn.setText("Connect to Roblox")

    def update_friends_list(self, friends):
        self.friends_list.clear()
        for friend in friends:
            item = QtWidgets.QListWidgetItem(f"👤 {friend}")
            self.friends_list.addItem(item)