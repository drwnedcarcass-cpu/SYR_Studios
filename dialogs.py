from PyQt5 import QtWidgets, QtCore, QtGui
from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QListWidget, QTextEdit,
                             QComboBox, QSpinBox, QColorDialog, QGridLayout,
                             QDialogButtonBox, QFrame, QScrollArea)
from PyQt5.QtGui import QColor, QPalette
from PyQt5.QtCore import Qt

class UserSearchDialog(QDialog):
    user_selected = QtCore.pyqtSignal(str)
    
    def __init__(self, members):
        super().__init__()
        self.members = members
        self.setup_ui()
        
    def setup_ui(self):
        self.setWindowTitle("Search Users")
        self.setFixedSize(300, 400)
        self.setStyleSheet("""
            QDialog {
                background-color: #36393f;
                color: white;
            }
            QLineEdit {
                background-color: #40444b;
                border: 1px solid #72767d;
                border-radius: 3px;
                color: white;
                padding: 8px;
                font-size: 14px;
            }
            QListWidget {
                background-color: #2f3136;
                border: 1px solid #40444b;
                border-radius: 3px;
                color: #b9bbbe;
                font-size: 14px;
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
        """)
        
        layout = QVBoxLayout(self)
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search users...")
        self.search_input.textChanged.connect(self.filter_users)
        layout.addWidget(self.search_input)
        
        self.users_list = QListWidget()
        self.users_list.itemDoubleClicked.connect(self.select_user)
        layout.addWidget(self.users_list)
        
        button_layout = QHBoxLayout()
        self.select_btn = QPushButton("Select")
        self.select_btn.clicked.connect(self.select_current_user)
        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.clicked.connect(self.reject)
        
        button_layout.addWidget(self.select_btn)
        button_layout.addWidget(self.cancel_btn)
        layout.addLayout(button_layout)
        
        self.update_users_list(self.members)
        
    def update_users_list(self, users):
        self.users_list.clear()
        for user in users:
            self.users_list.addItem(user)
            
    def filter_users(self):
        search_text = self.search_input.text().lower()
        for i in range(self.users_list.count()):
            item = self.users_list.item(i)
            item.setHidden(search_text not in item.text().lower())
            
    def select_user(self, item):
        self.user_selected.emit(item.text())
        self.accept()
        
    def select_current_user(self):
        current = self.users_list.currentItem()
        if current:
            self.user_selected.emit(current.text())
            self.accept()

