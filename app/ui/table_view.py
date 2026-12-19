"""
Komponen Tabel Treeview Dual-Theme untuk Daftar Stok dan Riwayat Mutasi (Sesuai DESIGN.md)
PIC: MAHARDIKA ATHAILLAH (15260673) - Kelompok 4 Dasar Pemrograman 15.1C.30
"""

# =====================================================================
# GAMBARAN BESAR FILE INI
# Komponen TABEL yang tampil di layar:
#   1) StokTableView    : tabel daftar barang (halaman Stok)
#   2) RiwayatTableView : tabel riwayat transaksi masuk/keluar
# Memakai ttk.Treeview, yaitu widget tabel bawaan Tkinter.
# =====================================================================
import tkinter as tk
from tkinter import ttk

from app.services.auth_service import ROLE_OWNER
from app.ui.theme import THEMES


# [UI][KEUANGAN][P03-Format] Format angka ke Rupiah: 25000 -> 'Rp 25.000'
# None (harga beli disembunyikan untuk Karyawan) ditampilkan sebagai '-'.
def format_rupiah(nominal) -> str:
    """Memformat bilangan bulat menjadi format mata uang Rupiah."""
    if nominal is None:
        return "-"
    try:
        angka = int(nominal)
        tanda = "-" if angka < 0 else ""
        return f"{tanda}Rp {abs(angka):,}".replace(",", ".")
    except (ValueError, TypeError):
        return "Rp 0"


