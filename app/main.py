import sys

from PySide6.QtCore import QCoreApplication
from PySide6.QtWidgets import QApplication

from app.gui.main_window import MainWindow
from app.i18n import translator
from app.metadata import load_metadata


def configure_application() -> None:
    """Application identity for QSettings paths, taken from pyproject.toml."""
    meta = load_metadata()
    QCoreApplication.setOrganizationName(meta.organization)
    QCoreApplication.setApplicationName(meta.name)
    QCoreApplication.setApplicationVersion(meta.version)


def main() -> int:
    configure_application()
    app = QApplication(sys.argv)
    translator.load_settings()
    main_window = MainWindow()
    main_window.show()
    return app.exec()
