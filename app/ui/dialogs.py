"""
Dialog Form Tambah/Ubah Barang dan Transaksi Mutasi Stok Dual-Theme (Sesuai DESIGN.md)
PIC: MAHARDIKA ATHAILLAH (15260673) - Kelompok 4 Dasar Pemrograman 15.1C.30
"""

# =====================================================================
# GAMBARAN BESAR FILE INI
# Berisi jendela-jendela pop-up (dialog) untuk input data:
#   1) BarangFormDialog   : form TAMBAH / UBAH barang (khusus Owner)
#   2) MutasiDialog       : form BARANG MASUK / BARANG KELUAR untuk 1 barang
#   3) ProfilGudangDialog : form ubah nama gudang & nama pemilik (khusus Owner)
#   4) MutasiMassalDialog : form mutasi banyak barang sekaligus
# Di sini hanya ada tampilan + pengecekan ringan saat mengetik.
# Pemeriksaan & penyimpanan sebenarnya dikerjakan oleh StokService.
# =====================================================================
import tkinter as tk
from tkinter import messagebox, ttk

from app.services.stok_service import StokService
from app.services.validator import ValidationError, validasi_bilangan_bulat
from app.ui.login_dialog import pusatkan_jendela
from app.ui.theme import THEMES

# [UI] Pilihan bawaan dropdown Kategori (P06: tuple = daftar yang tidak bisa diubah)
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

# [UI] Pilihan bawaan dropdown Satuan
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


# [UI][KEUANGAN] Format angka harga saat diketik: '10000' -> '10.000'
# Semua karakter selain angka dibuang dulu, lalu diberi titik ribuan.
def _format_ribuan(teks: str) -> str:
    """Memformat deretan digit menjadi pemisah ribuan titik (contoh: 10000 -> 10.000)."""
    digit = "".join(ch for ch in str(teks) if ch.isdigit())
    if not digit:
        return ""
    return f"{int(digit):,}".replace(",", ".")


# [UI][VALIDASI] Penjaga ketikan (dipanggil setiap tombol keyboard ditekan):
# _hanya_digit             : hanya angka (untuk stok & jumlah)
# _hanya_digit_atau_pemisah: angka + titik/koma (untuk harga)
# _hanya_kode_barang       : huruf/angka, maks 20 karakter (untuk kode barang)
def _hanya_digit(nilai_baru: str) -> bool:
    return nilai_baru == "" or nilai_baru.isdigit()


def _hanya_digit_atau_pemisah(nilai_baru: str) -> bool:
    return all(ch.isdigit() or ch in ".," for ch in nilai_baru)


def _hanya_kode_barang(nilai_baru: str) -> bool:
    return nilai_baru == "" or (len(nilai_baru) <= 20 and nilai_baru.isalnum())


