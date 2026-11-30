from collections.abc import Iterator

import pytest
from PySide6.QtCore import QCoreApplication, QSettings
from PySide6.QtWidgets import QLabel
from pytestqt.qtbot import QtBot

from app.gui.main_window import MainWindow
from app.i18n import TRANSLATIONS_DIR, translator
from app.main import configure_application
from app.metadata import load_metadata


@pytest.fixture
def window(qtbot: QtBot) -> MainWindow:
    widget = MainWindow()
    qtbot.addWidget(widget)
    return widget


@pytest.fixture
def restore_app_names() -> Iterator[None]:
    org = QCoreApplication.organizationName()
    name = QCoreApplication.applicationName()
    yield
    QCoreApplication.setOrganizationName(org)
    QCoreApplication.setApplicationName(name)


def test_title_shows_app_title_and_version(window: MainWindow) -> None:
    meta = load_metadata()
    assert window.windowTitle() == f"{meta.title} {meta.version}"


def test_has_placeholder_and_language_menu(window: MainWindow) -> None:
    assert isinstance(window.centralWidget(), QLabel)
    menus = [action.text() for action in window.menuBar().actions()]
    assert menus == ["Language"]


def test_geometry_is_remembered(qtbot: QtBot) -> None:
    first = MainWindow()
    qtbot.addWidget(first)
    first.show()
    first.resize(640, 480)
    first.close()
    assert QSettings().value("geometry") is not None

    second = MainWindow()
    qtbot.addWidget(second)
    second.show()
    assert (second.width(), second.height()) == (640, 480)


@pytest.mark.skipif(
    not (TRANSLATIONS_DIR / "hu_HU.qm").exists(), reason="translations not compiled"
)
def test_language_menu_retranslates_window(window: MainWindow, qtbot: QtBot) -> None:
    menu = window.menu_bar
    label = window.centralWidget()
    assert isinstance(label, QLabel)
    try:
        # LanguageChange events reach widgets through the event loop.
        menu.hungarian_action.trigger()
        qtbot.waitUntil(lambda: menu.actions()[0].text() == "Nyelv")
        assert label.text() == "Itt kezdődik az alkalmazásod."
        menu.english_action.trigger()
        qtbot.waitUntil(lambda: menu.actions()[0].text() == "Language")
        assert label.text() == "Your application starts here."
    finally:
        translator.set_language("en_US")


def test_configure_application_uses_pyproject(restore_app_names: None) -> None:
    meta = load_metadata()
    configure_application()
    assert QCoreApplication.organizationName() == meta.organization
    assert QCoreApplication.applicationName() == meta.name
    assert QCoreApplication.applicationVersion() == meta.version
