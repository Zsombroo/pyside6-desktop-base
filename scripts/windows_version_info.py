"""Write a PyInstaller version resource for the Windows executable.

Name, version, title, organization and description come from pyproject.toml
(via ``app.metadata``), so the exe's Details tab always matches the release.

Usage: python scripts/windows_version_info.py <output file>
"""

import re
import sys
from collections.abc import Sequence
from pathlib import Path

# Run from the repository root: make the package importable without installing.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.metadata import load_metadata  # noqa: E402

_VERSION_RE = re.compile(r"^\d+(\.\d+){1,3}$")
_MAX_PART = 0xFFFF  # each part is a 16-bit field in the Windows resource


def version_tuple(text: str) -> tuple[int, int, int, int]:
    """'1.0.0' -> (1, 0, 0, 0). Only plain numeric versions are valid on Windows."""
    if not _VERSION_RE.match(text):
        raise ValueError(f"not a numeric version with 2-4 parts: {text!r}")
    parts = [int(p) for p in text.split(".")]
    if any(p > _MAX_PART for p in parts):
        raise ValueError(f"version part larger than {_MAX_PART}: {text!r}")
    padded = parts + [0] * (4 - len(parts))
    return padded[0], padded[1], padded[2], padded[3]


def render_version_info(
    *, version: str, company: str, product: str, description: str, exe_name: str
) -> str:
    numbers = version_tuple(version)
    strings = {
        "CompanyName": company,
        "FileDescription": description,
        "FileVersion": version,
        "InternalName": Path(exe_name).stem,
        "OriginalFilename": exe_name,
        "ProductName": product,
        "ProductVersion": version,
    }
    string_structs = ",\n".join(
        f"          StringStruct({key!r}, {value!r})" for key, value in strings.items()
    )
    return f"""VSVersionInfo(
  ffi=FixedFileInfo(
    filevers={numbers},
    prodvers={numbers},
    mask=0x3f,
    flags=0x0,
    OS=0x40004,
    fileType=0x1,
    subtype=0x0,
    date=(0, 0)
  ),
  kids=[
    StringFileInfo([
      StringTable(
        '040904B0',
        [
{string_structs}
        ])
    ]),
    VarFileInfo([VarStruct('Translation', [1033, 1200])])
  ]
)
"""


def main(argv: Sequence[str]) -> int:
    if len(argv) != 1:
        print(__doc__, file=sys.stderr)
        return 2
    meta = load_metadata()
    text = render_version_info(
        version=meta.version,
        company=meta.organization,
        product=meta.title,
        description=meta.description or meta.title,
        exe_name=f"{meta.name}.exe",
    )
    Path(argv[0]).write_text(text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
