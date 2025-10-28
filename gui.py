import sys
import asyncio
import emoji
from PyQt5 import QtWidgets, QtCore, QtGui
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QTextEdit, QListWidget, QLineEdit, 
                             QPushButton, QTabWidget, QSplitter, QLabel,
                             QListWidgetItem, QFrame, QMessageBox, QScrollArea,
                             QToolBar, QStatusBar, QMenu, QSystemTrayIcon,
                             QDialog, QGridLayout, QDialogButtonBox, QComboBox, QAction)
from PyQt5.QtCore import QThread, pyqtSignal, QTimer, QSize
from PyQt5.QtGui import QIcon, QPixmap, QFont, QColor, QDesktopServices

from bot_core import BotCore
from widgets.message_widget import MessageWidget
from panels.servers_panel import ServersPanel
from panels.channels_panel import ChannelsPanel
from panels.members_panel import MembersPanel
from panels.roblox_panel import RobloxPanel
from dialogs import UserSearchDialog, EmbedBuilderDialog, EmojiPicker, ReplyWidget
from bot_thread import BotThread

class DiscordGUI(QMainWindow):
    def __init__(self):
        super().__init__()
        self.bot_core = None
        self.current_channel = None
        self.current_channel_type = None
        self.current_server = None
        self.replying_to = None
        self.message_history = {}
        self.server_emojis = []
        self.bot_thread = None
        self.bot_running = False
        self.unread_dms = set()
        self.dm_notifications = {}
        self.setup_ui()
        self.setup_signals()
        self.setup_tray()
        self.start_bot()

    def setup_ui(self):
        self.setWindowTitle("Discord Bot GUI + Roblox")
        self.setGeometry(100, 100, 1400, 900)
        self.setMinimumSize(1000, 700)
        
        self.setStyleSheet("""
            QMainWindow {
                background-color: #36393f;
                color: #ffffff;
            }
        """)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        self.servers_panel = ServersPanel()
        main_layout.addWidget(self.servers_panel)

        middle_splitter = QSplitter(QtCore.Qt.Vertical)
        middle_splitter.setChildrenCollapsible(False)
        
        self.channels_panel = ChannelsPanel()
        self.members_panel = MembersPanel()
        
        middle_splitter.addWidget(self.channels_panel)
        middle_splitter.addWidget(self.members_panel)
        middle_splitter.setSizes([300, 200])
        
        middle_splitter.setMaximumWidth(240)
        middle_splitter.setHandleWidth(1)
        middle_splitter.setStyleSheet("""
            QSplitter::handle {
                background-color: #202225;
                height: 1px;
            }
        """)
        
        main_layout.addWidget(middle_splitter)

        self.setup_main_tabs()
        main_layout.addWidget(self.main_tabs, 1)

        self.setup_status_bar()

    def setup_main_tabs(self):
        self.main_tabs = QTabWidget()
        self.main_tabs.setStyleSheet("""
            QTabWidget::pane {
                border: none;
                background-color: #36393f;
            }
            QTabBar::tab {
                background-color: #2f3136;
                color: #b9bbbe;
                padding: 8px 16px;
                border: none;
                font-weight: bold;
            }
            QTabBar::tab:selected {
                background-color: #36393f;
                color: white;
                border-bottom: 2px solid #5865f2;
            }
            QTabBar::tab:hover:!selected {
                background-color: #3a3c42;
            }
        """)

        discord_tab = QWidget()
        self.setup_chat_area(discord_tab)
        self.main_tabs.addTab(discord_tab, "💬 Discord")

        roblox_tab = QWidget()
        self.setup_roblox_area(roblox_tab)
        self.main_tabs.addTab(roblox_tab, "🎮 Roblox")

        self.update_dm_badge()

    def setup_chat_area(self, parent):
        chat_layout = QVBoxLayout(parent)
        chat_layout.setContentsMargins(0, 0, 0, 0)
        chat_layout.setSpacing(0)

        self.channel_header = QFrame()
        self.channel_header.setStyleSheet("""
            QFrame {
                background-color: #36393f;
                border-bottom: 1px solid #202225;
                padding: 0px;
            }
        """)
        header_layout = QHBoxLayout(self.channel_header)
        header_layout.setContentsMargins(16, 0, 16, 0)

        self.channel_info = QLabel("Select a channel...")
        self.channel_info.setStyleSheet("""
            QLabel {
                color: #ffffff;
                font-size: 16px;
                font-weight: bold;
                padding: 12px 0px;
            }
        """)
        header_layout.addWidget(self.channel_info)
        
        header_layout.addStretch()

        self.dm_indicator = QLabel("")
        self.dm_indicator.setStyleSheet("""
            QLabel {
                color: #ed4245;
                font-size: 14px;
                font-weight: bold;
                padding: 8px;
            }
        """)
        header_layout.addWidget(self.dm_indicator)

        self.search_users_btn = QPushButton("🔍 Search Users")
        self.search_users_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
                color: #b9bbbe;
                font-size: 14px;
                padding: 8px;
                border-radius: 3px;
            }
            QPushButton:hover {
                background-color: #3a3c42;
                color: #ffffff;
            }
        """)
        self.search_users_btn.clicked.connect(self.show_user_search)
        header_layout.addWidget(self.search_users_btn)

        self.embed_button = QPushButton("📊 Create Embed")
        self.embed_button.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
                color: #b9bbbe;
                font-size: 14px;
                padding: 8px;
                border-radius: 3px;
            }
            QPushButton:hover {
                background-color: #3a3c42;
                color: #ffffff;
            }
        """)
        self.embed_button.clicked.connect(self.show_embed_builder)
        header_layout.addWidget(self.embed_button)

        chat_layout.addWidget(self.channel_header)

        self.messages_scroll = QScrollArea()
        self.messages_scroll.setWidgetResizable(True)
        self.messages_scroll.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAsNeeded)
        self.messages_scroll.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
        self.messages_scroll.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: #36393f;
            }
            QScrollBar:vertical {
                background-color: #2f3136;
                width: 8px;
                margin: 0px;
            }
            QScrollBar::handle:vertical {
                background-color: #202225;
                border-radius: 4px;
                min-height: 20px;
            }
            QScrollBar::handle:vertical:hover {
                background-color: #36393f;
            }
        """)

        self.messages_widget = QWidget()
        self.messages_widget.setStyleSheet("background-color: #36393f;")
        self.messages_layout = QVBoxLayout(self.messages_widget)
        self.messages_layout.setContentsMargins(16, 16, 16, 16)
        self.messages_layout.setSpacing(8)
        self.messages_layout.addStretch()

        self.messages_scroll.setWidget(self.messages_widget)
        chat_layout.addWidget(self.messages_scroll, 1)

        self.reply_area = QFrame()
        self.reply_area.setVisible(False)
        self.reply_area.setStyleSheet("""
            QFrame {
                background-color: #2f3136;
                border-bottom: 1px solid #40444b;
                padding: 8px 16px;
            }
        """)
        reply_layout = QHBoxLayout(self.reply_area)
        reply_layout.setContentsMargins(0, 0, 0, 0)
        
        self.reply_label = QLabel("Replying to ")
        self.reply_label.setStyleSheet("color: #b9bbbe; font-size: 12px;")
        reply_layout.addWidget(self.reply_label)
        
        reply_layout.addStretch()
        
        self.cancel_reply_btn = QPushButton("×")
        self.cancel_reply_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
                color: #b9bbbe;
                font-size: 16px;
                font-weight: bold;
                padding: 4px 8px;
            }
            QPushButton:hover {
                color: white;
                background-color: #da373c;
                border-radius: 3px;
            }
        """)
        self.cancel_reply_btn.setFixedSize(24, 24)
        self.cancel_reply_btn.clicked.connect(self.cancel_reply)
        reply_layout.addWidget(self.cancel_reply_btn)
        
        chat_layout.addWidget(self.reply_area)

        self.setup_input_area()
        chat_layout.addWidget(self.input_area)

    def setup_roblox_area(self, parent):
        layout = QVBoxLayout(parent)
        layout.setContentsMargins(10, 10, 10, 10)
        
        self.roblox_panel = RobloxPanel()
        layout.addWidget(self.roblox_panel)

    def setup_input_area(self):
        self.input_area = QFrame()
        self.input_area.setStyleSheet("""
            QFrame {
                background-color: #36393f;
                border-top: 1px solid #202225;
                padding: 16px;
            }
        """)
        input_layout = QVBoxLayout(self.input_area)
        input_layout.setContentsMargins(0, 0, 0, 0)
        input_layout.setSpacing(8)

        input_container = QFrame()
        input_container.setStyleSheet("""
            QFrame {
                background-color: #40444b;
                border-radius: 8px;
                border: 1px solid #40444b;
            }
            QFrame:focus {
                border: 1px solid #00aff4;
            }
        """)
        container_layout = QHBoxLayout(input_container)
        container_layout.setContentsMargins(16, 8, 16, 8)

        self.plus_button = QPushButton("+")
        self.plus_button.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
                color: #b9bbbe;
                font-size: 20px;
                font-weight: bold;
                padding: 4px 8px;
                border-radius: 3px;
            }
            QPushButton:hover {
                background-color: #3a3c42;
                color: #ffffff;
            }
        """)
        container_layout.addWidget(self.plus_button)

        self.message_input = QLineEdit()
        self.message_input.setPlaceholderText("Select a channel to start messaging...")
        self.message_input.setStyleSheet("""
            QLineEdit {
                background-color: transparent;
                border: none;
                color: #dcddde;
                font-size: 14px;
                padding: 8px 0px;
                selection-background-color: #4752c4;
            }
            QLineEdit:focus {
                border: none;
                outline: none;
            }
        """)
        self.message_input.returnPressed.connect(self.send_message)
        container_layout.addWidget(self.message_input, 1)

        self.emoji_button = QPushButton("😊")
        self.emoji_button.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
                color: #b9bbbe;
                font-size: 16px;
                padding: 4px 8px;
                border-radius: 3px;
            }
            QPushButton:hover {
                background-color: #3a3c42;
                color: #ffffff;
            }
        """)
        self.emoji_button.clicked.connect(self.show_emoji_picker)
        container_layout.addWidget(self.emoji_button)

        self.embed_small_button = QPushButton("📊")
        self.embed_small_button.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
                color: #b9bbbe;
                font-size: 16px;
                padding: 4px 8px;
                border-radius: 3px;
            }
            QPushButton:hover {
                background-color: #3a3c42;
                color: #ffffff;
            }
        """)
        self.embed_small_button.clicked.connect(self.show_embed_builder)
        container_layout.addWidget(self.embed_small_button)

        input_layout.addWidget(input_container)

    def setup_status_bar(self):
        status_bar = QStatusBar()
        status_bar.setStyleSheet("""
            QStatusBar {
                background-color: #2f3136;
                color: #b9bbbe;
                border-top: 1px solid #202225;
            }
        """)
        
        self.discord_status = QLabel("🤖 Discord: Not connected")
        self.discord_status.setStyleSheet("color: #ed4245; font-size: 12px;")
        status_bar.addWidget(self.discord_status)
        
        self.roblox_status = QLabel("🎮 Roblox: Not connected")
        self.roblox_status.setStyleSheet("color: #ed4245; font-size: 12px;")
        status_bar.addWidget(self.roblox_status)
        
        status_bar.addPermanentWidget(QLabel("Discord + Roblox Client v2.0"))
        
        self.setStatusBar(status_bar)

    def setup_signals(self):
        pass

    def connect_bot_signals(self):
        if not self.bot_core:
            return
            
        self.bot_core.update_server_channels.connect(self.channels_panel.update_channels)
        self.bot_core.update_dm_channels.connect(self.on_dm_channels_updated)
        self.bot_core.update_server_members.connect(self.members_panel.update_members)
        self.bot_core.new_message.connect(self.display_message)
        self.bot_core.connection_status.connect(self.on_connection_status)
        self.bot_core.server_emojis_updated.connect(self.on_server_emojis_updated)
        self.bot_core.dm_created.connect(self.on_dm_created)

        self.bot_core.roblox_connected.connect(self.roblox_panel.update_status)
        self.bot_core.roblox_status.connect(self.on_roblox_status)
        self.bot_core.roblox_friends_updated.connect(self.roblox_panel.update_friends_list)
        self.bot_core.roblox_message_sent.connect(self.on_roblox_message_sent)

        self.channels_panel.channel_selected.connect(self.select_channel)
        self.channels_panel.dm_selected.connect(self.select_dm)
        self.members_panel.member_dm_requested.connect(self.create_dm_with_user)
        self.members_panel.member_info_requested.connect(self.show_user_info)

        self.roblox_panel.send_roblox_message.connect(self.on_send_roblox_message)
        self.roblox_panel.refresh_friends.connect(self.on_refresh_roblox_friends)

    def setup_tray(self):
        self.tray_icon = QSystemTrayIcon(self)
        self.tray_icon.setIcon(self.style().standardIcon(QtWidgets.QStyle.SP_ComputerIcon))
        
        tray_menu = QMenu()
        show_action = tray_menu.addAction("Show")
        quit_action = tray_menu.addAction("Quit")
        
        show_action.triggered.connect(self.show)
        quit_action.triggered.connect(self.close)
        
        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.activated.connect(self.tray_icon_activated)
        self.tray_icon.show()

    def tray_icon_activated(self, reason):
        if reason == QSystemTrayIcon.DoubleClick:
            self.show()
            self.activateWindow()

    def start_bot(self):
        from config import TOKEN
        if TOKEN and TOKEN != "your_actual_discord_bot_token_goes_here":
            self.bot_thread = BotThread(TOKEN)
            self.bot_thread.status_update.connect(self.on_bot_status)
            self.bot_thread.connected.connect(self.on_connection_status)
            self.bot_thread.bot_ready.connect(self.on_bot_ready)
            self.bot_thread.start()
        else:
            QMessageBox.critical(self, "Token Required", 
                           "Please set your Discord bot token in the .env file\n\n"
                           "1. Open the .env file\n"
                           "2. Replace 'your_actual_discord_bot_token_goes_here'\n"
                           "3. With your actual bot token from Discord Developer Portal\n\n"
                           "Get token from: https://discord.com/developers/applications")

    def on_bot_ready(self, bot_core):
        self.bot_core = bot_core
        self.connect_bot_signals()

    def on_bot_status(self, status):
        if "invalid" in status.lower() or "error" in status.lower():
            self.discord_status.setText(f"🤖 Discord: {status}")
            self.discord_status.setStyleSheet("color: #ed4245; font-size: 12px;")
        else:
            self.discord_status.setText(f"🤖 Discord: {status}")
            self.discord_status.setStyleSheet("color: #faa81a; font-size: 12px;")

    def on_connection_status(self, connected):
        if connected:
            self.discord_status.setText("🤖 Discord: Connected")
            self.discord_status.setStyleSheet("color: #3ba55d; font-size: 12px;")
            self.bot_running = True
        else:
            self.discord_status.setText("🤖 Discord: Disconnected")
            self.discord_status.setStyleSheet("color: #ed4245; font-size: 12px;")
            self.bot_running = False

    def display_message(self, content, author, channel, server):
        is_dm = server == "DM"
        
        if is_dm:
            if channel not in self.message_history:
                self.message_history[channel] = []
            self.message_history[channel].append((author, content, server))
            
            if self.current_channel != channel or self.current_channel_type != "dm":
                self.unread_dms.add(channel)
                self.dm_notifications[channel] = self.dm_notifications.get(channel, 0) + 1
                self.update_dm_badge()
                
                self.show_dm_notification(author, content, channel)
        else:
            if channel not in self.message_history:
                self.message_history[channel] = []
            self.message_history[channel].append((author, content, server))
        
        if self.current_channel == channel:
            if (self.current_channel_type == "channel" and not is_dm) or \
               (self.current_channel_type == "dm" and is_dm):
                self.add_message_to_display(content, author, channel, server)
                
                if is_dm and channel in self.unread_dms:
                    self.unread_dms.remove(channel)
                    self.dm_notifications.pop(channel, None)
                    self.update_dm_badge()

    def show_dm_notification(self, author, content, channel):
        self.update_dm_badge()
        
        self.tray_icon.showMessage(
            f"New DM from {author}",
            f"{content[:100]}{'...' if len(content) > 100 else ''}",
            QSystemTrayIcon.Information,
            5000
        )
        
        if sys.platform == "win32":
            self.flash_window()

    def flash_window(self):
        if sys.platform == "win32":
            try:
                import ctypes
                ctypes.windll.user32.FlashWindow(self.winId(), True)
            except:
                pass

    def update_dm_badge(self):
        total_unread = len(self.unread_dms)
        
        if total_unread > 0:
            self.main_tabs.setTabText(0, f"💬 Discord ({total_unread})")
            self.dm_indicator.setText(f"📩 {total_unread} unread DM{'s' if total_unread > 1 else ''}")
        else:
            self.main_tabs.setTabText(0, "💬 Discord")
            self.dm_indicator.setText("")

    def add_message_to_display(self, content, author, channel, server):
        message_widget = MessageWidget(author, content, "incoming")
        self.messages_layout.insertWidget(self.messages_layout.count() - 1, message_widget)
        
        QTimer.singleShot(100, self.scroll_to_bottom)

    def scroll_to_bottom(self):
        scrollbar = self.messages_scroll.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def show_notification(self, message):
        print(f"Notification: {message}")

    def on_dm_channels_updated(self, dms):
        self.channels_panel.update_dms(dms)
        
        for dm in dms:
            if dm in self.unread_dms:
                pass

    def select_channel(self, channel_name):
        self.current_channel = channel_name
        self.current_channel_type = "channel"
        self.channel_info.setText(f"# {channel_name}")
        self.message_input.setPlaceholderText(f"Message #{channel_name}")
        
        self.clear_messages()
        
        if channel_name in self.message_history:
            for author, content, server in self.message_history[channel_name]:
                self.add_message_to_display(content, author, channel_name, server)
        else:
            welcome_msg = MessageWidget("System", f"Welcome to #{channel_name}", "system")
            self.messages_layout.insertWidget(self.messages_layout.count() - 1, welcome_msg)

    def select_dm(self, username):
        self.current_channel = username
        self.current_channel_type = "dm"
        self.channel_info.setText(f"💬 {username}")
        self.message_input.setPlaceholderText(f"Message {username}")
        
        self.clear_messages()
        
        if username in self.unread_dms:
            self.unread_dms.remove(username)
            self.dm_notifications.pop(username, None)
            self.update_dm_badge()
        
        if username in self.message_history:
            for author, content, server in self.message_history[username]:
                self.add_message_to_display(content, author, username, server)
        else:
            welcome_msg = MessageWidget("System", f"Started conversation with {username}", "system")
            self.messages_layout.insertWidget(self.messages_layout.count() - 1, welcome_msg)

    def clear_messages(self):
        while self.messages_layout.count() > 1:
            item = self.messages_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

    def create_dm_with_user(self, username):
        if self.bot_running and self.bot_core:
            self.bot_core.run_async(self.bot_core.create_dm(username))

    def show_user_info(self, username):
        if self.bot_running and self.bot_core:
            def handle_user_info():
                try:
                    QMessageBox.information(self, "Info", "User info feature needs async implementation")
                except Exception as e:
                    QMessageBox.warning(self, "Error", f"Could not fetch user info: {e}")
            
            handle_user_info()

    def show_user_search(self):
        if self.bot_core and hasattr(self.bot_core, 'server_members') and self.bot_core.server_members:
            dialog = UserSearchDialog([member.name for member in self.bot_core.server_members])
            dialog.user_selected.connect(self.create_dm_with_user)
            dialog.exec()
        else:
            QMessageBox.information(self, "Info", "No server members loaded yet")

    def show_embed_builder(self):
        dialog = EmbedBuilderDialog()
        dialog.embed_created.connect(self.on_embed_created)
        dialog.exec()

    def on_embed_created(self, embed_data):
        if self.current_channel and self.bot_running and self.bot_core:
            if self.current_channel_type == "channel":
                self.bot_core.run_async(self.bot_core.send_message(self.current_channel, "", embed_data))
            else:
                self.bot_core.run_async(self.bot_core.send_dm(self.current_channel, "", embed_data))

    def show_emoji_picker(self):
        if self.bot_core and self.bot_core.server_emojis:
            dialog = EmojiPicker(self.bot_core.server_emojis)
            dialog.emoji_selected.connect(self.insert_emoji)
            dialog.exec()
        else:
            QMessageBox.information(self, "Info", "No server emojis available")

    def insert_emoji(self, emoji_str):
        current_text = self.message_input.text()
        self.message_input.setText(current_text + emoji_str)

    def send_message(self):
        message = self.message_input.text().strip()
        if message and self.current_channel and self.bot_running and self.bot_core:
            if self.current_channel not in self.message_history:
                self.message_history[self.current_channel] = []
            
            if self.current_channel_type == "channel":
                self.message_history[self.current_channel].append(("You", message, "current"))
                self.add_message_to_display(message, "You", self.current_channel, "current")
                self.bot_core.run_async(self.bot_core.send_message(self.current_channel, message))
            else:
                self.message_history[self.current_channel].append(("You", message, "DM"))
                self.add_message_to_display(message, "You", self.current_channel, "DM")
                self.bot_core.run_async(self.bot_core.send_dm(self.current_channel, message))
            
            self.message_input.clear()

    def cancel_reply(self):
        self.reply_area.setVisible(False)
        self.replying_to = None

    def on_server_emojis_updated(self, emojis):
        self.server_emojis = emojis

    def on_dm_created(self, username):
        QMessageBox.information(self, "DM Created", f"DM created with {username}")

    def on_send_roblox_message(self, username, message):
        if self.bot_running and self.bot_core:
            print(f"Sending Roblox message to {username}: {message}")
            future = self.bot_core.run_async(self.bot_core.send_roblox_message(username, message))
            if future:
                future.add_done_callback(lambda f: self.check_roblox_message_result(f, username))

    def check_roblox_message_result(self, future, username):
        try:
            result = future.result(timeout=10)
            print(f"Roblox message to {username} result: {result}")
        except Exception as e:
            print(f"Roblox message error: {e}")

    def on_roblox_message_sent(self, username, message):
        QMessageBox.information(self, "Roblox Message", f"Message sent to {username}")

    def on_refresh_roblox_friends(self):
        if self.bot_running and self.bot_core:
            self.bot_core.run_async(self.bot_core.get_roblox_friends())

    def on_roblox_status(self, status):
        print(f"Roblox status: {status}")
        if "Connected" in status:
            self.roblox_status.setText(f"🎮 Roblox: {status}")
            self.roblox_status.setStyleSheet("color: #3ba55d; font-size: 12px;")
        else:
            self.roblox_status.setText(f"🎮 Roblox: {status}")
            self.roblox_status.setStyleSheet("color: #ed4245; font-size: 12px;")

    def closeEvent(self, event):
        try:
            if hasattr(self, 'bot_thread') and self.bot_thread:
                self.bot_thread.stop()
                self.bot_thread.quit()
                self.bot_thread.wait(2000)
        except Exception as e:
            print(f"Cleanup error: {e}")
            
        self.tray_icon.hide()
        event.accept()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = DiscordGUI()
    window.show()
    sys.exit(app.exec())