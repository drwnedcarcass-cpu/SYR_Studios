from PyQt5.QtWidgets import QApplication
from gui import DiscordGUI
import sys

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = DiscordGUI()
    window.show()
    sys.exit(app.exec())