"""
Jendela Utama Aplikasi Desktop Dual-Theme Stokku Desktop (Sesuai DESIGN.md)
PIC: MAHARDIKA ATHAILLAH (15260673) - Kelompok 4 Dasar Pemrograman 15.1C.30
"""

# =====================================================================
# GAMBARAN BESAR FILE INI (JENDELA UTAMA APLIKASI)
# Tata letak layar:
#   +-----------+------------------------------------------+
#   | SIDEBAR   | Judul halaman                            |
#   | - Stok    | [Kartu: SKU | Unit | Kritis | Nilai Modal]|
#   | - Riwayat | +--------------------------------------+ |
#   | - Laporan | |  Isi halaman (tabel/laporan)         | |
#   | [Tema]    | +--------------------------------------+ |
#   | [PIN] ... |                                          |
#   +-----------+------------------------------------------+
# Ada 3 halaman: Stok Barang, Riwayat Mutasi, Laporan & Backup (khusus Owner).
# File ini hanya mengatur TAMPILAN & TOMBOL. Saat tombol ditekan, pekerjaannya
# diteruskan ke StokService / PandasReporter / AuthService.
# =====================================================================
from pathlib import Path
import signal
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from app.database.db_manager import DEFAULT_DB_PATH, DatabaseManager
from app.reports.pandas_reporter import PandasReporter, cek_ketersediaan_pandas
from app.services.auth_service import ROLE_OWNER, AuthService
from app.services.stok_service import StokService
from app.ui.dialogs import (
    BarangFormDialog,
    MutasiDialog,
    MutasiMassalDialog,
    ProfilGudangDialog,
)
from app.ui.login_dialog import LoginDialog, UbahPinDialog, pusatkan_jendela
from app.ui.table_view import RiwayatTableView, StokTableView, format_rupiah
from app.ui.theme import THEMES, muat_ikon_logo, terapkan_ttk_style
from app.utils.logger import DEFAULT_LOG_PATH, get_logger


