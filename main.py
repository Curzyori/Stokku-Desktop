"""
Titik Masuk Utama Aplikasi Desktop Stokku Desktop (Fase 2 - UAS)
PIC: YUKEN VELINO (15260767) - Kelompok 4 Dasar Pemrograman 15.1C.30
"""

# [MENU] TITIK MASUK APLIKASI DESKTOP. Jalankan dengan: python main.py
# Urutan: pasang pencatat error global -> buat aplikasi -> tampilkan login -> jendela utama
from app.ui.main_window import StokkuApp
from app.utils.logger import pasang_penangkap_error_global


# Fungsi utama yang dijalankan pertama kali
def main() -> None:
    # Semua error tak terduga akan dicatat ke logs/stokku.log
    pasang_penangkap_error_global()
    # Membuat jendela, database, dan semua layanan (lihat app/ui/main_window.py)
    app = StokkuApp()
    # Tampilkan dialog login, lalu jendela utama
    app.jalankan()


# Hanya berjalan kalau file ini dieksekusi langsung (bukan di-import)
if __name__ == "__main__":
    main()
