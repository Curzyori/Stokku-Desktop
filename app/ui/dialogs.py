"""
Dialog Form Tambah/Ubah Barang dan Transaksi Mutasi Stok Dual-Theme (Sesuai DESIGN.md)
PIC: MAHARDIKA ATHAILLAH (15260673) - Kelompok 4 Dasar Pemrograman 15.1C.30
"""

import tkinter as tk
from tkinter import messagebox, ttk

from app.services.stok_service import StokService
from app.services.validator import ValidationError, validasi_bilangan_bulat
from app.ui.login_dialog import pusatkan_jendela
from app.ui.theme import THEMES

KATEGORI_DEFAULT = (
    "ATK",
    "Kertas",
    "Makanan",
    "Minuman",
    "Sembako",
    "Kebersihan",
    "Elektronik",
    "Lainnya",
)

SATUAN_DEFAULT = (
    "Pcs",
    "Pack",
    "Box",
    "Dus",
    "Rim",
    "Lusin",
    "Kg",
    "Gram",
    "Liter",
    "Botol",
    "Unit",
)


def _format_ribuan(teks: str) -> str:
    """Memformat deretan digit menjadi pemisah ribuan titik (contoh: 10000 -> 10.000)."""
    digit = "".join(ch for ch in str(teks) if ch.isdigit())
    if not digit:
        return ""
    return f"{int(digit):,}".replace(",", ".")


def _hanya_digit(nilai_baru: str) -> bool:
    return nilai_baru == "" or nilai_baru.isdigit()


def _hanya_digit_atau_pemisah(nilai_baru: str) -> bool:
    return all(ch.isdigit() or ch in ".," for ch in nilai_baru)


def _hanya_kode_barang(nilai_baru: str) -> bool:
    return nilai_baru == "" or (len(nilai_baru) <= 20 and nilai_baru.isalnum())


