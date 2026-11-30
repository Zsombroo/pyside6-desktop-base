from collections.abc import Iterator

import pytest
from PySide6.QtCore import QCoreApplication, QLocale, QSettings
from pytestqt.qtbot import QtBot

from app.i18n import TRANSLATIONS_DIR, Translator

requires_qm = pytest.mark.skipif(
    not (TRANSLATIONS_DIR / "hu_HU.qm").exists(),
    reason="translations not compiled (run pyside6-lrelease)",
)


@pytest.fixture
def translator(qtbot: QtBot) -> Iterator[Translator]:
    instance = Translator()
    yield instance
    instance.set_language("en_US")
    QLocale.setDefault(QLocale("en_US"))


@requires_qm
def test_switching_language_translates_and_is_saved(translator: Translator) -> None:
    translator.set_language("hu_HU")
    assert QCoreApplication.translate("MenuBar", "Language") == "Nyelv"
    assert QSettings().value("language") == "hu_HU"
    assert QLocale().name() == "hu_HU"

    translator.set_language("en_US")
    assert QCoreApplication.translate("MenuBar", "Language") == "Language"
    assert QSettings().value("language") == "en_US"
    assert QLocale().name() == "en_US"


@requires_qm
def test_saved_language_is_loaded(translator: Translator) -> None:
    QSettings().setValue("language", "en_US")
    translator.load_settings()
    assert QCoreApplication.translate("MenuBar", "Language") == "Language"


@requires_qm
def test_default_language_is_hungarian(translator: Translator) -> None:
    translator.load_settings()
    assert QCoreApplication.translate("MenuBar", "Language") == "Nyelv"


def test_unknown_language_is_ignored(translator: Translator) -> None:
    translator.set_language("xx_XX")
    assert QSettings().value("language") is None
