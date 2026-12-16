"""
Modul Resolver Path Aman untuk Mode Sumber dan Mode Bundle Binary (PyInstaller)
PIC: YUKEN VELINO (15260767) - Kelompok 4 Dasar Pemrograman 15.1C.30
"""

from pathlib import Path
import sys


def get_data_dir() -> Path:
    """Mengembalikan direktori permanen untuk menyimpan database dan berkas log."""
    if getattr(sys, "frozen", False):
        if sys.platform == "darwin":
            return Path.home() / "Library" / "Application Support" / "StokkuDesktop"
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parents[2]


def get_asset_path(*parts: str) -> Path:
    """Mengembalikan path aset yang kompatibel dengan mode sumber dan PyInstaller (_MEIPASS)."""
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS).joinpath(*parts)
    return Path(__file__).resolve().parents[2].joinpath(*parts)