class BarangFormDialog(tk.Toplevel):
    """Form dialog pop-up untuk menambah atau mengubah data barang (khusus Owner)."""

    def __init__(
        self,
        parent: tk.Misc,
        stok_service: StokService,
        role: str,
        mode: str = "tambah",
        barang: dict | None = None,
        on_sukses=None,
        tema: str = "light",
    ) -> None:
        super().__init__(parent)
        self.stok_service = stok_service
        self.role = role
        self.mode = mode
        self.barang = barang or {}
        self.on_sukses = on_sukses
        self.tema = THEMES.get(tema, THEMES["light"])

        judul = "Tambah Produk Baru" if mode == "tambah" else "Ubah Data Produk"
        self.title(judul)
        self.resizable(False, False)
        self.configure(bg=self.tema["canvas"])
        self.transient(parent)
        self.grab_set()

        harga_beli_awal = _format_ribuan(self.barang.get("harga_beli", ""))
        harga_jual_awal = _format_ribuan(self.barang.get("harga_jual", ""))

        self.vars = {
            "kode_barang": tk.StringVar(value=str(self.barang.get("kode_barang", ""))),
            "nama_barang": tk.StringVar(value=str(self.barang.get("nama_barang", ""))),
            "kategori": tk.StringVar(value=str(self.barang.get("kategori", ""))),
            "satuan": tk.StringVar(value=str(self.barang.get("satuan", "Pcs"))),
            "harga_beli": tk.StringVar(value=harga_beli_awal),
            "harga_jual": tk.StringVar(value=harga_jual_awal),
            "stok": tk.StringVar(
                value="" if mode == "tambah" else str(self.barang.get("stok", "0"))
            ),
            "min_stok": tk.StringVar(value=str(self.barang.get("min_stok", "5"))),
        }
        self.widgets: dict[str, tk.Widget] = {}
        self.var_error = tk.StringVar(value="")
        self.var_sukses = tk.StringVar(value="")
        for var in self.vars.values():
            var.trace_add("write", lambda *_args: self.var_error.set(""))

        self._bangun_ui()
        self.update_idletasks()
        tinggi = max(430, self.winfo_reqheight() + 16)
        pusatkan_jendela(self, 470, tinggi)
        self.bind("<Return>", lambda _e: self._simpan(lanjut=False))
        if self.mode == "tambah":
            self.bind("<Control-Return>", lambda _e: self._simpan(lanjut=True))
        self.bind("<Escape>", lambda _e: self.destroy())

    def _opsi_dropdown(self, field: str, bawaan: tuple[str, ...]) -> list[str]:
        opsi = list(bawaan)
        for item in self.stok_service.db.get_semua_barang():
            nilai = str(item.get(field, "")).strip()
            if nilai and nilai not in opsi:
                opsi.append(nilai)
        return opsi

    def _on_ketik_harga(self, key: str, widget: ttk.Entry) -> None:
        terformat = _format_ribuan(self.vars[key].get())
        if self.vars[key].get() != terformat:
            self.vars[key].set(terformat)
            widget.icursor(tk.END)

    def _bangun_ui(self) -> None:
        t = self.tema
        body = tk.Frame(self, bg=t["canvas"], padx=22, pady=16)
        body.pack(fill="both", expand=True)

        vcmd_digit = (self.register(_hanya_digit), "%P")
        vcmd_harga = (self.register(_hanya_digit_atau_pemisah), "%P")
        vcmd_kode = (self.register(_hanya_kode_barang), "%P")
        ivcmd_kode = (
            self.register(
                lambda: self.var_error.set(
                    "Kode barang hanya boleh huruf dan angka (maksimal 20 karakter)."
                )
            ),
        )
        ivcmd_harga = (
            self.register(
                lambda: self.var_error.set("Kolom harga hanya boleh berisi angka.")
            ),
        )
        ivcmd_stok = (
            self.register(
                lambda: self.var_error.set("Kolom stok hanya boleh berisi angka bulat.")
            ),
        )

        opsi_kategori = self._opsi_dropdown("kategori", KATEGORI_DEFAULT)
        opsi_satuan = self._opsi_dropdown("satuan", SATUAN_DEFAULT)

        daftar_field = [
            ("Kode Barang (Alfanumerik)", "kode_barang"),
            ("Nama Barang", "nama_barang"),
            ("Kategori", "kategori"),
            ("Satuan (Pcs/Rim/Dus)", "satuan"),
            ("Harga Beli (Rp)", "harga_beli"),
            ("Harga Jual (Rp)", "harga_jual"),
        ]
        if self.mode == "tambah":
            daftar_field.append(("Stok Awal", "stok"))
        daftar_field.append(("Batas Minimum Stok", "min_stok"))

        for baris_idx, (label_teks, key) in enumerate(daftar_field):
            tk.Label(
                body,
                text=label_teks,
                font=("Noto Sans", 9, "bold"),
                bg=t["canvas"],
                fg=t["ink"],
            ).grid(row=baris_idx, column=0, sticky="w", pady=6, padx=(0, 12))

            if key in ("kategori", "satuan"):
                opsi = opsi_kategori if key == "kategori" else opsi_satuan
                widget = ttk.Combobox(
                    body,
                    textvariable=self.vars[key],
                    values=opsi,
                    width=24,
                    state="normal",
                )
            elif key in ("harga_beli", "harga_jual"):
                widget = ttk.Entry(
                    body,
                    textvariable=self.vars[key],
                    width=26,
                    validate="key",
                    validatecommand=vcmd_harga,
                    invalidcommand=ivcmd_harga,
                )
                widget.bind(
                    "<KeyRelease>",
                    lambda _e, k=key, w=widget: self._on_ketik_harga(k, w),
                )
            elif key in ("stok", "min_stok"):
                widget = ttk.Entry(
                    body,
                    textvariable=self.vars[key],
                    width=26,
                    validate="key",
                    validatecommand=vcmd_digit,
                    invalidcommand=ivcmd_stok,
                )
            elif key == "kode_barang" and self.mode == "tambah":
                widget = ttk.Entry(
                    body,
                    textvariable=self.vars[key],
                    width=26,
                    validate="key",
                    validatecommand=vcmd_kode,
                    invalidcommand=ivcmd_kode,
                )
                widget.bind(
                    "<KeyRelease>",
                    lambda _e, w=widget: self._on_ketik_kode(w),
                )
                widget.focus_set()
            else:
                state = (
                    "readonly"
                    if (key == "kode_barang" and self.mode == "ubah")
                    else "normal"
                )
                widget = ttk.Entry(
                    body, textvariable=self.vars[key], width=26, state=state
                )
                if baris_idx == 0 and state == "normal":
                    widget.focus_set()

            widget.grid(row=baris_idx, column=1, sticky="ew", pady=6)
            self.widgets[key] = widget

        body.grid_columnconfigure(1, weight=1)

        tk.Label(
            body,
            textvariable=self.var_error,
            font=("Noto Sans", 9),
            fg=t["kritis_fg"],
            bg=t["canvas"],
            wraplength=420,
            justify="left",
        ).grid(row=len(daftar_field), column=0, columnspan=2, sticky="w", pady=(6, 0))

        tk.Label(
            body,
            textvariable=self.var_sukses,
            font=("Noto Sans", 9),
            fg=t["aman_fg"],
            bg=t["canvas"],
            wraplength=420,
            justify="left",
        ).grid(row=len(daftar_field) + 1, column=0, columnspan=2, sticky="w", pady=(2, 2))

        aksi = tk.Frame(body, bg=t["canvas"], pady=10)
        aksi.grid(row=len(daftar_field) + 2, column=0, columnspan=2, sticky="ew")
        ttk.Button(aksi, text="Batal", command=self.destroy).pack(
            side="right", padx=(8, 0)
        )
        ttk.Button(
            aksi,
            text="Simpan",
            style="Primary.TButton",
            command=lambda: self._simpan(lanjut=False),
        ).pack(side="right", padx=(8, 0))
        if self.mode == "tambah":
            ttk.Button(
                aksi,
                text="Simpan & Tambah Lagi",
                command=lambda: self._simpan(lanjut=True),
            ).pack(side="right")

    def _on_ketik_kode(self, widget: ttk.Entry) -> None:
        teks = self.vars["kode_barang"].get()
        atas = teks.upper()
        if teks != atas:
            self.vars["kode_barang"].set(atas)
            widget.icursor(tk.END)

    def _fokus_field_dari_pesan(self, pesan: str) -> None:
        teks = pesan.lower()
        urutan = (
            ("kode", "kode_barang"),
            ("nama barang", "nama_barang"),
            ("kategori", "kategori"),
            ("satuan", "satuan"),
            ("harga beli", "harga_beli"),
            ("harga jual", "harga_jual"),
            ("stok awal", "stok"),
            ("minimum", "min_stok"),
        )
        for kata, key in urutan:
            if kata in teks and key in self.widgets:
                self.widgets[key].focus_set()
                return

    def _simpan(self, lanjut: bool = False) -> None:
        self.var_sukses.set("")
        try:
            beli = validasi_bilangan_bulat(
                self.vars["harga_beli"].get(), "Harga beli", min_val=0
            )
            jual = validasi_bilangan_bulat(
                self.vars["harga_jual"].get(), "Harga jual", min_val=0
            )
            if jual < beli:
                tetap_simpan = messagebox.askyesno(
                    "Peringatan Harga Jual",
                    f"Harga jual (Rp {jual:,}) lebih rendah dari harga beli (Rp {beli:,}). Tetap simpan?",
                    parent=self,
                )
                if not tetap_simpan:
                    self.widgets["harga_jual"].focus_set()
                    return
        except ValidationError:
            pass

        payload = {k: v.get() for k, v in self.vars.items()}
        if self.mode == "tambah":
            sukses, pesan = self.stok_service.tambah_barang_baru(self.role, payload)
        else:
            sukses, pesan = self.stok_service.ubah_barang(
                self.role, int(self.barang["id"]), payload
            )

        if not sukses:
            self.var_error.set(pesan)
            self._fokus_field_dari_pesan(pesan)
            return

        if self.on_sukses:
            self.on_sukses()

        if lanjut and self.mode == "tambah":
            for key in ("kode_barang", "nama_barang", "harga_beli", "harga_jual", "stok"):
                self.vars[key].set("")
            self.var_error.set("")
            self.var_sukses.set(f"{pesan} Lanjut input barang berikutnya.")
            self.widgets["kode_barang"].focus_set()
            return

        messagebox.showinfo("Berhasil", pesan, parent=self)
        self.destroy()