class EmbedBuilderDialog(QDialog):
    embed_created = QtCore.pyqtSignal(dict)
    
    def __init__(self):
        super().__init__()
        self.setup_ui()
        
    def setup_ui(self):
        self.setWindowTitle("Create Embed")
        self.setFixedSize(500, 600)
        self.setStyleSheet("""
            QDialog {
                background-color: #36393f;
                color: white;
            }
            QLineEdit, QTextEdit {
                background-color: #40444b;
                border: 1px solid #72767d;
                border-radius: 3px;
                color: white;
                padding: 8px;
                font-size: 14px;
            }
            QSpinBox {
                background-color: #40444b;
                border: 1px solid #72767d;
                border-radius: 3px;
                color: white;
                padding: 8px;
            }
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
            QLabel {
                color: #b9bbbe;
                font-size: 14px;
                font-weight: bold;
            }
        """)
        
        layout = QVBoxLayout(self)
        
        layout.addWidget(QLabel("Title:"))
        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("Embed title...")
        layout.addWidget(self.title_input)
        
        layout.addWidget(QLabel("Description:"))
        self.desc_input = QTextEdit()
        self.desc_input.setMaximumHeight(80)
        self.desc_input.setPlaceholderText("Embed description...")
        layout.addWidget(self.desc_input)
        
        color_layout = QHBoxLayout()
        color_layout.addWidget(QLabel("Color:"))
        self.color_btn = QPushButton("Pick Color")
        self.color_btn.clicked.connect(self.pick_color)
        self.color_value = 0x5865f2
        color_layout.addWidget(self.color_btn)
        color_layout.addStretch()
        layout.addLayout(color_layout)
        
        layout.addWidget(QLabel("Fields:"))
        self.fields_layout = QVBoxLayout()
        self.add_field_btn = QPushButton("Add Field")
        self.add_field_btn.clicked.connect(self.add_field)
        layout.addLayout(self.fields_layout)
        layout.addWidget(self.add_field_btn)
        
        button_layout = QHBoxLayout()
        self.create_btn = QPushButton("Create Embed")
        self.create_btn.clicked.connect(self.create_embed)
        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.clicked.connect(self.reject)
        
        button_layout.addWidget(self.create_btn)
        button_layout.addWidget(self.cancel_btn)
        layout.addLayout(button_layout)
        
        self.fields = []
        
    def add_field(self):
        field_widget = QWidget()
        field_layout = QHBoxLayout(field_widget)
        
        name_input = QLineEdit()
        name_input.setPlaceholderText("Field name")
        value_input = QLineEdit()
        value_input.setPlaceholderText("Field value")
        remove_btn = QPushButton("Remove")
        
        field_layout.addWidget(QLabel("Name:"))
        field_layout.addWidget(name_input)
        field_layout.addWidget(QLabel("Value:"))
        field_layout.addWidget(value_input)
        field_layout.addWidget(remove_btn)
        
        self.fields_layout.addWidget(field_widget)
        self.fields.append({
            'widget': field_widget,
            'name_input': name_input,
            'value_input': value_input,
            'remove_btn': remove_btn
        })
        
        remove_btn.clicked.connect(lambda: self.remove_field(field_widget))
        
    def remove_field(self, widget):
        for field in self.fields[:]:
            if field['widget'] == widget:
                self.fields.remove(field)
                widget.deleteLater()
                break
                
    def pick_color(self):
        color = QColorDialog.getColor()
        if color.isValid():
            self.color_value = color.rgb() & 0xffffff
            
    def create_embed(self):
        embed_data = {
            'title': self.title_input.text(),
            'description': self.desc_input.toPlainText(),
            'color': self.color_value
        }
        
        fields = []
        for field in self.fields:
            name = field['name_input'].text()
            value = field['value_input'].text()
            if name and value:
                fields.append({
                    'name': name,
                    'value': value,
                    'inline': False
                })
                
        if fields:
            embed_data['fields'] = fields
            
        self.embed_created.emit(embed_data)
        self.accept()

class EmojiPicker(QDialog):
    emoji_selected = QtCore.pyqtSignal(str)
    
    def __init__(self, emojis):
        super().__init__()
        self.emojis = emojis
        self.setup_ui()
        
    def setup_ui(self):
        self.setWindowTitle("Select Emoji")
        self.setFixedSize(400, 300)
        self.setStyleSheet("""
            QDialog {
                background-color: #36393f;
                color: white;
            }
            QListWidget {
                background-color: #2f3136;
                border: 1px solid #40444b;
                border-radius: 3px;
                color: #b9bbbe;
                font-size: 16px;
                outline: none;
            }
            QListWidget::item {
                padding: 8px;
                text-align: center;
                border-bottom: 1px solid #40444b;
            }
            QListWidget::item:selected {
                background-color: #4752c4;
                color: white;
            }
        """)
        
        layout = QVBoxLayout(self)
        
        self.emoji_list = QListWidget()
        self.emoji_list.itemDoubleClicked.connect(self.select_emoji)
        layout.addWidget(self.emoji_list)
        
        for emoji in self.emojis:
            item = QtWidgets.QListWidgetItem(emoji['name'])
            item.setData(Qt.UserRole, emoji)
            self.emoji_list.addItem(item)
            
    def select_emoji(self, item):
        emoji_data = item.data(Qt.UserRole)
        emoji_str = f"<:{emoji_data['name']}:{emoji_data['id']}>"
        self.emoji_selected.emit(emoji_str)
        self.accept()

class ReplyWidget(QFrame):
    def __init__(self, author, content):
        super().__init__()
        self.setup_ui(author, content)
        
    def setup_ui(self, author, content):
        self.setStyleSheet("""
            QFrame {
                background-color: #2f3136;
                border-left: 3px solid #5865f2;
                border-radius: 3px;
                padding: 8px;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 4)
        
        author_label = QLabel(f"Replying to {author}")
        author_label.setStyleSheet("color: #5865f2; font-size: 12px; font-weight: bold;")
        layout.addWidget(author_label)
        
        content_label = QLabel(content[:50] + "..." if len(content) > 50 else content)
        content_label.setStyleSheet("color: #b9bbbe; font-size: 12px;")
        layout.addWidget(content_label)