# [UI][TABEL] Tabel daftar barang
# Barang KRITIS diberi warna merah, baris lainnya selang-seling (zebra) agar mudah dibaca.
class StokTableView(ttk.Frame):
    """Tabel ttk.Treeview daftar produk dengan kolom adaptif peran dan sorotan kritis."""

    # [LOGIN/ROLE] Kolom untuk OWNER (9 kolom, termasuk Harga Beli).
    # Format tiap kolom: (kunci data, judul kolom, lebar piksel, perataan)
    # perataan: 'w' = rata kiri, 'e' = rata kanan, 'center' = tengah
    KOLOM_OWNER = (
        ("kode_barang", "Kode", 72, "center"),
        ("nama_barang", "Nama Barang", 195, "w"),
        ("kategori", "Kategori", 85, "w"),
        ("satuan", "Satuan", 62, "center"),
        ("harga_beli", "Harga Beli", 96, "e"),
        ("harga_jual", "Harga Jual", 96, "e"),
        ("stok", "Stok", 58, "center"),
        ("min_stok", "Min", 52, "center"),
        ("status", "Status", 82, "center"),
    )

    # [LOGIN/ROLE] Kolom untuk KARYAWAN (8 kolom, TANPA Harga Beli)
    KOLOM_KARYAWAN = (
        ("kode_barang", "Kode", 72, "center"),
        ("nama_barang", "Nama Barang", 215, "w"),
        ("kategori", "Kategori", 95, "w"),
        ("satuan", "Satuan", 65, "center"),
        ("harga_jual", "Harga Jual", 105, "e"),
        ("stok", "Stok", 65, "center"),
        ("min_stok", "Min", 58, "center"),
        ("status", "Status", 85, "center"),
    )

    # Membuat tabel + batang gulir vertikal & horizontal
    def __init__(self, parent: tk.Misc) -> None:
        super().__init__(parent)
        self._kolom_aktif = self.KOLOM_OWNER
        # _data_by_iid: simpanan data asli tiap baris, supaya saat diklik bisa diambil lagi
        self._data_by_iid: dict[str, dict] = {}

        self.tree = ttk.Treeview(self, show="headings", selectmode="browse")
        self.scroll_y = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        self.scroll_x = ttk.Scrollbar(
            self, orient="horizontal", command=self.tree.xview
        )
        self.tree.configure(
            yscrollcommand=self.scroll_y.set, xscrollcommand=self.scroll_x.set
        )

        # Atur posisi: tabel di kiri-atas, scrollbar di kanan & bawah
        self.tree.grid(row=0, column=0, sticky="nsew")
        self.scroll_y.grid(row=0, column=1, sticky="ns")
        self.scroll_x.grid(row=1, column=0, sticky="ew")
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.terapkan_tema(THEMES["light"])
        self._konfigurasi_kolom(self.KOLOM_OWNER)

    # [UI][TEMA] Atur warna baris: 'kritis' merah, 'aman' selang-seling 2 warna
    def terapkan_tema(self, tema: dict) -> None:
        """Memperbarui warna baris kritis dan selang-seling sesuai tema aktif."""
        self.tree.tag_configure(
            "kritis", background=tema["kritis_bg"], foreground=tema["kritis_fg"]
        )
        self.tree.tag_configure(
            "aman_genap", background=tema["surface"], foreground=tema["ink"]
        )
        self.tree.tag_configure(
            "aman_ganjil", background=tema["surface_alt"], foreground=tema["ink"]
        )

    # Pasang judul & lebar setiap kolom
    def _konfigurasi_kolom(self, definisi: tuple) -> None:
        self._kolom_aktif = definisi
        nama_kolom = [k[0] for k in definisi]
        self.tree.configure(columns=nama_kolom)
        for key, judul, lebar, anchor in definisi:
            self.tree.heading(key, text=judul)
            self.tree.column(key, width=lebar, minwidth=50, anchor=anchor)

    # Daftar kolom yang sedang tampil (dipakai fitur lain, misal ekspor)
    def get_kolom_aktif(self) -> list[str]:
        """Mengembalikan daftar kunci kolom yang sedang ditampilkan."""
        return [k[0] for k in self._kolom_aktif]

    # [UI][TABEL][LOGIN/ROLE][P05-Perulangan] Isi ulang tabel dengan data barang terbaru
    # 1) Pilih set kolom sesuai peran (Owner/Karyawan)
    # 2) Kosongkan tabel lama
    # 3) Untuk setiap barang: tentukan warna baris, susun nilai kolom, lalu masukkan
    def muat_data(self, daftar_barang: list[dict], role: str) -> None:
        """Memperbarui isi tabel sesuai peran pengguna dan status kritis."""
        definisi_target = (
            self.KOLOM_OWNER if role == ROLE_OWNER else self.KOLOM_KARYAWAN
        )
        if definisi_target != self._kolom_aktif:
            self._konfigurasi_kolom(definisi_target)

        # Hapus semua baris lama sebelum diisi data baru
        self.tree.delete(*self.tree.get_children())
        self._data_by_iid.clear()

        # enumerate memberi nomor urut (indeks) untuk efek zebra genap/ganjil
        for indeks, item in enumerate(daftar_barang):
            iid = str(item["id"])
            self._data_by_iid[iid] = item

            # [P04-Percabangan] KRITIS = merah; selain itu warna selang-seling
            status = item.get("status", "AMAN")
            if status == "KRITIS":
                tag = "kritis"
            elif indeks % 2 == 0:
                tag = "aman_genap"
            else:
                tag = "aman_ganjil"

            # Owner: tampilkan harga beli. Karyawan: tanpa harga beli.
            if role == ROLE_OWNER:
                nilai = (
                    item["kode_barang"],
                    item["nama_barang"],
                    item["kategori"],
                    item["satuan"],
                    format_rupiah(item["harga_beli"]),
                    format_rupiah(item["harga_jual"]),
                    item["stok"],
                    item["min_stok"],
                    f"[{status}]",
                )
            else:
                nilai = (
                    item["kode_barang"],
                    item["nama_barang"],
                    item["kategori"],
                    item["satuan"],
                    format_rupiah(item["harga_jual"]),
                    item["stok"],
                    item["min_stok"],
                    f"[{status}]",
                )

            # iid = ID barang, supaya baris yang dipilih bisa diketahui barangnya
            self.tree.insert("", "end", iid=iid, values=nilai, tags=(tag,))

    # [UI][TABEL] ID barang yang sedang diklik/dipilih user (None kalau belum pilih)
    def get_selected_id(self) -> int | None:
        """Mengembalikan ID barang yang sedang dipilih, atau None bila belum memilih."""
        pilihan = self.tree.selection()
        if not pilihan:
            return None
        return int(pilihan[0])

    # [UI][TABEL] Data lengkap barang yang sedang dipilih
    def get_selected_item(self) -> dict | None:
        """Mengembalikan dictionary barang yang sedang dipilih."""
        pilihan = self.tree.selection()
        if not pilihan:
            return None
        return self._data_by_iid.get(pilihan[0])


