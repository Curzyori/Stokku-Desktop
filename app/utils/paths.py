"""
Modul Resolver Path Aman untuk Mode Sumber dan Mode Bundle Binary (PyInstaller)
PIC: YUKEN VELINO (15260767) - Kelompok 4 Dasar Pemrograman 15.1C.30
"""

# =====================================================================
# GAMBARAN BESAR FILE INI
# Menentukan DI FOLDER MANA database & log disimpan, dan di mana file gambar/aset
# berada. Perlu dibedakan karena aplikasi bisa dijalankan 2 cara:
#   1) dari kode sumber  : python main.py
#   2) dari file .exe     : hasil bungkus PyInstaller (sys.frozen = True)
# =====================================================================
from pathlib import Path
import sys


# [UTIL] Folder penyimpanan data permanen (database stokku.db & folder logs)
def get_data_dir() -> Path:
    """Mengembalikan direktori permanen untuk menyimpan database dan berkas log."""
    # Jalan sebagai .exe/aplikasi terbungkus?
    if getattr(sys, "frozen", False):
        # macOS: simpan di ~/Library/Application Support/StokkuDesktop
        if sys.platform == "darwin":
            return Path.home() / "Library" / "Application Support" / "StokkuDesktop"
        # Windows/Linux: simpan di folder yang sama dengan file .exe
        return Path(sys.executable).resolve().parent
    # Jalan dari kode sumber: pakai folder utama proyek (naik 2 tingkat dari app/utils)
    return Path(__file__).resolve().parents[2]


# [UTIL] Lokasi file aset (ikon, gambar) baik saat dari kode sumber maupun .exe
def get_asset_path(*parts: str) -> Path:
    """Mengembalikan path aset yang kompatibel dengan mode sumber dan PyInstaller (_MEIPASS)."""
    # _MEIPASS = folder sementara tempat PyInstaller mengekstrak aset saat .exe dijalankan
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS).joinpath(*parts)
    return Path(__file__).resolve().parents[2].joinpath(*parts)