# [UI][BARANG] FORM TAMBAH / UBAH BARANG (khusus Owner)
# mode='tambah' -> form kosong + kolom Stok Awal
# mode='ubah'   -> form terisi data lama, kode barang dikunci (readonly), tanpa kolom stok
# on_sukses     -> fungsi yang dipanggil setelah berhasil (untuk refresh tabel utama)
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

        # Harga lama ditampilkan dengan titik ribuan supaya mudah dibaca
        harga_beli_awal = _format_ribuan(self.barang.get("harga_beli", ""))
        harga_jual_awal = _format_ribuan(self.barang.get("harga_jual", ""))

        # [P02-Dict] Kamus penampung isi setiap kolom form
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
        # Kalau user mengetik ulang, pesan error lama dihapus
        for var in self.vars.values():
            var.trace_add("write", lambda *_args: self.var_error.set(""))

        self._bangun_ui()
        self.update_idletasks()
        tinggi = max(430, self.winfo_reqheight() + 16)
        pusatkan_jendela(self, 470, tinggi)
        # Enter = Simpan, Ctrl+Enter = Simpan & Tambah Lagi, Esc = tutup
        self.bind("<Return>", lambda _e: self._simpan(lanjut=False))
        if self.mode == "tambah":
            self.bind("<Control-Return>", lambda _e: self._simpan(lanjut=True))
        self.bind("<Escape>", lambda _e: self.destroy())

    # [UI] Isi dropdown = pilihan bawaan + kategori/satuan yang sudah pernah dipakai
    # di database (jadi kategori buatan user sendiri ikut muncul).
    def _opsi_dropdown(self, field: str, bawaan: tuple[str, ...]) -> list[str]:
        opsi = list(bawaan)
        for item in self.stok_service.db.get_semua_barang():
            nilai = str(item.get(field, "")).strip()
            if nilai and nilai not in opsi:
                opsi.append(nilai)
        return opsi

    # [UI] Saat harga diketik, langsung diformat jadi ribuan & kursor pindah ke ujung
    def _on_ketik_harga(self, key: str, widget: ttk.Entry) -> None:
        terformat = _format_ribuan(self.vars[key].get())
        if self.vars[key].get() != terformat:
            self.vars[key].set(terformat)
            widget.icursor(tk.END)

    # [UI] Susun isi form baris demi baris
    def _bangun_ui(self) -> None:
        t = self.tema
        body = tk.Frame(self, bg=t["canvas"], padx=22, pady=16)
        body.pack(fill="both", expand=True)

        # Daftarkan penjaga ketikan & pesan error yang muncul jika ketikan ditolak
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

        # Daftar kolom form: (label di layar, kunci data)
        daftar_field = [
            ("Kode Barang (Alfanumerik)", "kode_barang"),
            ("Nama Barang", "nama_barang"),
            ("Kategori", "kategori"),
            ("Satuan (Pcs/Rim/Dus)", "satuan"),
            ("Harga Beli (Rp)", "harga_beli"),
            ("Harga Jual (Rp)", "harga_jual"),
        ]
        # Kolom Stok Awal hanya muncul saat TAMBAH barang
        if self.mode == "tambah":
            daftar_field.append(("Stok Awal", "stok"))
        daftar_field.append(("Batas Minimum Stok", "min_stok"))

        # [P05-Perulangan] Buat label + kolom isian untuk setiap field
        for baris_idx, (label_teks, key) in enumerate(daftar_field):
            tk.Label(
                body,
                text=label_teks,
                font=("Noto Sans", 9, "bold"),
                bg=t["canvas"],
                fg=t["ink"],
            ).grid(row=baris_idx, column=0, sticky="w", pady=6, padx=(0, 12))

            # [P04-Percabangan] Jenis kolom ditentukan oleh nama field-nya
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
            # Saat mode UBAH, kode barang tidak bisa diubah (readonly)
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

        # Label merah untuk pesan error, label hijau untuk pesan sukses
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

        # Tombol aksi: Batal, Simpan, dan (khusus tambah) Simpan & Tambah Lagi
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

    # [UI] Kode barang otomatis jadi HURUF BESAR saat diketik
    def _on_ketik_kode(self, widget: ttk.Entry) -> None:
        teks = self.vars["kode_barang"].get()
        atas = teks.upper()
        if teks != atas:
            self.vars["kode_barang"].set(atas)
            widget.icursor(tk.END)

    # [UI] Arahkan kursor ke kolom yang salah berdasarkan isi pesan error
    # Contoh: pesan mengandung 'harga jual' -> kursor pindah ke kolom Harga Jual.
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

    # [UI][BARANG][KEUANGAN] Saat tombol Simpan ditekan:
    # 1) Cek RUGI: kalau harga jual < harga beli, minta konfirmasi dulu (Ya/Tidak)
    # 2) Kirim semua isian ke StokService (tambah_barang_baru / ubah_barang)
    # 3) Gagal -> tampilkan pesan error. Berhasil -> refresh tabel utama.
    # 4) Kalau 'Simpan & Tambah Lagi', form dikosongkan untuk barang berikutnya.
    def _simpan(self, lanjut: bool = False) -> None:
        self.var_sukses.set("")
        try:
            beli = validasi_bilangan_bulat(
                self.vars["harga_beli"].get(), "Harga beli", min_val=0
            )
            jual = validasi_bilangan_bulat(
                self.vars["harga_jual"].get(), "Harga jual", min_val=0
            )
            # [KEUANGAN] Peringatan potensi rugi
            if jual < beli:
                tetap_simpan = messagebox.askyesno(
                    "Peringatan Harga Jual",
                    f"Harga jual (Rp {jual:,}) lebih rendah dari harga beli (Rp {beli:,}). Tetap simpan?",
                    parent=self,
                )
                if not tetap_simpan:
                    self.widgets["harga_jual"].focus_set()
                    return
        # Format salah diabaikan dulu di sini; nanti tetap ditolak oleh StokService
        except ValidationError:
            pass

        # Ambil semua isian form menjadi dict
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

        # Mode lanjut: kosongkan kolom (kategori/satuan/min stok dibiarkan) untuk input berikutnya
        if lanjut and self.mode == "tambah":
            for key in ("kode_barang", "nama_barang", "harga_beli", "harga_jual", "stok"):
                self.vars[key].set("")
            self.var_error.set("")
            self.var_sukses.set(f"{pesan} Lanjut input barang berikutnya.")
            self.widgets["kode_barang"].focus_set()
            return

        messagebox.showinfo("Berhasil", pesan, parent=self)
        self.destroy()