# [UI][TABEL][MUTASI] Tabel riwayat transaksi
# Baris MASUK berwarna hijau, baris KELUAR berwarna kuning/oranye.
class RiwayatTableView(ttk.Frame):
    """Tabel ttk.Treeview untuk menampilkan riwayat mutasi keluar-masuk."""

    KOLOM = (
        ("tanggal", "Tanggal & Waktu", 145, "center"),
        ("kode_barang", "Kode", 75, "center"),
        ("nama_barang", "Nama Barang", 200, "w"),
        ("jenis_transaksi", "Jenis", 75, "center"),
        ("jumlah", "Jumlah", 75, "center"),
        ("stok_sebelum", "Sebelum", 70, "center"),
        ("stok_sesudah", "Sesudah", 70, "center"),
        ("pelaku", "Pelaku", 90, "center"),
        ("keterangan", "Keterangan", 180, "w"),
    )

    def __init__(self, parent: tk.Misc) -> None:
        super().__init__(parent)
        self.tree = ttk.Treeview(
            self,
            columns=[k[0] for k in self.KOLOM],
            show="headings",
            selectmode="browse",
        )
        self.scroll_y = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        self.scroll_x = ttk.Scrollbar(
            self, orient="horizontal", command=self.tree.xview
        )
        self.tree.configure(
            yscrollcommand=self.scroll_y.set, xscrollcommand=self.scroll_x.set
        )

        for key, judul, lebar, anchor in self.KOLOM:
            self.tree.heading(key, text=judul)
            self.tree.column(key, width=lebar, minwidth=50, anchor=anchor)

        self.terapkan_tema(THEMES["light"])

        self.tree.grid(row=0, column=0, sticky="nsew")
        self.scroll_y.grid(row=0, column=1, sticky="ns")
        self.scroll_x.grid(row=1, column=0, sticky="ew")
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

    # [UI][TEMA] Warna baris: hijau untuk MASUK, kuning untuk KELUAR
    def terapkan_tema(self, tema: dict) -> None:
        """Memperbarui warna baris masuk/keluar sesuai tema aktif."""
        self.tree.tag_configure(
            "masuk", background=tema["aman_bg"], foreground=tema["aman_fg"]
        )
        self.tree.tag_configure(
            "keluar", background=tema["keluar_bg"], foreground=tema["keluar_fg"]
        )

    # [UI][TABEL][MUTASI] Isi tabel riwayat. Jumlah diberi tanda + (masuk) atau - (keluar),
    # contoh: +20 atau -5.
    def muat_data(self, daftar_riwayat: list[dict]) -> None:
        """Mengisi tabel riwayat mutasi dengan tanda +/- dan warna jenis transaksi."""
        self.tree.delete(*self.tree.get_children())
        for row in daftar_riwayat:
            jenis = row["jenis_transaksi"]
            tanda = "+" if jenis == "MASUK" else "-"
            tag = "masuk" if jenis == "MASUK" else "keluar"
            self.tree.insert(
                "",
                "end",
                values=(
                    row["tanggal"],
                    row["kode_barang"],
                    row["nama_barang"],
                    jenis,
                    f"{tanda}{row['jumlah']}",
                    row["stok_sebelum"],
                    row["stok_sesudah"],
                    row["pelaku"],
                    row["keterangan"] or "-",
                ),
                tags=(tag,),
            )
