"""
Jendela Utama Aplikasi Desktop Tkinter Stokku Desktop (Pertemuan 11 & 12)
PIC: MAHARDIKA ATHAILLAH (15260673) - Kelompok 4 Dasar Pemrograman 15.1C.30
"""

from pathlib import Path
import signal
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from app.database.db_manager import DEFAULT_DB_PATH, DatabaseManager
from app.reports.pandas_reporter import PandasReporter, cek_ketersediaan_pandas
from app.services.auth_service import ROLE_OWNER, AuthService
from app.services.stok_service import StokService
from app.ui.dialogs import BarangFormDialog, MutasiDialog
from app.ui.login_dialog import LoginDialog, UbahPinDialog, pusatkan_jendela
from app.ui.table_view import RiwayatTableView, StokTableView, format_rupiah
from app.utils.logger import DEFAULT_LOG_PATH, get_logger


class StokkuApp:
    """Aplikasi utama GUI Tkinter untuk manajemen stok gudang UMKM."""

    def __init__(
        self,
        db_path: str | Path = DEFAULT_DB_PATH,
        role_awal: str | None = None,
        log_path: str | Path = DEFAULT_LOG_PATH,
    ) -> None:
        self.logger = get_logger(log_path=log_path)
        self.db = DatabaseManager(db_path)
        self.db.init_db(seed_awal=True)
        self.auth = AuthService(self.db)
        self.stok_service = StokService(self.db, self.auth)
        self.reporter = PandasReporter(self.stok_service)

        self.role_aktif: str = role_awal or ROLE_OWNER
        self.filter_riwayat_aktif: str = "SEMUA"

        self.root = tk.Tk()
        self.root.report_callback_exception = self._tangani_error_tk
        self.root.title("Stokku Desktop - Sistem Manajemen Stok Gudang UMKM")
        self.root.configure(bg="#F1F5F9")
        self.root.minsize(980, 620)
        pusatkan_jendela(self.root, 1120, 700)

        style = ttk.Style(self.root)
        if "clam" in style.theme_names():
            style.theme_use("clam")
        style.configure("Treeview", rowheight=26, font=("Segoe UI", 9))
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"))

        self.var_cari = tk.StringVar()
        self.var_cari.trace_add("write", lambda *_args: self.muat_tabel_stok())

        self.var_badge_role = tk.StringVar()
        self.var_total_sku = tk.StringVar(value="0")
        self.var_total_unit = tk.StringVar(value="0")
        self.var_total_kritis = tk.StringVar(value="0")
        self.var_total_modal = tk.StringVar(value="Rp 0")
        self.var_stat_pandas = tk.StringVar(value="")
        self.var_status_stok = tk.StringVar(value="")
        self.var_status_riwayat = tk.StringVar(value="")
        self.tombol_filter_riwayat: dict[str, ttk.Button] = {}

        self._bangun_header()
        self._bangun_kartu_ringkasan()
        self._bangun_notebook()

        if role_awal is not None:
            self.terapkan_peran(role_awal)

    def _bangun_header(self) -> None:
        header = tk.Frame(self.root, bg="#1E3A5F", padx=20, pady=12)
        header.pack(fill="x")

        kiri = tk.Frame(header, bg="#1E3A5F")
        kiri.pack(side="left")
        tk.Label(
            kiri,
            text="STOKKU DESKTOP",
            font=("Segoe UI", 15, "bold"),
            fg="#FFFFFF",
            bg="#1E3A5F",
        ).pack(anchor="w")
        tk.Label(
            kiri,
            text="Manajemen Persediaan & Mutasi Gudang UMKM (Offline-First)",
            font=("Segoe UI", 9),
            fg="#CBD5E1",
            bg="#1E3A5F",
        ).pack(anchor="w")

        kanan = tk.Frame(header, bg="#1E3A5F")
        kanan.pack(side="right")

        self.lbl_badge_role = tk.Label(
            kanan,
            textvariable=self.var_badge_role,
            font=("Segoe UI", 9, "bold"),
            fg="#FFFFFF",
            bg="#0F766E",
            padx=10,
            pady=4,
        )
        self.lbl_badge_role.pack(side="left", padx=(0, 10))

        self.btn_ubah_pin = ttk.Button(
            kanan, text="Ubah PIN", command=self._buka_ubah_pin
        )
        self.btn_ubah_pin.pack(side="left", padx=(0, 8))

        self.btn_ganti_akun = ttk.Button(
            kanan, text="Ganti Akun", command=self._ganti_akun
        )
        self.btn_ganti_akun.pack(side="left")

    def _bangun_kartu_ringkasan(self) -> None:
        wadah = tk.Frame(self.root, bg="#F1F5F9", padx=20, pady=12)
        wadah.pack(fill="x")

        spesifikasi = [
            ("Total Jenis Barang (SKU)", self.var_total_sku, "#0F172A"),
            ("Total Unit Fisik", self.var_total_unit, "#1E3A5F"),
            ("Barang Status Kritis", self.var_total_kritis, "#B91C1C"),
            ("Estimasi Nilai Modal", self.var_total_modal, "#047857"),
        ]

        for idx, (judul, var, warna) in enumerate(spesifikasi):
            kartu = tk.Frame(
                wadah,
                bg="#FFFFFF",
                highlightbackground="#CBD5E1",
                highlightthickness=1,
                padx=14,
                pady=10,
            )
            kartu.grid(row=0, column=idx, sticky="nsew", padx=(0 if idx == 0 else 8, 0))
            tk.Label(
                kartu,
                text=judul,
                font=("Segoe UI", 9),
                fg="#475569",
                bg="#FFFFFF",
            ).pack(anchor="w")
            lbl_nilai = tk.Label(
                kartu,
                textvariable=var,
                font=("Segoe UI", 14, "bold"),
                fg=warna,
                bg="#FFFFFF",
            )
            lbl_nilai.pack(anchor="w", pady=(4, 0))
            if judul == "Barang Status Kritis":
                self.lbl_kritis = lbl_nilai
            if judul == "Estimasi Nilai Modal":
                self.lbl_modal = lbl_nilai
            wadah.grid_columnconfigure(idx, weight=1)

    def _bangun_notebook(self) -> None:
        wadah = tk.Frame(self.root, bg="#F1F5F9", padx=20, pady=4)
        wadah.pack(fill="both", expand=True)

        self.notebook = ttk.Notebook(wadah)
        self.notebook.pack(fill="both", expand=True, pady=(0, 14))

        self.tab_stok = tk.Frame(self.notebook, bg="#FFFFFF", padx=12, pady=12)
        self.notebook.add(self.tab_stok, text="Daftar Stok Barang")
        self._bangun_tab_stok()

        self.tab_riwayat = tk.Frame(self.notebook, bg="#FFFFFF", padx=12, pady=12)
        self.notebook.add(self.tab_riwayat, text="Riwayat Mutasi")
        self._bangun_tab_riwayat()

        self.tab_laporan = tk.Frame(self.notebook, bg="#FFFFFF", padx=12, pady=12)
        self.notebook.add(self.tab_laporan, text="Laporan & Ekspor Pandas")
        self._bangun_tab_laporan()

    def _bangun_tab_stok(self) -> None:
        toolbar = tk.Frame(self.tab_stok, bg="#FFFFFF", pady=6)
        toolbar.pack(fill="x")

        tk.Label(
            toolbar, text="Cari Kode/Nama:", bg="#FFFFFF", font=("Segoe UI", 9, "bold")
        ).pack(side="left", padx=(0, 6))
        ttk.Entry(toolbar, textvariable=self.var_cari, width=26).pack(
            side="left", padx=(0, 12)
        )

        ttk.Button(
            toolbar, text="Barang Masuk (+)", command=lambda: self._buka_mutasi("MASUK")
        ).pack(side="left", padx=(0, 6))
        ttk.Button(
            toolbar,
            text="Barang Keluar (-)",
            command=lambda: self._buka_mutasi("KELUAR"),
        ).pack(side="left", padx=(0, 12))

        self.frame_aksi_owner = tk.Frame(toolbar, bg="#FFFFFF")
        self.frame_aksi_owner.pack(side="right")
        ttk.Button(
            self.frame_aksi_owner, text="+ Tambah Barang", command=self._buka_tambah
        ).pack(side="left", padx=(0, 6))
        ttk.Button(
            self.frame_aksi_owner, text="Ubah Barang", command=self._buka_ubah
        ).pack(side="left", padx=(0, 6))
        ttk.Button(
            self.frame_aksi_owner, text="Hapus Barang", command=self._hapus_terpilih
        ).pack(side="left")

        self.tabel_stok = StokTableView(self.tab_stok)
        self.tabel_stok.pack(fill="both", expand=True, pady=(8, 0))

        tk.Label(
            self.tab_stok,
            textvariable=self.var_status_stok,
            bg="#FFFFFF",
            fg="#475569",
            font=("Segoe UI", 9),
        ).pack(anchor="w", pady=(6, 0))

    def _bangun_tab_riwayat(self) -> None:
        bar_filter = tk.Frame(self.tab_riwayat, bg="#FFFFFF", pady=6)
        bar_filter.pack(fill="x")

        tk.Label(
            bar_filter,
            text="Filter Jenis Transaksi:",
            bg="#FFFFFF",
            font=("Segoe UI", 9, "bold"),
        ).pack(side="left", padx=(0, 8))

        for jenis in ("SEMUA", "MASUK", "KELUAR"):
            btn = ttk.Button(
                bar_filter,
                text=jenis,
                command=lambda j=jenis: self._set_filter_riwayat(j),
            )
            btn.pack(side="left", padx=(0, 6))
            self.tombol_filter_riwayat[jenis] = btn

        self.tabel_riwayat = RiwayatTableView(self.tab_riwayat)
        self.tabel_riwayat.pack(fill="both", expand=True, pady=(8, 0))

        tk.Label(
            self.tab_riwayat,
            textvariable=self.var_status_riwayat,
            bg="#FFFFFF",
            fg="#475569",
            font=("Segoe UI", 9),
        ).pack(anchor="w", pady=(6, 0))

    def _bangun_tab_laporan(self) -> None:
        aksi = tk.Frame(self.tab_laporan, bg="#FFFFFF", pady=6)
        aksi.pack(fill="x")

        ttk.Button(
            aksi, text="Segarkan Analisis", command=self.muat_laporan_pandas
        ).pack(side="left", padx=(0, 8))
        ttk.Button(
            aksi, text="Ekspor Stok (CSV)", command=self._ekspor_csv_barang
        ).pack(side="left", padx=(0, 8))
        ttk.Button(
            aksi, text="Ekspor Mutasi (CSV)", command=self._ekspor_csv_mutasi
        ).pack(side="left", padx=(0, 8))
        ttk.Button(
            aksi, text="Backup DB", command=self._backup_database
        ).pack(side="left", padx=(0, 8))
        ttk.Button(
            aksi, text="Restore DB", command=self._restore_database
        ).pack(side="left")

        panel_stat = tk.LabelFrame(
            self.tab_laporan,
            text="Ringkasan Statistik Deskriptif (Pandas)",
            bg="#F8FAFC",
            fg="#0F172A",
            font=("Segoe UI", 9, "bold"),
            padx=12,
            pady=8,
        )
        panel_stat.pack(fill="x", pady=(8, 10))
        tk.Label(
            panel_stat,
            textvariable=self.var_stat_pandas,
            bg="#F8FAFC",
            fg="#1E293B",
            font=("Segoe UI", 9),
            justify="left",
        ).pack(anchor="w")

        tk.Label(
            self.tab_laporan,
            text="Rekapitulasi Persediaan per Kategori (groupby):",
            bg="#FFFFFF",
            fg="#0F172A",
            font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w", pady=(2, 6))

        kolom_rekap = (
            ("kategori", "Kategori", 160, "w"),
            ("sku", "Jumlah SKU", 110, "center"),
            ("unit", "Total Unit", 110, "center"),
            ("modal", "Total Nilai Modal", 160, "e"),
            ("rata", "Rata-rata Harga Beli", 160, "e"),
        )
        self.tree_rekap = ttk.Treeview(
            self.tab_laporan,
            columns=[k[0] for k in kolom_rekap],
            show="headings",
            height=8,
        )
        for key, judul, lebar, anchor in kolom_rekap:
            self.tree_rekap.heading(key, text=judul)
            self.tree_rekap.column(key, width=lebar, anchor=anchor)
        self.tree_rekap.pack(fill="both", expand=True)

    def terapkan_peran(self, role: str) -> None:
        """Menyesuaikan hak akses antarmuka dan memuat ulang seluruh data."""
        self.role_aktif = role
        is_owner = role == ROLE_OWNER

        if is_owner:
            self.var_badge_role.set("PERAN: OWNER (AKSES PENUH)")
            self.lbl_badge_role.configure(bg="#0F766E")
            if not self.btn_ubah_pin.winfo_manager():
                self.btn_ubah_pin.pack(
                    side="left", padx=(0, 8), before=self.btn_ganti_akun
                )
            self.frame_aksi_owner.pack(side="right")
            if str(self.tab_laporan) not in self.notebook.tabs():
                self.notebook.add(self.tab_laporan, text="Laporan & Ekspor Pandas")
        else:
            self.var_badge_role.set("PERAN: KARYAWAN (GUDANG)")
            self.lbl_badge_role.configure(bg="#B45309")
            self.btn_ubah_pin.pack_forget()
            self.frame_aksi_owner.pack_forget()
            if str(self.tab_laporan) in self.notebook.tabs():
                self.notebook.forget(self.tab_laporan)

        self.segarkan_semua()

    def segarkan_semua(self) -> None:
        """Memuat ulang kartu ringkasan, tabel stok, riwayat, dan laporan Pandas."""
        self.muat_ringkasan()
        self.muat_tabel_stok()
        self.muat_tabel_riwayat()
        if self.role_aktif == ROLE_OWNER:
            self.muat_laporan_pandas()

    def muat_ringkasan(self) -> None:
        data = self.stok_service.ringkasan(role=self.role_aktif)
        self.var_total_sku.set(str(data["total_sku"]))
        self.var_total_unit.set(str(data["total_unit"]))
        self.var_total_kritis.set(str(data["total_kritis"]))
        self.lbl_kritis.configure(
            fg="#B91C1C" if data["total_kritis"] > 0 else "#047857"
        )
        if data["total_aset"] is None:
            self.var_total_modal.set("Terkunci (Owner)")
            self.lbl_modal.configure(fg="#64748B", font=("Segoe UI", 12, "bold"))
        else:
            self.var_total_modal.set(format_rupiah(data["total_aset"]))
            self.lbl_modal.configure(fg="#047857", font=("Segoe UI", 14, "bold"))

    def muat_tabel_stok(self) -> None:
        kata_kunci = self.var_cari.get().strip()
        daftar = self.stok_service.daftar_barang(
            role=self.role_aktif, kata_kunci=kata_kunci
        )
        self.tabel_stok.muat_data(daftar, role=self.role_aktif)
        if not daftar:
            if kata_kunci:
                self.var_status_stok.set(
                    f"Tidak ada barang yang cocok dengan '{kata_kunci}'. Kosongkan kolom cari untuk menampilkan semua."
                )
            else:
                self.var_status_stok.set("Belum ada data barang tersimpan di gudang.")
        else:
            self.var_status_stok.set(f"Menampilkan {len(daftar)} produk.")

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

    def muat_laporan_pandas(self) -> None:
        if self.role_aktif != ROLE_OWNER:
            return
        if not cek_ketersediaan_pandas():
            self.var_stat_pandas.set(
                "Pustaka 'pandas' belum terpasang. Jalankan: pip install pandas"
            )
            return

        stat = self.reporter.statistik_deskriptif(self.role_aktif)
        self.var_stat_pandas.set(
            f"Total Modal: {format_rupiah(stat['total_modal'])}   |   "
            f"Estimasi Omzet: {format_rupiah(stat['total_omzet'])}   |   "
            f"Potensi Laba: {format_rupiah(stat['potensi_laba'])}\n"
            f"Stok Terbanyak: {stat['produk_stok_terbanyak']}   |   "
            f"Stok Tersedikit: {stat['produk_stok_tersedikit']}"
        )

        self.tree_rekap.delete(*self.tree_rekap.get_children())
        rekap = self.reporter.rekapitulasi_kategori(self.role_aktif)
        for _, row in rekap.iterrows():
            self.tree_rekap.insert(
                "",
                "end",
                values=(
                    row["Kategori"],
                    int(row["Jumlah SKU"]),
                    int(row["Total Unit"]),
                    format_rupiah(row["Total Nilai Modal"]),
                    format_rupiah(row["Rata-rata Harga Beli"]),
                ),
            )

    def _set_filter_riwayat(self, jenis: str) -> None:
        self.filter_riwayat_aktif = jenis
        self.muat_tabel_riwayat()

    def _buka_tambah(self) -> None:
        BarangFormDialog(
            self.root,
            self.stok_service,
            self.role_aktif,
            mode="tambah",
            on_sukses=self.segarkan_semua,
        )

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
        )

    def _hapus_terpilih(self) -> None:
        item = self.tabel_stok.get_selected_item()
        if item is None:
            messagebox.showinfo(
                "Pilih Barang",
                "Pilih satu baris barang terlebih dahulu untuk dihapus.",
                parent=self.root,
            )
            return

        konfirmasi = messagebox.askyesno(
            "Konfirmasi Hapus",
            f"Hapus '{item['nama_barang']}' ({item['kode_barang']}) beserta riwayatnya?",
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
        )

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

    def _tangani_error_tk(self, exc_type, exc_value, exc_tb) -> None:
        self.logger.error(
            "Kesalahan antarmuka Tkinter", exc_info=(exc_type, exc_value, exc_tb)
        )
        messagebox.showerror(
            "Terjadi Kesalahan",
            f"Terjadi galat tak terduga:\n{exc_value}\n\nRincian tercatat di berkas log.",
            parent=self.root,
        )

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

    def _tangani_error_tk(self, exc_type, exc_value, exc_tb) -> None:
        self.logger.error(
            "Kesalahan antarmuka Tkinter", exc_info=(exc_type, exc_value, exc_tb)
        )
        messagebox.showerror(
            "Terjadi Kesalahan",
            f"Terjadi galat tak terduga:\n{exc_value}\n\nRincian tercatat di berkas log.",
            parent=self.root,
        )

    def _buka_ubah_pin(self) -> None:
        UbahPinDialog(self.root, self.auth, self.role_aktif)

    def _ganti_akun(self) -> None:
        dialog = LoginDialog(self.root, self.auth, role_awal=self.role_aktif)
        self.root.wait_window(dialog)
        if dialog.hasil_role:
            self.terapkan_peran(dialog.hasil_role)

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

    def jalankan(self) -> None:
        """Meminta login peran terlebih dahulu sebelum menjalankan loop utama GUI."""
        self._pasang_sigint_handler()
        self.root.withdraw()
        dialog = LoginDialog(self.root, self.auth, role_awal=ROLE_OWNER)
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
        self.root.mainloop()
