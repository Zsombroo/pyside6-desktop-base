"""Shared test fixtures."""

import os
from collections.abc import Iterator

import pytest
from PySide6.QtCore import QCoreApplication, QSettings

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


@pytest.fixture(scope="session", autouse=True)
def isolated_settings(tmp_path_factory: pytest.TempPathFactory) -> Iterator[None]:
    """Keep QSettings writes (language, geometry) out of the user's config."""
    QCoreApplication.setOrganizationName("app-tests")
    QCoreApplication.setApplicationName("app-tests")
    QSettings.setDefaultFormat(QSettings.Format.IniFormat)
    QSettings.setPath(
        QSettings.Format.IniFormat,
        QSettings.Scope.UserScope,
        str(tmp_path_factory.mktemp("settings")),
    )
    yield


@pytest.fixture(autouse=True)
def clean_settings() -> None:
    """Each test starts with empty settings."""
    QSettings().clear()