# [UI][MUTASI] FORM BARANG MASUK / KELUAR untuk satu barang
# Header hijau untuk MASUK, oranye untuk KELUAR.
# Menampilkan sisa stok sekarang supaya user tahu batas maksimal barang keluar.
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

        # Keterangan otomatis: MASUK = 'Pasokan Pemasok', KELUAR = 'Penjualan Toko'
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

    # [UI] Susun tampilan form mutasi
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
        # Setiap kali angka diketik, cek langsung apakah melebihi stok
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

    # [UI][VALIDASI][MUTASI] Peringatan ANTI-MINUS secara langsung saat mengetik
    # Khusus KELUAR: kalau jumlah > stok, langsung muncul tulisan merah
    # sebelum tombol simpan ditekan.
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

    # [UI][MUTASI] Saat 'Simpan Transaksi' ditekan:
    # MASUK -> StokService.transaksi_masuk, KELUAR -> StokService.transaksi_keluar
    # Gagal -> tampilkan pesan. Berhasil -> pesan sukses + refresh tabel utama.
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


# [UI][PROFIL] FORM PROFIL GUDANG: ubah nama gudang & nama pemilik (khusus Owner)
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
        # Isi awal form diambil dari profil yang tersimpan sekarang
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

    # [UI] Susun tampilan form profil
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

    # [UI][PROFIL] Simpan profil lewat StokService.ubah_profil_gudang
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


