from PySide6.QtCore import QEvent, QSettings, Qt
from PySide6.QtGui import QCloseEvent, QShowEvent
from PySide6.QtWidgets import QLabel, QMainWindow

from app.gui.navigation import MenuBar
from app.metadata import load_metadata

DEFAULT_SIZE = (800, 600)


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self._metadata = load_metadata()

        self.menu_bar = MenuBar()
        self.setMenuBar(self.menu_bar)

        # Placeholder: replace with the application's own central widget.
        self._placeholder = QLabel()
        self._placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setCentralWidget(self._placeholder)

        self._retranslate()

    def changeEvent(self, event: QEvent) -> None:
        if event.type() == QEvent.Type.LanguageChange:
            self._retranslate()
        super().changeEvent(event)

    def _retranslate(self) -> None:
        self.setWindowTitle(f"{self._metadata.title} {self._metadata.version}")
        self._placeholder.setText(self.tr("Your application starts here."))

    def showEvent(self, event: QShowEvent) -> None:
        geometry = QSettings().value("geometry")
        if geometry:
            self.restoreGeometry(geometry)
        else:
            self.resize(*DEFAULT_SIZE)
        super().showEvent(event)

    def closeEvent(self, event: QCloseEvent) -> None:
        QSettings().setValue("geometry", self.saveGeometry())
        super().closeEvent(event)
