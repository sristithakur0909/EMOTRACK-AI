import sys

from PySide6.QtWidgets import QApplication
from dashboard.interface import MainWindow


def main():
    app = QApplication(sys.argv)

    app.setApplicationName("EMOTRACK AI")
    app.setOrganizationName("EMOTRACK AI")

    window = MainWindow()
    window.showMaximized()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
