from PySide6.QtCore import QEvent
from PySide6.QtWidgets import QMenuBar, QWidget

from app.i18n import translator


class MenuBar(QMenuBar):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)

        self._language_menu = self.addMenu("")
        self.hungarian_action = self._language_menu.addAction("")
        self.english_action = self._language_menu.addAction("")

        self.hungarian_action.triggered.connect(
            lambda: translator.set_language("hu_HU")
        )
        self.english_action.triggered.connect(lambda: translator.set_language("en_US"))

        self._retranslate()

    def changeEvent(self, event: QEvent) -> None:
        if event.type() == QEvent.Type.LanguageChange:
            self._retranslate()
        super().changeEvent(event)

    def _retranslate(self) -> None:
        self._language_menu.setTitle(self.tr("Language"))
        self.hungarian_action.setText(self.tr("Hungarian"))
        self.english_action.setText(self.tr("English"))
