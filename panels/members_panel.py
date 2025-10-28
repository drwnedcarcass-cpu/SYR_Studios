from PyQt5 import QtWidgets, QtCore

class MembersPanel(QtWidgets.QWidget):
    member_dm_requested = QtCore.pyqtSignal(str)
    member_info_requested = QtCore.pyqtSignal(str)
    
    def __init__(self):
        super().__init__()
        self.setStyleSheet("background-color: #2f3136;")
        
        layout = QtWidgets.QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        self.setLayout(layout)
        
        members_header = QtWidgets.QLabel("MEMBERS")
        members_header.setStyleSheet("""
            QLabel {
                color: #8e9297;
                font-size: 12px;
                font-weight: bold;
                padding: 16px 16px 8px 16px;
                text-transform: uppercase;
            }
        """)
        layout.addWidget(members_header)
        
        self.search_box = QtWidgets.QLineEdit()
        self.search_box.setPlaceholderText("Search members...")
        self.search_box.setStyleSheet("""
            QLineEdit {
                background-color: #202225;
                border: none;
                border-radius: 4px;
                color: #dcddde;
                font-size: 14px;
                margin: 8px 16px;
                padding: 8px;
            }
            QLineEdit:focus {
                border: none;
                outline: none;
            }
        """)
        self.search_box.textChanged.connect(self.filter_members)
        layout.addWidget(self.search_box)
        
        self.members_list = QtWidgets.QListWidget()
        self.members_list.setStyleSheet("""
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
        
        self.members_list.setContextMenuPolicy(QtCore.Qt.CustomContextMenu)
        self.members_list.customContextMenuRequested.connect(self.show_member_context_menu)
        self.members_list.itemDoubleClicked.connect(self.on_member_double_click)
        
        layout.addWidget(self.members_list)

    def update_members(self, members):
        self.members_list.clear()
        for member in members:
            item = QtWidgets.QListWidgetItem(f"👤 {member}")
            item.setData(QtCore.Qt.UserRole, member)
            self.members_list.addItem(item)

    def filter_members(self):
        search_text = self.search_box.text().lower()
        for i in range(self.members_list.count()):
            item = self.members_list.item(i)
            member = item.data(QtCore.Qt.UserRole)
            item.setHidden(search_text not in member.lower())

    def show_member_context_menu(self, position):
        item = self.members_list.itemAt(position)
        if item:
            username = item.data(QtCore.Qt.UserRole)
            menu = QtWidgets.QMenu(self)
            
            dm_action = menu.addAction("💬 Message")
            info_action = menu.addAction("ℹ️ Profile")
            
            dm_action.triggered.connect(lambda: self.member_dm_requested.emit(username))
            info_action.triggered.connect(lambda: self.member_info_requested.emit(username))
            
            menu.exec(self.members_list.mapToGlobal(position))

    def on_member_double_click(self, item):
        username = item.data(QtCore.Qt.UserRole)
        self.member_dm_requested.emit(username)