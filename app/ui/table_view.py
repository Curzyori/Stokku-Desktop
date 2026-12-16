"""
Komponen Tabel Treeview Dual-Theme untuk Daftar Stok dan Riwayat Mutasi (Sesuai DESIGN.md)
PIC: MAHARDIKA ATHAILLAH (15260673) - Kelompok 4 Dasar Pemrograman 15.1C.30
"""

import tkinter as tk
from tkinter import ttk

from app.services.auth_service import ROLE_OWNER
from app.ui.theme import THEMES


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


class StokTableView(ttk.Frame):
    """Tabel ttk.Treeview daftar produk dengan kolom adaptif peran dan sorotan kritis."""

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

    KOLOM_KARYAWAN = (
        ("kode_barang", "Kode", 85, "center"),
        ("nama_barang", "Nama Barang", 260, "w"),
        ("kategori", "Kategori", 110, "w"),
        ("satuan", "Satuan", 80, "center"),
        ("harga_jual", "Harga Jual", 120, "e"),
        ("stok", "Stok", 75, "center"),
        ("min_stok", "Min", 65, "center"),
        ("status", "Status", 95, "center"),
    )

    def __init__(self, parent: tk.Misc) -> None:
        super().__init__(parent)
        self._kolom_aktif = self.KOLOM_OWNER
        self._data_by_iid: dict[str, dict] = {}

        self.tree = ttk.Treeview(self, show="headings", selectmode="browse")
        self.scroll_y = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        self.scroll_x = ttk.Scrollbar(
            self, orient="horizontal", command=self.tree.xview
        )
        self.tree.configure(
            yscrollcommand=self.scroll_y.set, xscrollcommand=self.scroll_x.set
        )

        self.tree.grid(row=0, column=0, sticky="nsew")
        self.scroll_y.grid(row=0, column=1, sticky="ns")
        self.scroll_x.grid(row=1, column=0, sticky="ew")
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.terapkan_tema(THEMES["light"])
        self._konfigurasi_kolom(self.KOLOM_OWNER)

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

    def _konfigurasi_kolom(self, definisi: tuple) -> None:
        self._kolom_aktif = definisi
        nama_kolom = [k[0] for k in definisi]
        self.tree.configure(columns=nama_kolom)
        for key, judul, lebar, anchor in definisi:
            self.tree.heading(key, text=judul)
            self.tree.column(key, width=lebar, minwidth=50, anchor=anchor)

    def get_kolom_aktif(self) -> list[str]:
        """Mengembalikan daftar kunci kolom yang sedang ditampilkan."""
        return [k[0] for k in self._kolom_aktif]

    def muat_data(self, daftar_barang: list[dict], role: str) -> None:
        """Memperbarui isi tabel sesuai peran pengguna dan status kritis."""
        definisi_target = (
            self.KOLOM_OWNER if role == ROLE_OWNER else self.KOLOM_KARYAWAN
        )
        if definisi_target != self._kolom_aktif:
            self._konfigurasi_kolom(definisi_target)

        self.tree.delete(*self.tree.get_children())
        self._data_by_iid.clear()

        for indeks, item in enumerate(daftar_barang):
            iid = str(item["id"])
            self._data_by_iid[iid] = item

            status = item.get("status", "AMAN")
            if status == "KRITIS":
                tag = "kritis"
            elif indeks % 2 == 0:
                tag = "aman_genap"
            else:
                tag = "aman_ganjil"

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

            self.tree.insert("", "end", iid=iid, values=nilai, tags=(tag,))

    def get_selected_id(self) -> int | None:
        """Mengembalikan ID barang yang sedang dipilih, atau None bila belum memilih."""
        pilihan = self.tree.selection()
        if not pilihan:
            return None
        return int(pilihan[0])

    def get_selected_item(self) -> dict | None:
        """Mengembalikan dictionary barang yang sedang dipilih."""
        pilihan = self.tree.selection()
        if not pilihan:
            return None
        return self._data_by_iid.get(pilihan[0])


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

    def terapkan_tema(self, tema: dict) -> None:
        """Memperbarui warna baris masuk/keluar sesuai tema aktif."""
        self.tree.tag_configure(
            "masuk", background=tema["aman_bg"], foreground=tema["aman_fg"]
        )
        self.tree.tag_configure(
            "keluar", background=tema["keluar_bg"], foreground=tema["keluar_fg"]
        )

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
