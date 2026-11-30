"""Where bundled resources (translations, pyproject.toml) live.

In development that is the repository root; in a PyInstaller build it is the
folder the executable unpacks itself into (``sys._MEIPASS``).
"""

import sys
from pathlib import Path

if getattr(sys, "frozen", False):
    ROOT = Path(getattr(sys, "_MEIPASS", ""))
else:
    ROOT = Path(__file__).resolve().parent.parent

TRANSLATIONS_DIR = ROOT / "translations"
PYPROJECT = ROOT / "pyproject.toml"
