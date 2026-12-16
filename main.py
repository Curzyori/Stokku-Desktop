"""
Titik Masuk Utama Aplikasi Desktop Stokku Desktop (Fase 2 - UAS)
PIC: YUKEN VELINO (15260767) - Kelompok 4 Dasar Pemrograman 15.1C.30
"""

from app.ui.main_window import StokkuApp
from app.utils.logger import pasang_penangkap_error_global


def main() -> None:
    pasang_penangkap_error_global()
    app = StokkuApp()
    app.jalankan()


if __name__ == "__main__":
    main()