class MutasiDialog(tk.Toplevel):
    """Dialog transaksi barang masuk atau barang keluar (anti-stok minus)."""

    def __init__(
        self,
        parent: tk.Misc,
        stok_service: StokService,
        role: str,
        barang: dict,
        jenis: str = "MASUK",
        on_sukses=None,
        tema: str = "light",
    ) -> None:
        super().__init__(parent)
        self.stok_service = stok_service
        self.role = role
        self.barang = barang
        self.jenis = jenis.upper()
        self.on_sukses = on_sukses
        self.tema = THEMES.get(tema, THEMES["light"])

        judul = (
            "Transaksi Barang Masuk (Restock)"
            if self.jenis == "MASUK"
            else "Transaksi Barang Keluar"
        )
        self.title(judul)
        self.resizable(False, False)
        self.configure(bg=self.tema["canvas"])
        self.transient(parent)
        self.grab_set()

        ket_default = "Pasokan Pemasok" if self.jenis == "MASUK" else "Penjualan Toko"
        self.var_jumlah = tk.StringVar()
        self.var_ket = tk.StringVar(value=ket_default)
        self.var_error = tk.StringVar(value="")
        self.var_ket.trace_add("write", lambda *_args: self.var_error.set(""))

        self._bangun_ui()
        self.update_idletasks()
        tinggi = max(290, self.winfo_reqheight() + 16)
        pusatkan_jendela(self, 410, tinggi)
        self.bind("<Return>", lambda _e: self._proses())
        self.bind("<Escape>", lambda _e: self.destroy())

    def _bangun_ui(self) -> None:
        t = self.tema
        warna_header = t["brand"] if self.jenis == "MASUK" else t["accent"]
        style_btn = "Primary.TButton" if self.jenis == "MASUK" else "Accent.TButton"
        vcmd_digit = (self.register(_hanya_digit), "%P")

        header = tk.Frame(self, bg=warna_header, padx=18, pady=12)
        header.pack(fill="x")
        tk.Label(
            header,
            text=f"{self.barang['kode_barang']} - {self.barang['nama_barang']}",
            font=("Noto Sans", 11, "bold"),
            fg="#FFFFFF",
            bg=warna_header,
        ).pack(anchor="w")
        tk.Label(
            header,
            text=f"Sisa stok fisik saat ini: {self.barang['stok']} {self.barang['satuan']}",
            font=("Noto Sans", 9),
            fg="#F3F4F6",
            bg=warna_header,
        ).pack(anchor="w")

        body = tk.Frame(self, bg=t["canvas"], padx=20, pady=16)
        body.pack(fill="both", expand=True)

        tk.Label(
            body,
            text=f"Kuantitas {self.jenis.title()} ({self.barang['satuan']}):",
            font=("Noto Sans", 9, "bold"),
            bg=t["canvas"],
            fg=t["ink"],
        ).pack(anchor="w", pady=(0, 4))
        ivcmd_digit = (
            self.register(
                lambda: self.var_error.set(
                    "Jumlah mutasi hanya boleh berupa angka bulat."
                )
            ),
        )
        self.entry_jml = ttk.Entry(
            body,
            textvariable=self.var_jumlah,
            font=("DejaVu Sans Mono", 11),
            validate="key",
            validatecommand=vcmd_digit,
            invalidcommand=ivcmd_digit,
        )
        self.entry_jml.pack(fill="x", ipady=3)
        self.entry_jml.bind("<KeyRelease>", lambda _e: self._cek_jumlah_realtime())
        self.entry_jml.focus_set()

        tk.Label(
            body,
            text="Keterangan:",
            font=("Noto Sans", 9, "bold"),
            bg=t["canvas"],
            fg=t["ink"],
        ).pack(anchor="w", pady=(10, 4))
        self.entry_ket = ttk.Entry(
            body, textvariable=self.var_ket, font=("Noto Sans", 10)
        )
        self.entry_ket.pack(fill="x", ipady=3)

        tk.Label(
            body,
            textvariable=self.var_error,
            font=("Noto Sans", 9),
            fg=t["kritis_fg"],
            bg=t["canvas"],
            wraplength=360,
            justify="left",
        ).pack(anchor="w", pady=(8, 2))

        aksi = tk.Frame(body, bg=t["canvas"], pady=10)
        aksi.pack(fill="x")
        ttk.Button(aksi, text="Batal", command=self.destroy).pack(
            side="right", padx=(8, 0)
        )
        ttk.Button(
            aksi, text="Simpan Transaksi", style=style_btn, command=self._proses
        ).pack(side="right")

    def _cek_jumlah_realtime(self) -> None:
        teks = self.var_jumlah.get().strip()
        if (
            self.jenis == "KELUAR"
            and teks.isdigit()
            and int(teks) > int(self.barang["stok"])
        ):
            self.var_error.set(
                f"Melebihi sisa stok fisik saat ini ({self.barang['stok']} {self.barang['satuan']})."
            )
        else:
            self.var_error.set("")

    def _proses(self) -> None:
        if self.jenis == "MASUK":
            sukses, pesan = self.stok_service.transaksi_masuk(
                self.role,
                int(self.barang["id"]),
                self.var_jumlah.get(),
                self.var_ket.get(),
            )
        else:
            sukses, pesan = self.stok_service.transaksi_keluar(
                self.role,
                int(self.barang["id"]),
                self.var_jumlah.get(),
                self.var_ket.get(),
            )

        if not sukses:
            self.var_error.set(pesan)
            if "keterangan" in pesan.lower():
                self.entry_ket.focus_set()
            else:
                self.entry_jml.focus_set()
            return

        messagebox.showinfo("Transaksi Berhasil", pesan, parent=self)
        if self.on_sukses:
            self.on_sukses()
        self.destroy()


