from PyQt5 import QtWidgets, QtCore

class ChannelsPanel(QtWidgets.QWidget):
    channel_selected = QtCore.pyqtSignal(str)
    dm_selected = QtCore.pyqtSignal(str)
    
    def __init__(self):
        super().__init__()
        self.setMaximumWidth(280)
        self.setStyleSheet("background-color: #2f3136;")
        
        layout = QtWidgets.QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        self.setLayout(layout)
        
        server_header = QtWidgets.QLabel("My Server")
        server_header.setStyleSheet("""
            QLabel {
                background-color: #2f3136;
                color: white;
                font-size: 16px;
                font-weight: bold;
                padding: 16px;
                border-bottom: 1px solid #202225;
            }
        """)
        layout.addWidget(server_header)
        
        channels_label = QtWidgets.QLabel("TEXT CHANNELS")
        channels_label.setStyleSheet("""
            QLabel {
                color: #8e9297;
                font-size: 12px;
                font-weight: bold;
                padding: 16px 16px 8px 16px;
                text-transform: uppercase;
            }
        """)
        layout.addWidget(channels_label)
        
        self.channels_list = QtWidgets.QListWidget()
        self.channels_list.setStyleSheet("""
            QListWidget {
                background-color: #2f3136;
                border: none;
                outline: none;
                color: #8e9297;
            }
            QListWidget::item {
                padding: 8px 16px;
                border: none;
                font-size: 14px;
            }
            QListWidget::item:selected {
                background-color: #42464d;
                color: white;
                border-radius: 4px;
            }
            QListWidget::item:hover:!selected {
                background-color: #3a3e44;
                color: white;
                border-radius: 4px;
            }
        """)
        self.channels_list.itemClicked.connect(self.on_channel_clicked)
        layout.addWidget(self.channels_list)
        
        dms_label = QtWidgets.QLabel("DIRECT MESSAGES")
        dms_label.setStyleSheet("""
            QLabel {
                color: #8e9297;
                font-size: 12px;
                font-weight: bold;
                padding: 24px 16px 8px 16px;
                text-transform: uppercase;
            }
        """)
        layout.addWidget(dms_label)
        
        self.dms_list = QtWidgets.QListWidget()
        self.dms_list.setStyleSheet("""
            QListWidget {
                background-color: #2f3136;
                border: none;
                outline: none;
                color: #8e9297;
            }
            QListWidget::item {
                padding: 8px 16px;
                border: none;
                font-size: 14px;
            }
            QListWidget::item:selected {
                background-color: #42464d;
                color: white;
                border-radius: 4px;
            }
            QListWidget::item:hover:!selected {
                background-color: #3a3e44;
                color: white;
                border-radius: 4px;
            }
        """)
        self.dms_list.itemClicked.connect(self.on_dm_clicked)
        layout.addWidget(self.dms_list)
        
        layout.addStretch()

    def update_channels(self, channels):
        self.channels_list.clear()
        for channel in channels:
            item = QtWidgets.QListWidgetItem(f"# {channel}")
            self.channels_list.addItem(item)

    def update_dms(self, dms):
        self.dms_list.clear()
        for dm in dms:
            item = QtWidgets.QListWidgetItem(f"💬 {dm}")
            self.dms_list.addItem(item)

    def on_channel_clicked(self, item):
        channel_name = item.text().replace("# ", "")
        self.channel_selected.emit(channel_name)

    def on_dm_clicked(self, item):
        username = item.text().replace("💬 ", "")
        self.dm_selected.emit(username)