# [UI][MUTASI] FORM MUTASI MASSAL (banyak barang sekaligus)
# Tampil daftar semua barang, user cukup isi kolom Jumlah pada barang yang
# ingin diproses (yang kosong dilewati). Pilih jenis MASUK atau KELUAR di atas.
class MutasiMassalDialog(tk.Toplevel):
    """Dialog transaksi mutasi stok sekaligus untuk banyak barang dalam satu aksi."""

    def __init__(
        self,
        parent: tk.Misc,
        stok_service: StokService,
        role: str,
        on_sukses=None,
        tema: str = "light",
        jenis_awal: str = "MASUK",
    ) -> None:
        super().__init__(parent)
        self.stok_service = stok_service
        self.role = role
        self.on_sukses = on_sukses
        self.tema = THEMES.get(tema, THEMES["light"])

        self.var_jenis = tk.StringVar(
            value="KELUAR" if jenis_awal.upper() == "KELUAR" else "MASUK"
        )
        ket_awal = (
            "Penjualan Toko"
            if self.var_jenis.get() == "KELUAR"
            else "Pasokan Pemasok"
        )
        self.var_ket = tk.StringVar(value=ket_awal)
        self.var_error = tk.StringVar(value="")
        # entries_jumlah: list berisi (data barang, isian jumlah, kolom input) tiap baris
        self.entries_jumlah: list[tuple[dict, tk.StringVar, ttk.Entry]] = []

        self.title("Mutasi Stok Sekaligus")
        self.resizable(True, True)
        self.minsize(560, 420)
        self.configure(bg=self.tema["canvas"])
        self.transient(parent)
        self.grab_set()

        self._bangun_ui()
        pusatkan_jendela(self, 640, 500)
        self.bind("<Control-Return>", lambda _e: self._proses())
        self.bind("<Escape>", lambda _e: self.destroy())

    # [UI] Saat jenis diganti, keterangan default ikut diganti (kalau belum diubah user)
    def _on_ubah_jenis(self) -> None:
        ket = self.var_ket.get().strip()
        if ket in ("", "Pasokan Pemasok", "Penjualan Toko"):
            self.var_ket.set(
                "Penjualan Toko" if self.var_jenis.get() == "KELUAR" else "Pasokan Pemasok"
            )
        self.var_error.set("")

    # [UI] Susun tampilan: header, pilihan jenis + keterangan, tabel isian, tombol
    def _bangun_ui(self) -> None:
        t = self.tema
        header = tk.Frame(self, bg=t["heading_bg"], padx=20, pady=12)
        header.pack(fill="x")
        tk.Label(
            header,
            text="Mutasi Stok Sekaligus",
            font=("Noto Sans", 12, "bold"),
            fg=t["heading_fg"],
            bg=t["heading_bg"],
        ).pack(anchor="w")
        tk.Label(
            header,
            text="Isi jumlah pada barang yang ingin diproses (kosongkan yang tidak berubah).",
            font=("Noto Sans", 8),
            fg=t["heading_fg"],
            bg=t["heading_bg"],
        ).pack(anchor="w")

        kontrol = tk.Frame(self, bg=t["canvas"], padx=18, pady=10)
        kontrol.pack(fill="x")

        tk.Label(
            kontrol,
            text="Jenis:",
            font=("Noto Sans", 9, "bold"),
            bg=t["canvas"],
            fg=t["ink"],
        ).pack(side="left", padx=(0, 8))
        ttk.Radiobutton(
            kontrol,
            text="Barang Masuk",
            value="MASUK",
            variable=self.var_jenis,
            command=self._on_ubah_jenis,
        ).pack(side="left", padx=(0, 10))
        ttk.Radiobutton(
            kontrol,
            text="Barang Keluar",
            value="KELUAR",
            variable=self.var_jenis,
            command=self._on_ubah_jenis,
        ).pack(side="left", padx=(0, 14))

        tk.Label(
            kontrol,
            text="Keterangan:",
            font=("Noto Sans", 9, "bold"),
            bg=t["canvas"],
            fg=t["ink"],
        ).pack(side="left", padx=(0, 6))
        ttk.Entry(kontrol, textvariable=self.var_ket, font=("Noto Sans", 9)).pack(
            side="left", fill="x", expand=True
        )

        # Wadah tabel dengan judul kolom: Kode, Nama Barang, Stok Kini, Jumlah
        wadah_tabel = tk.Frame(
            self,
            bg=t["surface"],
            highlightthickness=1,
            highlightbackground=t["border"],
        )
        wadah_tabel.pack(fill="both", expand=True, padx=18, pady=(0, 8))

        kepala = tk.Frame(wadah_tabel, bg=t["heading_bg"], padx=10, pady=6)
        kepala.pack(fill="x")
        for teks, lebar, anchor in (
            ("Kode", 10, "w"),
            ("Nama Barang", 28, "w"),
            ("Stok Kini", 12, "center"),
            ("Jumlah", 12, "center"),
        ):
            tk.Label(
                kepala,
                text=teks,
                width=lebar,
                anchor=anchor,
                font=("Noto Sans", 9, "bold"),
                bg=t["heading_bg"],
                fg=t["heading_fg"],
            ).pack(side="left", padx=4)

        # Canvas + Scrollbar supaya daftar barang yang panjang bisa digulir
        canvas = tk.Canvas(wadah_tabel, bg=t["surface"], highlightthickness=0)
        scroll = ttk.Scrollbar(wadah_tabel, orient="vertical", command=canvas.yview)
        isi_frame = tk.Frame(canvas, bg=t["surface"])

        isi_frame.bind(
            "<Configure>",
            lambda _e: canvas.configure(scrollregion=canvas.bbox("all")),
        )
        win_id = canvas.create_window((0, 0), window=isi_frame, anchor="nw")
        canvas.bind(
            "<Configure>",
            lambda e: canvas.itemconfigure(win_id, width=e.width),
        )
        canvas.configure(yscrollcommand=scroll.set)
        canvas.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        vcmd_digit = (self.register(_hanya_digit), "%P")
        ivcmd_digit = (
            self.register(
                lambda: self.var_error.set(
                    "Jumlah mutasi hanya boleh berupa angka bulat."
                )
            ),
        )

        # [P05-Perulangan] Buat 1 baris isian untuk setiap barang
        daftar = self.stok_service.daftar_barang(role=self.role)
        for idx, item in enumerate(daftar):
            # Warna latar selang-seling (zebra)
            bg_baris = t["surface"] if idx % 2 == 0 else t["surface_alt"]
            baris = tk.Frame(isi_frame, bg=bg_baris, padx=10, pady=4)
            baris.pack(fill="x")

            tk.Label(
                baris,
                text=item["kode_barang"],
                width=10,
                anchor="w",
                font=("DejaVu Sans Mono", 9, "bold"),
                bg=bg_baris,
                fg=t["ink"],
            ).pack(side="left", padx=4)
            tk.Label(
                baris,
                text=item["nama_barang"],
                width=28,
                anchor="w",
                font=("Noto Sans", 9),
                bg=bg_baris,
                fg=t["ink"],
            ).pack(side="left", padx=4)
            tk.Label(
                baris,
                text=f"{item['stok']} {item['satuan']}",
                width=12,
                anchor="center",
                font=("Noto Sans", 9),
                bg=bg_baris,
                # Stok barang KRITIS ditulis merah
                fg=t["kritis_fg"] if item["status"] == "KRITIS" else t["ink_muted"],
            ).pack(side="left", padx=4)

            var_jml = tk.StringVar(value="")
            var_jml.trace_add("write", lambda *_args: self.var_error.set(""))
            ent = ttk.Entry(
                baris,
                textvariable=var_jml,
                width=10,
                justify="center",
                font=("DejaVu Sans Mono", 9),
                validate="key",
                validatecommand=vcmd_digit,
                invalidcommand=ivcmd_digit,
            )
            ent.pack(side="left", padx=4)
            if idx == 0:
                ent.focus_set()
            self.entries_jumlah.append((item, var_jml, ent))

        bawah = tk.Frame(self, bg=t["canvas"], padx=18, pady=10)
        bawah.pack(fill="x")
        tk.Label(
            bawah,
            textvariable=self.var_error,
            font=("Noto Sans", 9),
            fg=t["kritis_fg"],
            bg=t["canvas"],
            wraplength=420,
            justify="left",
        ).pack(side="left", fill="x", expand=True)
        ttk.Button(bawah, text="Batal", command=self.destroy).pack(
            side="right", padx=(8, 0)
        )
        ttk.Button(
            bawah,
            text="Simpan Semua",
            style="Primary.TButton",
            command=self._proses,
        ).pack(side="right")

    # [UI][MUTASI] Saat 'Simpan Semua' ditekan:
    # Kumpulkan hanya baris yang jumlahnya diisi (bukan kosong / 0), lalu kirim
    # ke StokService.transaksi_mutasi_massal (prinsip semua-atau-tidak-sama-sekali).
    def _proses(self) -> None:
        daftar_item = []
        for item, var_jml, _ent in self.entries_jumlah:
            teks = var_jml.get().strip()
            if not teks or teks == "0":
                continue
            daftar_item.append({"barang_id": int(item["id"]), "jumlah": teks})

        sukses, pesan = self.stok_service.transaksi_mutasi_massal(
            self.role,
            self.var_jenis.get(),
            daftar_item,
            self.var_ket.get(),
        )
        if not sukses:
            self.var_error.set(pesan)
            return

        messagebox.showinfo("Mutasi Massal Berhasil", pesan, parent=self)
        if self.on_sukses:
            self.on_sukses()
        self.destroy()
