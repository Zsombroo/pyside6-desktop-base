from PySide6.QtCore import (
    QCoreApplication,
    QLocale,
    QObject,
    QSettings,
    QTranslator,
)

from app.paths import TRANSLATIONS_DIR

__all__ = ["DEFAULT_LANGUAGE", "TRANSLATIONS_DIR", "Translator", "translator"]

DEFAULT_LANGUAGE = "hu_HU"


class Translator(QObject):
    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._current_language: str | None = None
        self._translator: QTranslator | None = None

    def load_settings(self) -> None:
        settings = QSettings()
        self.set_language(str(settings.value("language", DEFAULT_LANGUAGE, type=str)))

    def save_settings(self) -> None:
        settings = QSettings()
        settings.setValue("language", self._current_language)

    def set_language(self, language: str) -> None:
        if self._install(language):
            self.save_settings()

    def _install(self, language: str) -> bool:
        if language == self._current_language:
            return True

        translation_file = TRANSLATIONS_DIR / f"{language}.qm"
        if not translation_file.exists():
            print(f"Translation file not found: {translation_file}")
            return False

        new_translator = QTranslator()
        if not new_translator.load(str(translation_file)):
            print(f"Failed to load translation file: {translation_file}")
            return False

        if self._translator:
            QCoreApplication.removeTranslator(self._translator)
        # Number formatting follows the UI language (set before LanguageChange).
        QLocale.setDefault(QLocale(language))
        QCoreApplication.installTranslator(new_translator)
        self._translator = new_translator
        self._current_language = language
        return True


translator = Translator()
