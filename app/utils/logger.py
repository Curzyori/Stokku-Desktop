"""
Modul Logging Berotasi dan Penangkap Galat Global (Production Readiness)
PIC: YUKEN VELINO (15260767) - Kelompok 4 Dasar Pemrograman 15.1C.30
"""

# =====================================================================
# GAMBARAN BESAR FILE INI
# Mencatat kejadian penting & error ke file 'logs/stokku.log' (semacam buku harian
# aplikasi). Kalau aplikasi crash, penyebabnya bisa dilacak dari file ini.
# =====================================================================
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
import sys

from app.utils.paths import get_data_dir

# Lokasi file log default: <folder data>/logs/stokku.log
DEFAULT_LOG_PATH = get_data_dir() / "logs" / "stokku.log"


# [LOG] Siapkan pencatat (logger) yang menulis ke file
# 'Berotasi' = kalau file sudah 1 MB, dibuat file baru; disimpan maks 3 file lama,
# jadi file log tidak membengkak memenuhi hardisk.
def get_logger(
    nama: str = "stokku", log_path: str | Path = DEFAULT_LOG_PATH
) -> logging.Logger:
    """Mengembalikan logger dengan RotatingFileHandler tanpa menduplikasi handler."""
    tujuan = Path(log_path)
    # Buat folder logs kalau belum ada
    tujuan.parent.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger(nama)
    logger.setLevel(logging.INFO)
    logger.propagate = False

    # Cek supaya handler tidak dipasang 2x (kalau dipasang 2x, setiap log tercatat dobel)
    target_str = str(tujuan.resolve())
    sudah_ada = any(
        isinstance(h, RotatingFileHandler)
        and getattr(h, "baseFilename", None) == target_str
        for h in logger.handlers
    )
    if not sudah_ada:
        handler = RotatingFileHandler(
            tujuan,
            maxBytes=1_000_000,
            backupCount=3,
            encoding="utf-8",
        )
        # Format tiap baris log, contoh: 2026-12-19 10:00:00 [ERROR] stokku: pesan
        formatter = logging.Formatter(
            "%(asctime)s [%(levelname)s] %(name)s: %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)

    return logger


# [LOG][P10-Eksepsi] Penangkap error GLOBAL
# Kalau ada error yang tidak tertangkap di mana pun, error itu tetap dicatat
# ke file log sebelum aplikasi berhenti. Ctrl+C (KeyboardInterrupt) dikecualikan.
def pasang_penangkap_error_global(logger: logging.Logger | None = None) -> None:
    """Mencatat seluruh eksepsi Python tak tertangani selain KeyboardInterrupt."""
    log = logger or get_logger()

    def _tangani_eksepsi(exc_type, exc_value, exc_tb) -> None:
        if issubclass(exc_type, KeyboardInterrupt):
            sys.__excepthook__(exc_type, exc_value, exc_tb)
            return
        log.critical(
            "Kesalahan fatal tak tertangani", exc_info=(exc_type, exc_value, exc_tb)
        )
        sys.__excepthook__(exc_type, exc_value, exc_tb)

    # Ganti penanganan error bawaan Python dengan fungsi di atas
    sys.excepthook = _tangani_eksepsi