class ProfilGudangDialog(tk.Toplevel):
    """Dialog pembaruan nama gudang dan nama pemilik usaha (khusus Owner)."""

    def __init__(
        self,
        parent: tk.Misc,
        stok_service: StokService,
        role: str,
        tema: str = "light",
        on_sukses=None,
    ) -> None:
        super().__init__(parent)
        self.stok_service = stok_service
        self.role = role
        self.tema = tema
        self.on_sukses = on_sukses

        t = THEMES[tema]
        profil = self.stok_service.get_profil_gudang()
        self.var_gudang = tk.StringVar(value=profil["nama_gudang"])
        self.var_owner = tk.StringVar(value=profil["nama_owner"])
        self.var_error = tk.StringVar(value="")
        self.var_gudang.trace_add("write", lambda *_args: self.var_error.set(""))
        self.var_owner.trace_add("write", lambda *_args: self.var_error.set(""))

        self.title("Profil Gudang")
        self.resizable(False, False)
        self.configure(bg=t["canvas"])
        self.transient(parent)
        self.grab_set()

        self._bangun_ui()
        self.update_idletasks()
        tinggi = max(self.winfo_reqheight(), 250)
        pusatkan_jendela(self, 400, tinggi)
        self.bind("<Return>", lambda _e: self._simpan())
        self.bind("<Escape>", lambda _e: self.destroy())

    def _bangun_ui(self) -> None:
        t = THEMES[self.tema]
        header = tk.Frame(self, bg=t["heading_bg"], padx=20, pady=12)
        header.pack(fill="x")
        tk.Label(
            header,
            text="Profil Gudang & Pemilik",
            font=("Noto Sans", 12, "bold"),
            fg=t["heading_fg"],
            bg=t["heading_bg"],
        ).pack(anchor="w")

        body = tk.Frame(self, bg=t["canvas"], padx=20, pady=16)
        body.pack(fill="both", expand=True)

        tk.Label(
            body,
            text="Nama Gudang / Toko:",
            font=("Noto Sans", 9, "bold"),
            bg=t["canvas"],
            fg=t["ink"],
        ).pack(anchor="w", pady=(0, 4))
        self.entry_gudang = ttk.Entry(
            body, textvariable=self.var_gudang, font=("Noto Sans", 10)
        )
        self.entry_gudang.pack(fill="x", ipady=3)
        self.entry_gudang.focus_set()

        tk.Label(
            body,
            text="Nama Pemilik (Owner):",
            font=("Noto Sans", 9, "bold"),
            bg=t["canvas"],
            fg=t["ink"],
        ).pack(anchor="w", pady=(10, 4))
        self.entry_owner = ttk.Entry(
            body, textvariable=self.var_owner, font=("Noto Sans", 10)
        )
        self.entry_owner.pack(fill="x", ipady=3)

        tk.Label(
            body,
            textvariable=self.var_error,
            font=("Noto Sans", 9),
            fg=t["kritis_fg"],
            bg=t["canvas"],
            wraplength=350,
            justify="left",
        ).pack(anchor="w", pady=(8, 2))

        aksi = tk.Frame(body, bg=t["canvas"], pady=10)
        aksi.pack(fill="x")
        ttk.Button(aksi, text="Batal", command=self.destroy).pack(
            side="right", padx=(8, 0)
        )
        ttk.Button(
            aksi, text="Simpan Profil", style="Primary.TButton", command=self._simpan
        ).pack(side="right")

    def _simpan(self) -> None:
        sukses, pesan = self.stok_service.ubah_profil_gudang(
            self.role, self.var_gudang.get(), self.var_owner.get()
        )
        if not sukses:
            self.var_error.set(pesan)
            if "pemilik" in pesan.lower():
                self.entry_owner.focus_set()
            else:
                self.entry_gudang.focus_set()
            return

        messagebox.showinfo("Profil Diperbarui", pesan, parent=self)
        if self.on_sukses:
            self.on_sukses()
        self.destroy()
