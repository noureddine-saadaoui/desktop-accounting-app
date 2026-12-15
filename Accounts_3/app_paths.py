"""Resolve read-only bundled resources and writable per-user data separately."""
import os
import sys
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.engine import URL


def resource_path(*parts):
    return Path(__file__).resolve().parent.joinpath(*parts)


def data_directory():
    override = os.getenv("APP_DATA_DIR", "").strip()
    if override:
        directory = Path(override).expanduser()
    elif sys.platform == "win32":
        directory = Path(os.getenv("LOCALAPPDATA") or Path.home() / "AppData" / "Local") / "AccountingDesktop"
    elif sys.platform == "darwin":
        directory = Path.home() / "Library" / "Application Support" / "AccountingDesktop"
    else:
        directory = Path(os.getenv("XDG_DATA_HOME") or Path.home() / ".local" / "share") / "AccountingDesktop"
    directory = directory.resolve()
    if directory == resource_path().resolve():
        raise ValueError("APP_DATA_DIR must not be the application source or bundle directory.")
    return directory


def database_path():
    return data_directory() / "accounting.db"


def database_engine(path):
    # URL.create handles Windows paths without interpreting characters as URL syntax.
    return create_engine(URL.create("sqlite", database=str(Path(path).resolve())), echo=False)


def arabic_font_path():
    """Use a configured or installed Arabic-capable font; never bundle proprietary fonts."""
    override = os.getenv("APP_ARABIC_FONT", "").strip()
    if override:
        path = Path(override).expanduser()
        if not path.is_file():
            raise FileNotFoundError("APP_ARABIC_FONT must identify an existing TTF font.")
        return path
    windows = Path(os.getenv("WINDIR") or "C:/Windows") / "Fonts"
    candidates = [
        windows / "arial.ttf",
        windows / "tahoma.ttf",
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
        Path("/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf"),
        Path("/System/Library/Fonts/Supplemental/Arial.ttf"),
    ]
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    raise FileNotFoundError("Install an Arabic-capable TTF or configure APP_ARABIC_FONT locally.")