# [UI] Kelas aplikasi utama
class StokkuApp:
    """Aplikasi utama GUI Tkinter dengan sidebar navigasi dan tema Terang/Gelap."""

    # [UI] Persiapan awal aplikasi (dijalankan sekali saat program dibuka):
    # 1) siapkan log, database, layanan login, layanan stok, layanan laporan
    # 2) siapkan variabel status (peran, tema, halaman aktif, filter)
    # 3) buat jendela & semua komponen tampilan
    def __init__(
        self,
        db_path: str | Path = DEFAULT_DB_PATH,
        role_awal: str | None = None,
        log_path: str | Path = DEFAULT_LOG_PATH,
        tema_awal: str = "light",
    ) -> None:
        self.logger = get_logger(log_path=log_path)
        # init_db = buat tabel database kalau belum ada
        self.db = DatabaseManager(db_path)
        self.db.init_db()
        self.auth = AuthService(self.db)
        self.stok_service = StokService(self.db, self.auth)
        self.reporter = PandasReporter(self.stok_service)

        # Status aplikasi saat ini (peran yang login, tema, halaman, filter yang aktif)
        self.role_aktif: str = role_awal or ROLE_OWNER
        self.tema_aktif: str = tema_awal if tema_awal in THEMES else "light"
        self.halaman_aktif: str = "stok"
        self.hanya_kritis_aktif: bool = False
        self.filter_riwayat_aktif: str = "SEMUA"

        # Buat jendela utama Tkinter, ukuran minimal 1040x640
        self.root = tk.Tk()
        # Kalau ada error di tampilan, tangani lewat _tangani_error_tk (dicatat ke log + pop-up)
        self.root.report_callback_exception = self._tangani_error_tk
        self.root.title("Stokku Desktop - Sistem Manajemen Stok Gudang UMKM")
        self.root.minsize(1040, 640)
        pusatkan_jendela(self.root, 1180, 720)

        self._ikon_logo = muat_ikon_logo()
        if self._ikon_logo is not None:
            self.root.iconphoto(True, self._ikon_logo)

        # [UI] Kolom pencarian: setiap kali diketik, tabel stok langsung disaring ulang
        self.var_cari = tk.StringVar()
        self.var_cari.trace_add("write", lambda *_args: self.muat_tabel_stok())

        # StringVar = variabel teks yang otomatis memperbarui label di layar ketika nilainya diubah
        self.var_judul_halaman = tk.StringVar(value="Daftar Stok Barang")
        self.var_subjudul_halaman = tk.StringVar(
            value="Pantau sisa stok fisik, status kritis, dan catat mutasi harian"
        )
        self.var_badge_role = tk.StringVar()
        self.var_teks_tema = tk.StringVar(value="Mode Gelap")
        # Nilai 4 kartu ringkasan di bagian atas
        self.var_total_sku = tk.StringVar(value="0")
        self.var_total_unit = tk.StringVar(value="0")
        self.var_total_kritis = tk.StringVar(value="0")
        self.var_total_modal = tk.StringVar(value="Rp 0")
        self.var_stat_pandas = tk.StringVar(value="")
        self.var_status_stok = tk.StringVar(value="")
        self.var_status_riwayat = tk.StringVar(value="")

        self.tombol_nav: dict[str, tk.Button] = {}
        self.tombol_filter_riwayat: dict[str, ttk.Button] = {}
        self._kartu_ringkasan: list[tuple[tk.Frame, tk.Label, tk.Label]] = []
        self._frame_halaman: dict[str, tk.Frame] = {}

        self._bangun_kerangka()
        self._pasang_pintasan_keyboard()
        self.terapkan_tema(self.tema_aktif)

        if role_awal is not None:
            self.terapkan_peran(role_awal)

    # [UI] Kerangka utama: sidebar di kiri, area konten di kanan
    def _bangun_kerangka(self) -> None:
        self.wadah_utama = tk.Frame(self.root)
        self.wadah_utama.pack(fill="both", expand=True)

        self.sidebar = tk.Frame(self.wadah_utama, width=228)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        self.pemisah_sidebar = tk.Frame(self.wadah_utama, width=1)
        self.pemisah_sidebar.pack(side="left", fill="y")

        self.konten = tk.Frame(self.wadah_utama)
        self.konten.pack(side="left", fill="both", expand=True)

        self._bangun_sidebar()
        self._bangun_header_konten()
        self._bangun_kartu_ringkasan()
        self._bangun_halaman()

    # [UI][MENU] Bangun SIDEBAR: logo + nama gudang, 3 tombol menu,
    # lalu di bawah: label peran, tombol Tema, Profil Gudang, Ubah PIN, Ganti Akun
    def _bangun_sidebar(self) -> None:
        self.brand_box = tk.Frame(self.sidebar, padx=16, pady=18)
        self.brand_box.pack(fill="x")

        if self._ikon_logo is not None:
            self.lbl_logo = tk.Label(self.brand_box, image=self._ikon_logo)
            self.lbl_logo.pack(side="left", padx=(0, 10))
        else:
            self.lbl_logo = None

        brand_teks = tk.Frame(self.brand_box)
        brand_teks.pack(side="left", fill="x")
        self.brand_teks_box = brand_teks

        self.lbl_brand_judul = tk.Label(
            brand_teks, text="Stokku Desktop", font=("Noto Sans", 12, "bold")
        )
        self.lbl_brand_judul.pack(anchor="w")
        self.lbl_brand_sub = tk.Label(
            brand_teks, text="Gudang UMKM Luring", font=("Noto Sans", 8)
        )
        self.lbl_brand_sub.pack(anchor="w")

        self.nav_box = tk.Frame(self.sidebar, padx=12, pady=8)
        self.nav_box.pack(fill="x")

        self.lbl_nav_judul = tk.Label(
            self.nav_box, text="Menu Utama", font=("Noto Sans", 8, "bold")
        )
        self.lbl_nav_judul.pack(anchor="w", padx=6, pady=(0, 6))

        # [P05-Perulangan] Buat 3 tombol menu sekaligus
        for key, label in (
            ("stok", "Stok Barang"),
            ("riwayat", "Riwayat Mutasi"),
            ("laporan", "Laporan & Backup"),
        ):
            btn = tk.Button(
                self.nav_box,
                text=f"  {label}",
                anchor="w",
                relief="flat",
                bd=0,
                padx=10,
                pady=8,
                cursor="hand2",
                font=("Noto Sans", 10),
                command=lambda k=key: self.pilih_halaman(k),
            )
            btn.pack(fill="x", pady=2)
            self.tombol_nav[key] = btn

        self.sidebar_footer = tk.Frame(self.sidebar, padx=14, pady=16)
        self.sidebar_footer.pack(side="bottom", fill="x")

        # Label peran (badge): 'PERAN: OWNER' / 'PERAN: KARYAWAN'
        self.lbl_badge_role = tk.Label(
            self.sidebar_footer,
            textvariable=self.var_badge_role,
            font=("Noto Sans", 8, "bold"),
            fg="#FFFFFF",
            padx=8,
            pady=5,
        )
        self.lbl_badge_role.pack(fill="x", pady=(0, 10))

        self.btn_tema = ttk.Button(
            self.sidebar_footer,
            textvariable=self.var_teks_tema,
            command=self.toggle_tema,
        )
        self.btn_tema.pack(fill="x", pady=(0, 6))

        self.btn_profil_gudang = ttk.Button(
            self.sidebar_footer, text="Profil Gudang", command=self._buka_profil_gudang
        )
        self.btn_profil_gudang.pack(fill="x", pady=(0, 6))

        self.btn_ubah_pin = ttk.Button(
            self.sidebar_footer, text="Ubah PIN", command=self._buka_ubah_pin
        )
        self.btn_ubah_pin.pack(fill="x", pady=(0, 6))

        self.btn_ganti_akun = ttk.Button(
            self.sidebar_footer, text="Ganti Akun", command=self._ganti_akun
        )
        self.btn_ganti_akun.pack(fill="x")

    # [UI] Judul & subjudul halaman di bagian atas konten
    def _bangun_header_konten(self) -> None:
        self.header_konten = tk.Frame(self.konten, padx=24, pady=14)
        self.header_konten.pack(fill="x")

        self.lbl_judul_halaman = tk.Label(
            self.header_konten,
            textvariable=self.var_judul_halaman,
            font=("Noto Sans", 16, "bold"),
        )
        self.lbl_judul_halaman.pack(anchor="w")

        self.lbl_subjudul_halaman = tk.Label(
            self.header_konten,
            textvariable=self.var_subjudul_halaman,
            font=("Noto Sans", 9),
        )
        self.lbl_subjudul_halaman.pack(anchor="w", pady=(2, 0))

    # [UI][KEUANGAN] 4 KARTU RINGKASAN di atas tabel:
    # Total Jenis Barang (SKU), Total Unit Fisik, Perlu Restock (Kritis),
    # Estimasi Nilai Modal (= SUM stok x harga beli; Karyawan melihat 'Terkunci')
    def _bangun_kartu_ringkasan(self) -> None:
        self.wadah_kartu = tk.Frame(self.konten, padx=24, pady=4)
        self.wadah_kartu.pack(fill="x")

        spesifikasi = [
            ("Total Jenis Barang (SKU)", self.var_total_sku),
            ("Total Unit Fisik", self.var_total_unit),
            ("Perlu Restock (Kritis)", self.var_total_kritis),
            ("Estimasi Nilai Modal", self.var_total_modal),
        ]

        for idx, (judul, var) in enumerate(spesifikasi):
            kartu = tk.Frame(
                self.wadah_kartu, highlightthickness=1, padx=14, pady=10
            )
            kartu.grid(row=0, column=idx, sticky="nsew", padx=(0 if idx == 0 else 10, 0))
            lbl_judul = tk.Label(kartu, text=judul, font=("Noto Sans", 9))
            lbl_judul.pack(anchor="w")
            lbl_nilai = tk.Label(
                kartu, textvariable=var, font=("DejaVu Sans Mono", 14, "bold")
            )
            lbl_nilai.pack(anchor="w", pady=(4, 0))
            self._kartu_ringkasan.append((kartu, lbl_judul, lbl_nilai))
            if judul == "Perlu Restock (Kritis)":
                self.lbl_kritis = lbl_nilai
            if judul == "Estimasi Nilai Modal":
                self.lbl_modal = lbl_nilai
            self.wadah_kartu.grid_columnconfigure(idx, weight=1)

    # [UI] Siapkan 3 halaman (stok, riwayat, laporan); yang tampil hanya satu
    def _bangun_halaman(self) -> None:
        self.wadah_halaman = tk.Frame(self.konten, padx=24, pady=12)
        self.wadah_halaman.pack(fill="both", expand=True)

        self.halaman_stok = tk.Frame(self.wadah_halaman, highlightthickness=1, padx=14, pady=12)
        self.halaman_riwayat = tk.Frame(self.wadah_halaman, highlightthickness=1, padx=14, pady=12)
        self.halaman_laporan = tk.Frame(self.wadah_halaman, highlightthickness=1, padx=14, pady=12)

        self._frame_halaman = {
            "stok": self.halaman_stok,
            "riwayat": self.halaman_riwayat,
            "laporan": self.halaman_laporan,
        }

        self._bangun_halaman_stok()
        self._bangun_halaman_riwayat()
        self._bangun_halaman_laporan()
        self.pilih_halaman("stok")

    # [UI][BARANG] Bangun HALAMAN STOK:
    # baris 1: kolom cari + filter 'Semua' / 'Stok Kritis Saja'
    # baris 2: tombol Barang Masuk, Barang Keluar, Mutasi Sekaligus
    #          + (khusus Owner, di kanan) Impor CSV, Tambah Produk, Ubah, Hapus
    # lalu tabel stok + baris status di bawahnya
    def _bangun_halaman_stok(self) -> None:
        baris_atas = tk.Frame(self.halaman_stok)
        baris_atas.pack(fill="x", pady=(0, 8))
        self.toolbar_stok_atas = baris_atas

        self.lbl_cari = tk.Label(
            baris_atas, text="Cari Kode/Nama:", font=("Noto Sans", 9, "bold")
        )
        self.lbl_cari.pack(side="left", padx=(0, 6))
        self.entry_cari = ttk.Entry(baris_atas, textvariable=self.var_cari, width=24)
        self.entry_cari.pack(side="left", padx=(0, 10))

        self.btn_filter_semua = ttk.Button(
            baris_atas,
            text="Semua",
            command=lambda: self._set_filter_kritis(False),
        )
        self.btn_filter_semua.pack(side="left", padx=(0, 4))

        self.btn_filter_kritis = ttk.Button(
            baris_atas,
            text="Stok Kritis Saja",
            command=lambda: self._set_filter_kritis(True),
        )
        self.btn_filter_kritis.pack(side="left")

        baris_aksi = tk.Frame(self.halaman_stok)
        baris_aksi.pack(fill="x", pady=(0, 8))
        self.toolbar_stok_aksi = baris_aksi

        ttk.Button(
            baris_aksi,
            text="+ Barang Masuk",
            style="Primary.TButton",
            command=lambda: self._buka_mutasi("MASUK"),
        ).pack(side="left", padx=(0, 8))
        ttk.Button(
            baris_aksi,
            text="- Barang Keluar",
            style="Accent.TButton",
            command=lambda: self._buka_mutasi("KELUAR"),
        ).pack(side="left", padx=(0, 8))
        ttk.Button(
            baris_aksi,
            text="Mutasi Sekaligus",
            command=self._buka_mutasi_massal,
        ).pack(side="left")

        # Tombol khusus Owner dikumpulkan dalam satu frame supaya mudah disembunyikan untuk Karyawan
        self.frame_aksi_owner = tk.Frame(baris_aksi)
        self.frame_aksi_owner.pack(side="right")
        ttk.Button(
            self.frame_aksi_owner, text="Impor CSV", command=self._impor_csv_barang
        ).pack(side="left", padx=(0, 6))
        ttk.Button(
            self.frame_aksi_owner, text="Tambah Produk", command=self._buka_tambah
        ).pack(side="left", padx=(0, 6))
        ttk.Button(
            self.frame_aksi_owner, text="Ubah", command=self._buka_ubah
        ).pack(side="left", padx=(0, 6))
        ttk.Button(
            self.frame_aksi_owner, text="Hapus", command=self._hapus_terpilih
        ).pack(side="left")

        self.tabel_stok = StokTableView(self.halaman_stok)
        self.tabel_stok.pack(fill="both", expand=True)

        self.lbl_status_stok = tk.Label(
            self.halaman_stok, textvariable=self.var_status_stok, font=("Noto Sans", 9)
        )
        self.lbl_status_stok.pack(anchor="w", pady=(8, 0))

    # [UI][MUTASI] Bangun HALAMAN RIWAYAT: tombol filter Semua/Masuk/Keluar + tabel riwayat
    def _bangun_halaman_riwayat(self) -> None:
        bar_filter = tk.Frame(self.halaman_riwayat)
        bar_filter.pack(fill="x", pady=(0, 8))
        self.toolbar_riwayat = bar_filter

        self.lbl_filter_riwayat = tk.Label(
            bar_filter, text="Filter Jenis Transaksi:", font=("Noto Sans", 9, "bold")
        )
        self.lbl_filter_riwayat.pack(side="left", padx=(0, 8))

        for jenis in ("SEMUA", "MASUK", "KELUAR"):
            btn = ttk.Button(
                bar_filter,
                text=jenis.title() if jenis != "SEMUA" else "Semua",
                command=lambda j=jenis: self._set_filter_riwayat(j),
            )
            btn.pack(side="left", padx=(0, 6))
            self.tombol_filter_riwayat[jenis] = btn

        self.tabel_riwayat = RiwayatTableView(self.halaman_riwayat)
        self.tabel_riwayat.pack(fill="both", expand=True)

        self.lbl_status_riwayat = tk.Label(
            self.halaman_riwayat,
            textvariable=self.var_status_riwayat,
            font=("Noto Sans", 9),
        )
        self.lbl_status_riwayat.pack(anchor="w", pady=(8, 0))

    # [UI][LAPORAN] Bangun HALAMAN LAPORAN & BACKUP (khusus Owner):
    # tombol Segarkan, Ekspor Stok, Ekspor Mutasi, Template CSV, Backup DB, Restore DB,
    # panel statistik ringkas, dan tabel rekap per kategori
    def _bangun_halaman_laporan(self) -> None:
        aksi = tk.Frame(self.halaman_laporan)
        aksi.pack(fill="x", pady=(0, 10))
        self.toolbar_laporan = aksi

        ttk.Button(
            aksi,
            text="Segarkan Analisis",
            style="Primary.TButton",
            command=self.muat_laporan_pandas,
        ).pack(side="left", padx=(0, 8))
        ttk.Button(
            aksi, text="Ekspor Stok (CSV)", command=self._ekspor_csv_barang
        ).pack(side="left", padx=(0, 8))
        ttk.Button(
            aksi, text="Ekspor Mutasi (CSV)", command=self._ekspor_csv_mutasi
        ).pack(side="left", padx=(0, 8))
        ttk.Button(
            aksi, text="Template CSV", command=self._unduh_template_csv
        ).pack(side="left", padx=(0, 8))
        ttk.Button(
            aksi, text="Backup DB", command=self._backup_database
        ).pack(side="left", padx=(0, 8))
        ttk.Button(
            aksi, text="Restore DB", command=self._restore_database
        ).pack(side="left")

        self.panel_stat = tk.Frame(
            self.halaman_laporan, highlightthickness=1, padx=14, pady=10
        )
        self.panel_stat.pack(fill="x", pady=(0, 12))

        self.lbl_judul_stat = tk.Label(
            self.panel_stat,
            text="Ringkasan Statistik Deskriptif (Pandas)",
            font=("Noto Sans", 9, "bold"),
        )
        self.lbl_judul_stat.pack(anchor="w", pady=(0, 4))

        self.lbl_isi_stat = tk.Label(
            self.panel_stat,
            textvariable=self.var_stat_pandas,
            font=("Noto Sans", 9),
            justify="left",
        )
        self.lbl_isi_stat.pack(anchor="w")

        self.lbl_judul_rekap = tk.Label(
            self.halaman_laporan,
            text="Rekapitulasi Persediaan per Kategori (groupby)",
            font=("Noto Sans", 9, "bold"),
        )
        self.lbl_judul_rekap.pack(anchor="w", pady=(0, 6))

        # Kolom tabel rekap kategori (hasil groupby pandas)
        kolom_rekap = (
            ("kategori", "Kategori", 130, "w"),
            ("sku", "Jumlah SKU", 85, "center"),
            ("unit", "Total Unit", 85, "center"),
            ("modal", "Total Nilai Modal", 135, "e"),
            ("omzet", "Estimasi Omzet", 135, "e"),
            ("laba", "Potensi Laba", 135, "e"),
            ("rata", "Rata-rata Harga Beli", 140, "e"),
        )
        self.tree_rekap = ttk.Treeview(
            self.halaman_laporan,
            columns=[k[0] for k in kolom_rekap],
            show="headings",
            height=8,
        )
        for key, judul, lebar, anchor in kolom_rekap:
            self.tree_rekap.heading(key, text=judul)
            self.tree_rekap.column(key, width=lebar, anchor=anchor)
        self.tree_rekap.pack(fill="both", expand=True)

    # [UI][MENU][LOGIN/ROLE] Pindah halaman saat menu sidebar diklik
    # Karyawan yang mencoba buka Laporan otomatis diarahkan ke halaman Stok.
    def pilih_halaman(self, nama: str) -> None:
        """Menampilkan halaman yang dipilih dari sidebar."""
        if nama == "laporan" and self.role_aktif != ROLE_OWNER:
            nama = "stok"

        self.halaman_aktif = nama
        # Tampilkan halaman terpilih, sembunyikan yang lain
        for key, frame in self._frame_halaman.items():
            if key == nama:
                frame.pack(fill="both", expand=True)
            else:
                frame.pack_forget()

        # Judul & subjudul untuk setiap halaman
        info = {
            "stok": (
                "Daftar Stok Barang",
                "Pantau sisa stok fisik, status kritis, dan catat mutasi harian",
            ),
            "riwayat": (
                "Riwayat Mutasi Barang",
                "Jejak transaksi barang masuk dan keluar beserta pelaku",
            ),
            "laporan": (
                "Laporan Analisis & Backup Data",
                "Ringkasan modal, ekspor CSV Pandas, serta cadangan SQLite",
            ),
        }
        judul, subjudul = info.get(nama, info["stok"])
        self.var_judul_halaman.set(judul)
        self.var_subjudul_halaman.set(subjudul)
        self._perbarui_gaya_nav()

    # [UI][MENU] Tombol menu yang aktif diberi warna sorot & huruf tebal
    def _perbarui_gaya_nav(self) -> None:
        t = THEMES[self.tema_aktif]
        for key, btn in self.tombol_nav.items():
            if key == self.halaman_aktif:
                btn.configure(
                    bg=t["sidebar_active_bg"],
                    fg=t["sidebar_active_fg"],
                    activebackground=t["sidebar_active_bg"],
                    activeforeground=t["sidebar_active_fg"],
                    font=("Noto Sans", 10, "bold"),
                )
            else:
                btn.configure(
                    bg=t["sidebar_bg"],
                    fg=t["ink"],
                    activebackground=t["surface_alt"],
                    activeforeground=t["ink"],
                    font=("Noto Sans", 10),
                )

    # [UI][TEMA] Tombol 'Mode Gelap/Terang': tukar tema
    def toggle_tema(self) -> None:
        """Mengganti tema antara mode Terang dan mode Gelap."""
        target = "dark" if self.tema_aktif == "light" else "light"
        self.terapkan_tema(target)

    # [UI][TEMA] Terapkan warna tema ke SEMUA bagian jendela.
    # Widget tk biasa (Frame/Label) harus diwarnai satu per satu, karena tidak ikut gaya ttk.
    def terapkan_tema(self, nama_tema: str) -> None:
        """Menerapkan warna Light atau Dark ke seluruh komponen antarmuka."""
        self.tema_aktif = nama_tema if nama_tema in THEMES else "light"
        t = terapkan_ttk_style(self.root, self.tema_aktif)
        self.var_teks_tema.set(
            "Mode Terang" if self.tema_aktif == "dark" else "Mode Gelap"
        )

        self.root.configure(bg=t["canvas"])
        self.wadah_utama.configure(bg=t["canvas"])
        self.sidebar.configure(bg=t["sidebar_bg"])
        self.pemisah_sidebar.configure(bg=t["border"])
        self.konten.configure(bg=t["canvas"])

        self.brand_box.configure(bg=t["sidebar_bg"])
        self.brand_teks_box.configure(bg=t["sidebar_bg"])
        if self.lbl_logo is not None:
            self.lbl_logo.configure(bg=t["sidebar_bg"])
        self.lbl_brand_judul.configure(bg=t["sidebar_bg"], fg=t["ink"])
        self.lbl_brand_sub.configure(bg=t["sidebar_bg"], fg=t["ink_muted"])
        self.nav_box.configure(bg=t["sidebar_bg"])
        self.lbl_nav_judul.configure(bg=t["sidebar_bg"], fg=t["ink_muted"])
        self.sidebar_footer.configure(bg=t["sidebar_bg"])

        self.header_konten.configure(bg=t["canvas"])
        self.lbl_judul_halaman.configure(bg=t["canvas"], fg=t["ink"])
        self.lbl_subjudul_halaman.configure(bg=t["canvas"], fg=t["ink_muted"])
        self.wadah_kartu.configure(bg=t["canvas"])
        self.wadah_halaman.configure(bg=t["canvas"])

        for kartu, lbl_j, lbl_n in self._kartu_ringkasan:
            kartu.configure(bg=t["surface"], highlightbackground=t["border"])
            lbl_j.configure(bg=t["surface"], fg=t["ink_muted"])
            lbl_n.configure(bg=t["surface"], fg=t["ink"])

        for frame in self._frame_halaman.values():
            frame.configure(bg=t["surface"], highlightbackground=t["border"])

        for box in (
            self.toolbar_stok_atas,
            self.toolbar_stok_aksi,
            self.frame_aksi_owner,
            self.toolbar_riwayat,
            self.toolbar_laporan,
        ):
            box.configure(bg=t["surface"])

        self.lbl_cari.configure(bg=t["surface"], fg=t["ink"])
        self.lbl_status_stok.configure(bg=t["surface"], fg=t["ink_muted"])
        self.lbl_filter_riwayat.configure(bg=t["surface"], fg=t["ink"])
        self.lbl_status_riwayat.configure(bg=t["surface"], fg=t["ink_muted"])
        self.panel_stat.configure(bg=t["surface_alt"], highlightbackground=t["border"])
        self.lbl_judul_stat.configure(bg=t["surface_alt"], fg=t["ink"])
        self.lbl_isi_stat.configure(bg=t["surface_alt"], fg=t["ink"])
        self.lbl_judul_rekap.configure(bg=t["surface"], fg=t["ink"])

        self.tabel_stok.terapkan_tema(t)
        self.tabel_riwayat.terapkan_tema(t)
        self._perbarui_gaya_nav()
        self._perbarui_warna_peran()
        self.muat_ringkasan()

    # [UI][LOGIN/ROLE] Warna label peran: hijau = Owner, oranye = Karyawan
    def _perbarui_warna_peran(self) -> None:
        t = THEMES[self.tema_aktif]
        if self.role_aktif == ROLE_OWNER:
            self.lbl_badge_role.configure(bg=t["badge_owner_bg"])
        else:
            self.lbl_badge_role.configure(bg=t["badge_karyawan_bg"])

    # [UI][LOGIN/ROLE] Atur tampilan sesuai PERAN yang login:
    # OWNER    -> semua tombol tampil (Profil, Ubah PIN, Tambah/Ubah/Hapus, menu Laporan)
    # KARYAWAN -> tombol-tombol khusus Owner disembunyikan (pack_forget)
    # Lalu semua data dimuat ulang.
    def terapkan_peran(self, role: str) -> None:
        """Menyesuaikan hak akses antarmuka dan memuat ulang seluruh data."""
        self.role_aktif = role
        is_owner = role == ROLE_OWNER

        if is_owner:
            self.var_badge_role.set("PERAN: OWNER (PENUH)")
            # winfo_manager() kosong artinya tombol sedang tersembunyi, maka ditampilkan lagi
            if not self.btn_profil_gudang.winfo_manager():
                self.btn_profil_gudang.pack(
                    fill="x", pady=(0, 6), before=self.btn_ganti_akun
                )
            if not self.btn_ubah_pin.winfo_manager():
                self.btn_ubah_pin.pack(
                    fill="x", pady=(0, 6), before=self.btn_ganti_akun
                )
            self.frame_aksi_owner.pack(side="right")
            if not self.tombol_nav["laporan"].winfo_manager():
                self.tombol_nav["laporan"].pack(fill="x", pady=2)
        else:
            self.var_badge_role.set("PERAN: KARYAWAN (GUDANG)")
            self.btn_profil_gudang.pack_forget()
            self.btn_ubah_pin.pack_forget()
            self.frame_aksi_owner.pack_forget()
            self.tombol_nav["laporan"].pack_forget()
            if self.halaman_aktif == "laporan":
                self.pilih_halaman("stok")

        self._perbarui_warna_peran()
        self.segarkan_semua()

    # [UI][PROFIL] Tampilkan nama gudang di sidebar & judul jendela
    def _perbarui_identitas_gudang(self) -> None:
        profil = self.stok_service.get_profil_gudang()
        nama_gudang = profil["nama_gudang"]
        self.lbl_brand_sub.configure(text=nama_gudang)
        self.root.title(f"{nama_gudang} - Stokku Desktop")

    # [UI] Muat ulang SEMUA data di layar (dipanggil setelah transaksi/edit berhasil)
    def segarkan_semua(self) -> None:
        """Memuat ulang kartu ringkasan, tabel stok, riwayat, dan laporan Pandas."""
        self._perbarui_identitas_gudang()
        self.muat_ringkasan()
        self.muat_tabel_stok()
        self.muat_tabel_riwayat()
        if self.role_aktif == ROLE_OWNER:
            self.muat_laporan_pandas()

    # [UI][KEUANGAN] Isi 4 kartu ringkasan dari StokService.ringkasan()
    # Angka kritis berwarna merah jika ada barang kritis, hijau jika tidak ada.
    # Nilai modal: Karyawan melihat 'Terkunci (Owner)', Owner melihat nominal Rupiah.
    def muat_ringkasan(self) -> None:
        t = THEMES[self.tema_aktif]
        data = self.stok_service.ringkasan(role=self.role_aktif)
        self.var_total_sku.set(str(data["total_sku"]))
        self.var_total_unit.set(str(data["total_unit"]))
        self.var_total_kritis.set(str(data["total_kritis"]))
        self.lbl_kritis.configure(
            fg=t["kritis_fg"] if data["total_kritis"] > 0 else t["aman_fg"]
        )
        if data["total_aset"] is None:
            self.var_total_modal.set("Terkunci (Owner)")
            self.lbl_modal.configure(
                fg=t["ink_muted"], font=("Noto Sans", 11, "bold")
            )
        else:
            self.var_total_modal.set(format_rupiah(data["total_aset"]))
            self.lbl_modal.configure(
                fg=t["aman_fg"], font=("DejaVu Sans Mono", 14, "bold")
            )

    # [UI][BARANG] Isi tabel stok sesuai kata kunci pencarian & filter kritis,
    # lalu tampilkan pesan status (jumlah produk / pesan kalau kosong + daftar pintasan).
    def muat_tabel_stok(self) -> None:
        # Tombol filter yang sedang aktif dibuat tidak bisa diklik (disabled)
        self.btn_filter_semua.state(
            ["!disabled"] if self.hanya_kritis_aktif else ["disabled"]
        )
        self.btn_filter_kritis.state(
            ["disabled"] if self.hanya_kritis_aktif else ["!disabled"]
        )

        kata_kunci = self.var_cari.get().strip()
        daftar = self.stok_service.daftar_barang(
            role=self.role_aktif,
            kata_kunci=kata_kunci,
            hanya_kritis=self.hanya_kritis_aktif,
        )
        self.tabel_stok.muat_data(daftar, role=self.role_aktif)
        hint_pintasan = (
            "Pintasan: Ctrl+N Tambah, Ctrl+I Masuk, Ctrl+O Keluar, Ctrl+M Sekaligus, Ctrl+F Cari"
            if self.role_aktif == ROLE_OWNER
            else "Pintasan: Ctrl+I Masuk, Ctrl+O Keluar, Ctrl+M Sekaligus, Ctrl+F Cari"
        )
        # [P04-Percabangan] Pesan berbeda untuk: filter kritis kosong, pencarian tidak ketemu, gudang kosong
        if not daftar:
            if self.hanya_kritis_aktif:
                self.var_status_stok.set(
                    "Tidak ada barang berstatus kritis saat ini. Klik 'Semua' untuk melihat seluruh stok."
                )
            elif kata_kunci:
                self.var_status_stok.set(
                    f"Tidak ada barang yang cocok dengan '{kata_kunci}'. Kosongkan kolom cari untuk menampilkan semua."
                )
            else:
                self.var_status_stok.set(
                    f"Belum ada data barang tersimpan di gudang.  |  {hint_pintasan}"
                )
        else:
            mode_teks = "kritis" if self.hanya_kritis_aktif else "aktif"
            self.var_status_stok.set(
                f"Menampilkan {len(daftar)} produk ({mode_teks}).  |  {hint_pintasan}"
            )

    # [UI][MUTASI] Isi tabel riwayat sesuai filter (Semua/Masuk/Keluar)
    def muat_tabel_riwayat(self) -> None:
        for jenis, btn in self.tombol_filter_riwayat.items():
            btn.state(["disabled"] if jenis == self.filter_riwayat_aktif else ["!disabled"])

        riwayat = self.stok_service.riwayat_mutasi(
            role=self.role_aktif, filter_jenis=self.filter_riwayat_aktif
        )
        self.tabel_riwayat.muat_data(riwayat)
        if not riwayat:
            self.var_status_riwayat.set(
                f"Belum ada riwayat transaksi untuk filter '{self.filter_riwayat_aktif}'."
            )
        else:
            self.var_status_riwayat.set(
                f"Filter aktif: {self.filter_riwayat_aktif} ({len(riwayat)} transaksi)."
            )

    # [UI][LAPORAN][KEUANGAN] Isi halaman laporan (khusus Owner):
    # Panel statistik: Modal, Proyeksi Omzet, Proyeksi Laba sisa stok;
    #   HPP Keluar, Nilai Jual Keluar, Margin Keluar (dari barang yang sudah keluar);
    #   barang dengan stok terbanyak & tersedikit.
    # Tabel rekap: hasil groupby per kategori dari PandasReporter.
    def muat_laporan_pandas(self) -> None:
        if self.role_aktif != ROLE_OWNER:
            return
        if not cek_ketersediaan_pandas():
            self.var_stat_pandas.set(
                "Pustaka 'pandas' belum terpasang. Jalankan: pip install pandas"
            )
            return

        profil = self.stok_service.get_profil_gudang()
        stat = self.reporter.statistik_deskriptif(self.role_aktif)
        self.var_stat_pandas.set(
            f"Gudang: {profil['nama_gudang']}   |   Pemilik: {profil['nama_owner']}\n"
            f"Aset Sisa Stok: Modal {format_rupiah(stat['total_modal'])}   |   "
            f"Proyeksi Omzet {format_rupiah(stat['total_omzet'])}   |   "
            f"Proyeksi Laba {format_rupiah(stat['potensi_laba'])}\n"
            f"Mutasi Keluar Tercatat: {stat['unit_keluar']} unit   |   "
            f"HPP Keluar {format_rupiah(stat['nilai_keluar_modal'])}   |   "
            f"Nilai Jual Keluar {format_rupiah(stat['nilai_keluar_jual'])}   |   "
            f"Margin Keluar {format_rupiah(stat['laba_keluar_tercatat'])}\n"
            f"Stok Terbanyak: {stat['produk_stok_terbanyak']}   |   "
            f"Stok Tersedikit: {stat['produk_stok_tersedikit']}"
        )

        self.tree_rekap.delete(*self.tree_rekap.get_children())
        rekap = self.reporter.rekapitulasi_kategori(self.role_aktif)
        # [P05-Perulangan] iterrows = ulangi setiap baris tabel rekap pandas
        for _, row in rekap.iterrows():
            self.tree_rekap.insert(
                "",
                "end",
                values=(
                    row["Kategori"],
                    int(row["Jumlah SKU"]),
                    int(row["Total Unit"]),
                    format_rupiah(row["Total Nilai Modal"]),
                    format_rupiah(row["Estimasi Omzet"]),
                    format_rupiah(row["Potensi Laba"]),
                    format_rupiah(row["Rata-rata Harga Beli"]),
                ),
            )

    # [UI] Klik 'Semua' / 'Stok Kritis Saja'
    def _set_filter_kritis(self, hanya_kritis: bool) -> None:
        self.hanya_kritis_aktif = hanya_kritis
        self.muat_tabel_stok()

    # [UI] Klik filter riwayat Semua / Masuk / Keluar
    def _set_filter_riwayat(self, jenis: str) -> None:
        self.filter_riwayat_aktif = jenis
        self.muat_tabel_riwayat()

    # [UI][BARANG] Buka form TAMBAH barang
    def _buka_tambah(self) -> None:
        BarangFormDialog(
            self.root,
            self.stok_service,
            self.role_aktif,
            mode="tambah",
            on_sukses=self.segarkan_semua,
            tema=self.tema_aktif,
        )

    # [UI][BARANG] Buka form UBAH barang (harus pilih baris di tabel dulu)
    def _buka_ubah(self) -> None:
        item = self.tabel_stok.get_selected_item()
        if item is None:
            messagebox.showinfo(
                "Pilih Barang",
                "Pilih satu baris barang terlebih dahulu untuk diubah.",
                parent=self.root,
            )
            return
        BarangFormDialog(
            self.root,
            self.stok_service,
            self.role_aktif,
            mode="ubah",
            barang=item,
            on_sukses=self.segarkan_semua,
            tema=self.tema_aktif,
        )

    # [UI][BARANG][KEUANGAN] HAPUS barang terpilih (khusus Owner)
    # Kalau barang masih punya stok, konfirmasi menyebut nilai modal yang ikut hilang
    # (nilai modal = sisa stok x harga beli). Riwayat mutasi tetap disimpan.
    def _hapus_terpilih(self) -> None:
        item = self.tabel_stok.get_selected_item()
        if item is None:
            messagebox.showinfo(
                "Pilih Barang",
                "Pilih satu baris barang terlebih dahulu untuk dihapus.",
                parent=self.root,
            )
            return

        sisa_stok = int(item.get("stok", 0))
        if sisa_stok > 0:
            # RUMUS: nilai modal barang ini = sisa stok x harga beli
            nilai_modal = sisa_stok * int(item.get("harga_beli") or 0)
            teks_konfirmasi = (
                f"Produk '{item['nama_barang']}' ({item['kode_barang']}) masih memiliki "
                f"{sisa_stok} {item['satuan']} stok fisik (nilai modal {format_rupiah(nilai_modal)}).\n\n"
                "Yakin hapus dari daftar produk? Jejak riwayat mutasi sebelumnya tetap dipertahankan untuk audit."
            )
        else:
            teks_konfirmasi = (
                f"Hapus '{item['nama_barang']}' ({item['kode_barang']}) dari daftar produk?\n"
                "Jejak riwayat mutasi sebelumnya tetap dipertahankan untuk audit."
            )

        konfirmasi = messagebox.askyesno(
            "Konfirmasi Hapus",
            teks_konfirmasi,
            parent=self.root,
        )
        if not konfirmasi:
            return

        sukses, pesan = self.stok_service.hapus_barang(
            self.role_aktif, int(item["id"])
        )
        if not sukses:
            messagebox.showerror("Gagal Menghapus", pesan, parent=self.root)
            return
        messagebox.showinfo("Berhasil", pesan, parent=self.root)
        self.segarkan_semua()

    # [UI][MUTASI] Buka form Barang Masuk / Keluar untuk barang yang dipilih di tabel
    def _buka_mutasi(self, jenis: str) -> None:
        item = self.tabel_stok.get_selected_item()
        if item is None:
            messagebox.showinfo(
                "Pilih Barang",
                "Pilih satu baris barang terlebih dahulu sebelum melakukan mutasi.",
                parent=self.root,
            )
            return
        MutasiDialog(
            self.root,
            self.stok_service,
            self.role_aktif,
            barang=item,
            jenis=jenis,
            on_sukses=self.segarkan_semua,
            tema=self.tema_aktif,
        )

    # [UI][MUTASI] Buka form Mutasi Sekaligus (ditolak jika belum ada barang)
    def _buka_mutasi_massal(self) -> None:
        if not self.stok_service.daftar_barang(role=self.role_aktif):
            messagebox.showinfo(
                "Stok Kosong",
                "Tambahkan produk terlebih dahulu sebelum melakukan mutasi massal.",
                parent=self.root,
            )
            return
        MutasiMassalDialog(
            self.root,
            self.stok_service,
            self.role_aktif,
            on_sukses=self.segarkan_semua,
            tema=self.tema_aktif,
        )

    # [UI][LAPORAN][CSV] Tombol 'Ekspor Stok (CSV)': pilih lokasi simpan, lalu ekspor
    def _ekspor_csv_barang(self) -> None:
        path = filedialog.asksaveasfilename(
            parent=self.root,
            title="Simpan Laporan Stok Barang",
            defaultextension=".csv",
            initialfile="laporan_stok_gudang.csv",
            filetypes=[("Berkas CSV", "*.csv")],
        )
        if not path:
            return
        sukses, pesan = self.reporter.ekspor_csv_barang(self.role_aktif, path)
        if sukses:
            messagebox.showinfo("Ekspor Berhasil", pesan, parent=self.root)
        else:
            messagebox.showerror("Ekspor Gagal", pesan, parent=self.root)

    # [UI][CSV] Tombol 'Impor CSV'
    # CATATAN: method ini dan _unduh_template_csv DITULIS DUA KALI di file ini
    # (lihat di bawah). Python memakai versi kedua; isinya identik.
    def _impor_csv_barang(self) -> None:
        path = filedialog.askopenfilename(
            parent=self.root,
            title="Pilih Berkas CSV Produk untuk Diimpor",
            filetypes=[("Berkas CSV", "*.csv")],
        )
        if not path:
            return
        sukses, pesan = self.stok_service.impor_csv_barang(self.role_aktif, path)
        self.segarkan_semua()
        if sukses:
            messagebox.showinfo("Impor CSV", pesan, parent=self.root)
        else:
            messagebox.showerror("Impor CSV Gagal", pesan, parent=self.root)

    # [UI][CSV] Tombol 'Template CSV' (versi pertama, tertimpa versi di bawah)
    def _unduh_template_csv(self) -> None:
        path = filedialog.asksaveasfilename(
            parent=self.root,
            title="Simpan Template CSV Impor Produk",
            defaultextension=".csv",
            initialfile="template_impor_stokku.csv",
            filetypes=[("Berkas CSV", "*.csv")],
        )
        if not path:
            return
        sukses, pesan = self.stok_service.buat_template_csv(self.role_aktif, path)
        if sukses:
            messagebox.showinfo("Template CSV", pesan, parent=self.root)
        else:
            messagebox.showerror("Gagal Menyimpan Template", pesan, parent=self.root)

    # [UI][LAPORAN][CSV] Tombol 'Ekspor Mutasi (CSV)', mengikuti filter riwayat yang aktif
    def _ekspor_csv_mutasi(self) -> None:
        path = filedialog.asksaveasfilename(
            parent=self.root,
            title="Simpan Laporan Riwayat Mutasi",
            defaultextension=".csv",
            initialfile="laporan_mutasi_gudang.csv",
            filetypes=[("Berkas CSV", "*.csv")],
        )
        if not path:
            return
        sukses, pesan = self.reporter.ekspor_csv_mutasi(
            self.role_aktif, path, filter_jenis=self.filter_riwayat_aktif
        )
        if sukses:
            messagebox.showinfo("Ekspor Berhasil", pesan, parent=self.root)
        else:
            messagebox.showerror("Ekspor Gagal", pesan, parent=self.root)

    # [UI][CSV] Tombol 'Impor CSV' (versi AKTIF): pilih file, impor, lalu refresh layar
    def _impor_csv_barang(self) -> None:
        path = filedialog.askopenfilename(
            parent=self.root,
            title="Pilih Berkas CSV Produk untuk Diimpor",
            filetypes=[("Berkas CSV", "*.csv")],
        )
        if not path:
            return
        sukses, pesan = self.stok_service.impor_csv_barang(self.role_aktif, path)
        self.segarkan_semua()
        if sukses:
            messagebox.showinfo("Impor CSV", pesan, parent=self.root)
        else:
            messagebox.showerror("Impor CSV Gagal", pesan, parent=self.root)

    # [UI][CSV] Tombol 'Template CSV' (versi AKTIF): simpan file contoh CSV
    def _unduh_template_csv(self) -> None:
        path = filedialog.asksaveasfilename(
            parent=self.root,
            title="Simpan Template CSV Impor Produk",
            defaultextension=".csv",
            initialfile="template_impor_stokku.csv",
            filetypes=[("Berkas CSV", "*.csv")],
        )
        if not path:
            return
        sukses, pesan = self.stok_service.buat_template_csv(self.role_aktif, path)
        if sukses:
            messagebox.showinfo("Template CSV", pesan, parent=self.root)
        else:
            messagebox.showerror("Gagal Menyimpan Template", pesan, parent=self.root)

    # [UI][BACKUP] Tombol 'Backup DB': pilih lokasi simpan file cadangan .db
    def _backup_database(self) -> None:
        path = filedialog.asksaveasfilename(
            parent=self.root,
            title="Simpan Cadangan Basis Data SQLite",
            defaultextension=".db",
            initialfile="backup_stok_gudang.db",
            filetypes=[("Basis Data SQLite", "*.db")],
        )
        if not path:
            return
        sukses, pesan = self.stok_service.backup_database(self.role_aktif, path)
        if sukses:
            self.logger.info("Backup database berhasil: %s", path)
            messagebox.showinfo("Backup Berhasil", pesan, parent=self.root)
        else:
            messagebox.showerror("Backup Gagal", pesan, parent=self.root)

    # [UI][BACKUP] Tombol 'Restore DB': pilih file cadangan, konfirmasi
    # (data sekarang akan DITIMPA), lalu pulihkan & refresh layar.
    def _restore_database(self) -> None:
        path = filedialog.askopenfilename(
            parent=self.root,
            title="Pilih Berkas Cadangan Basis Data SQLite",
            filetypes=[("Basis Data SQLite", "*.db"), ("Semua Berkas", "*.*")],
        )
        if not path:
            return
        konfirmasi = messagebox.askyesno(
            "Konfirmasi Restore",
            "Memulihkan cadangan akan menimpa seluruh data stok dan riwayat saat ini. Lanjutkan?",
            parent=self.root,
        )
        if not konfirmasi:
            return

        sukses, pesan = self.stok_service.restore_database(self.role_aktif, path)
        if sukses:
            self.logger.info("Restore database berhasil dari: %s", path)
            self.segarkan_semua()
            messagebox.showinfo("Restore Berhasil", pesan, parent=self.root)
        else:
            messagebox.showerror("Restore Gagal", pesan, parent=self.root)

    # [LOG][P10-Eksepsi] Penangkap error di tampilan: catat ke file log
    # dan tampilkan pop-up supaya aplikasi tidak tertutup tiba-tiba.
    def _tangani_error_tk(self, exc_type, exc_value, exc_tb) -> None:
        self.logger.error(
            "Kesalahan antarmuka Tkinter", exc_info=(exc_type, exc_value, exc_tb)
        )
        messagebox.showerror(
            "Terjadi Kesalahan",
            f"Terjadi galat tak terduga:\n{exc_value}\n\nRincian tercatat di berkas log.",
            parent=self.root,
        )

    # [UI] PINTASAN KEYBOARD:
    #   Ctrl+N = Tambah barang (Owner)     Ctrl+E = Ubah barang (Owner)
    #   Ctrl+I = Barang Masuk              Ctrl+O = Barang Keluar
    #   Ctrl+M = Mutasi Sekaligus          Ctrl+F = Fokus ke kolom cari
    #   Delete = Hapus barang terpilih (Owner, di halaman stok)
    # Huruf kecil & besar didaftarkan dua-duanya supaya tetap jalan saat CapsLock nyala.
    def _pasang_pintasan_keyboard(self) -> None:
        def _fokus_cari(_event=None) -> str:
            self.pilih_halaman("stok")
            self.entry_cari.focus_set()
            self.entry_cari.select_range(0, tk.END)
            return "break"

        # Pembungkus: aksi hanya dijalankan kalau yang login Owner
        def _hanya_owner(aksi) -> None:
            if self.role_aktif == ROLE_OWNER:
                aksi()

        # Delete diabaikan kalau user sedang mengetik di kolom isian (supaya tidak menghapus barang)
        def _hapus_dari_pintasan(_event=None) -> None:
            fokus = self.root.focus_get()
            if isinstance(fokus, (tk.Entry, ttk.Entry, ttk.Combobox)):
                return
            if self.role_aktif == ROLE_OWNER and self.halaman_aktif == "stok":
                self._hapus_terpilih()

        for seq, cb in (
            ("<Control-n>", lambda _e: _hanya_owner(self._buka_tambah)),
            ("<Control-N>", lambda _e: _hanya_owner(self._buka_tambah)),
            ("<Control-e>", lambda _e: _hanya_owner(self._buka_ubah)),
            ("<Control-E>", lambda _e: _hanya_owner(self._buka_ubah)),
            ("<Control-i>", lambda _e: self._buka_mutasi("MASUK")),
            ("<Control-I>", lambda _e: self._buka_mutasi("MASUK")),
            ("<Control-o>", lambda _e: self._buka_mutasi("KELUAR")),
            ("<Control-O>", lambda _e: self._buka_mutasi("KELUAR")),
            ("<Control-m>", lambda _e: self._buka_mutasi_massal()),
            ("<Control-M>", lambda _e: self._buka_mutasi_massal()),
            ("<Control-f>", _fokus_cari),
            ("<Control-F>", _fokus_cari),
            ("<Delete>", _hapus_dari_pintasan),
        ):
            self.root.bind(seq, cb)

    # [UI][PROFIL] Buka form Profil Gudang
    def _buka_profil_gudang(self) -> None:
        ProfilGudangDialog(
            self.root,
            self.stok_service,
            self.role_aktif,
            tema=self.tema_aktif,
            on_sukses=self.segarkan_semua,
        )

    # [UI][LOGIN/ROLE] Buka form Ubah PIN
    def _buka_ubah_pin(self) -> None:
        UbahPinDialog(self.root, self.auth, self.role_aktif, tema=self.tema_aktif)

    # [UI][LOGIN/ROLE] Tombol 'Ganti Akun': munculkan login lagi, lalu terapkan peran baru
    def _ganti_akun(self) -> None:
        dialog = LoginDialog(
            self.root, self.auth, role_awal=self.role_aktif, tema=self.tema_aktif
        )
        self.root.wait_window(dialog)
        if dialog.hasil_role:
            self.terapkan_peran(dialog.hasil_role)

    # [UI] Supaya Ctrl+C di terminal bisa menutup aplikasi dengan rapi.
    # _detak_sinyal membangunkan Python tiap 200 ms agar sinyal Ctrl+C sempat diproses.
    def _pasang_sigint_handler(self) -> None:
        def _tutup_sigint(_sig, _frame) -> None:
            try:
                self.root.destroy()
            except tk.TclError:
                pass

        def _detak_sinyal() -> None:
            try:
                if self.root.winfo_exists():
                    self.root.after(200, _detak_sinyal)
            except tk.TclError:
                pass

        signal.signal(signal.SIGINT, _tutup_sigint)
        self.root.after(200, _detak_sinyal)

    # [UI][LOGIN/ROLE] TITIK MULAI APLIKASI (dipanggil dari main.py):
    # 1) sembunyikan jendela utama  2) tampilkan dialog login
    # 3) login dibatalkan -> tutup aplikasi
    # 4) login berhasil -> terapkan peran, tampilkan jendela utama, jalankan mainloop
    def jalankan(self) -> None:
        """Meminta login peran terlebih dahulu sebelum menjalankan loop utama GUI."""
        self._pasang_sigint_handler()
        self.root.withdraw()
        dialog = LoginDialog(
            self.root, self.auth, role_awal=ROLE_OWNER, tema=self.tema_aktif
        )
        self.root.wait_window(dialog)
        if dialog.hasil_role is None:
            try:
                self.root.destroy()
            except tk.TclError:
                pass
            return

        self.terapkan_peran(dialog.hasil_role)
        self.root.deiconify()
        self.root.lift()
        self.root.focus_force()
        # mainloop = aplikasi terus berjalan menunggu klik/ketikan sampai jendela ditutup
        self.root.mainloop()
