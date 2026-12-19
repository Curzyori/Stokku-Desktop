"""
Dialog Login Peran (Owner / Karyawan) & Ubah PIN Dual-Theme (Sesuai DESIGN.md)
PIC: MAHARDIKA ATHAILLAH (15260673) - Kelompok 4 Dasar Pemrograman 15.1C.30
"""

# =====================================================================
# GAMBARAN BESAR FILE INI
# Berisi 2 jendela kecil (dialog):
#   1) LoginDialog   : layar masuk - pilih peran Owner/Karyawan + ketik PIN
#   2) UbahPinDialog : layar ganti PIN (khusus Owner)
# Tampilan saja; pengecekan PIN yang sebenarnya ada di auth_service.py.
# =====================================================================
import tkinter as tk
from tkinter import messagebox, ttk

from app.services.auth_service import ROLE_KARYAWAN, ROLE_OWNER, AuthService
from app.ui.theme import THEMES, muat_ikon_logo


# [UI] Letakkan jendela tepat di tengah layar monitor
def pusatkan_jendela(win: tk.Misc, lebar: int, tinggi: int) -> None:
    """Menempatkan jendela di tengah layar."""
    win.update_idletasks()
    # Rumus posisi tengah: (lebar layar - lebar jendela) / 2
    x = max(0, (win.winfo_screenwidth() - lebar) // 2)
    y = max(0, (win.winfo_screenheight() - tinggi) // 2)
    win.geometry(f"{lebar}x{tinggi}+{x}+{y}")


# [UI][VALIDASI] Penjaga kolom PIN saat mengetik:
# hanya angka dan maksimal 6 digit. Huruf yang diketik langsung ditolak.
def _hanya_pin_angka(nilai_baru: str) -> bool:
    return len(nilai_baru) <= 6 and (nilai_baru == "" or nilai_baru.isdigit())


# [UI][LOGIN/ROLE] Jendela LOGIN
class LoginDialog(tk.Toplevel):
    """Dialog pemilihan peran dan verifikasi PIN sebelum masuk ke aplikasi."""

    def __init__(
        self,
        parent: tk.Misc,
        auth_service: AuthService,
        role_awal: str = ROLE_OWNER,
        tema: str = "light",
    ) -> None:
        super().__init__(parent)
        self.auth_service = auth_service
        self.tema = THEMES.get(tema, THEMES["light"])
        # hasil_role = peran yang berhasil login (None kalau batal/ditutup)
        self.hasil_role: str | None = None
        self._ikon_logo = muat_ikon_logo()

        self.title("Masuk Akun - Stokku Desktop")
        self.resizable(False, False)
        self.configure(bg=self.tema["canvas"])

        # Variabel penampung isian: peran terpilih, PIN yang diketik, pesan error
        self.var_role = tk.StringVar(value=role_awal)
        self.var_pin = tk.StringVar()
        self.var_error = tk.StringVar()

        self._bangun_ui()
        self.update_idletasks()
        tinggi_login = max(370, self.winfo_reqheight() + 16)
        pusatkan_jendela(self, 400, tinggi_login)

        # Atur jendela login agar selalu di depan dan fokus
        if parent.winfo_viewable():
            self.transient(parent)

        self.deiconify()
        self.lift()
        self.update_idletasks()
        # grab_set = jendela lain tidak bisa diklik sebelum login selesai
        try:
            self.grab_set()
        except tk.TclError:
            pass

        # Tombol X = batal, Enter = masuk, Esc = batal
        self.protocol("WM_DELETE_WINDOW", self._batal)
        self.bind("<Return>", lambda _e: self._proses_login())
        self.bind("<Escape>", lambda _e: self._batal())
        self.focus_force()
        self.entry_pin.focus_set()

    # [UI] Susun tampilan login: header hijau + logo, pilihan peran, kolom PIN, tombol
    def _bangun_ui(self) -> None:
        t = self.tema
        header = tk.Frame(self, bg=t["brand"], padx=20, pady=14)
        header.pack(fill="x")

        if self._ikon_logo is not None:
            tk.Label(header, image=self._ikon_logo, bg=t["brand"]).pack(
                side="left", padx=(0, 12)
            )

        teks_header = tk.Frame(header, bg=t["brand"])
        teks_header.pack(side="left", fill="x")
        tk.Label(
            teks_header,
            text="Stokku Desktop",
            font=("Noto Sans", 14, "bold"),
            fg="#FFFFFF",
            bg=t["brand"],
        ).pack(anchor="w")
        tk.Label(
            teks_header,
            text="Pilih peran dan masukkan PIN akses",
            font=("Noto Sans", 9),
            fg="#E5E7EB",
            bg=t["brand"],
        ).pack(anchor="w")

        body = tk.Frame(self, bg=t["canvas"], padx=22, pady=16)
        body.pack(fill="both", expand=True)

        tk.Label(
            body,
            text="Peran Pengguna:",
            font=("Noto Sans", 10, "bold"),
            bg=t["canvas"],
            fg=t["ink"],
        ).pack(anchor="w")

        frame_role = tk.Frame(body, bg=t["canvas"], pady=6)
        frame_role.pack(fill="x")
        # Pilihan peran (radio button): Owner atau Karyawan
        ttk.Radiobutton(
            frame_role,
            text="Owner (Akses Penuh)",
            value=ROLE_OWNER,
            variable=self.var_role,
        ).pack(side="left", padx=(0, 14))
        ttk.Radiobutton(
            frame_role,
            text="Karyawan (Gudang)",
            value=ROLE_KARYAWAN,
            variable=self.var_role,
        ).pack(side="left")

        tk.Label(
            body,
            text="PIN Akses (4-6 digit):",
            font=("Noto Sans", 10, "bold"),
            bg=t["canvas"],
            fg=t["ink"],
        ).pack(anchor="w", pady=(8, 4))

        # Pasang penjaga input PIN (hanya angka, maks 6 digit)
        vcmd_pin = (self.register(_hanya_pin_angka), "%P")
        ivcmd_pin = (
            self.register(
                lambda: self.var_error.set(
                    "PIN hanya boleh berisi 4 sampai 6 digit angka."
                )
            ),
        )
        # Kolom PIN; show='•' supaya angka yang diketik disamarkan
        self.entry_pin = ttk.Entry(
            body,
            textvariable=self.var_pin,
            show="•",
            font=("DejaVu Sans Mono", 12),
            validate="key",
            validatecommand=vcmd_pin,
            invalidcommand=ivcmd_pin,
        )
        self.entry_pin.pack(fill="x", ipady=4)

        # Label merah untuk menampilkan pesan error login
        tk.Label(
            body,
            textvariable=self.var_error,
            font=("Noto Sans", 9),
            fg=t["kritis_fg"],
            bg=t["canvas"],
            wraplength=350,
            justify="left",
        ).pack(anchor="w", pady=(6, 4))


        aksi = tk.Frame(body, bg=t["canvas"])
        aksi.pack(fill="x", pady=(6, 0))
        ttk.Button(aksi, text="Batal", command=self._batal).pack(
            side="right", padx=(8, 0)
        )
        ttk.Button(
            aksi, text="Masuk", style="Primary.TButton", command=self._proses_login
        ).pack(side="right")

    # [UI][LOGIN/ROLE] Saat tombol 'Masuk' ditekan:
    # kirim peran + PIN ke AuthService. Gagal -> tampilkan pesan & kosongkan PIN.
    # Berhasil -> simpan peran ke hasil_role lalu tutup jendela login.
    def _proses_login(self) -> None:
        role = self.var_role.get()
        pin = self.var_pin.get()
        sukses, pesan = self.auth_service.verifikasi_login(role, pin)
        if not sukses:
            self.var_error.set(pesan)
            self.var_pin.set("")
            self.entry_pin.focus_set()
            return
        self.hasil_role = role
        self.destroy()

    # [UI] Batal login: hasil_role dikosongkan (saat login pertama aplikasi ditutup; saat Ganti Akun, sesi lama tetap jalan)
    def _batal(self) -> None:
        self.hasil_role = None
        self.destroy()


# [UI][LOGIN/ROLE] Jendela UBAH PIN (khusus Owner)
class UbahPinDialog(tk.Toplevel):
    """Dialog pembaruan PIN untuk Owner dan Karyawan (khusus Owner)."""

    def __init__(
        self,
        parent: tk.Misc,
        auth_service: AuthService,
        role_aktif: str,
        tema: str = "light",
    ) -> None:
        super().__init__(parent)
        self.auth_service = auth_service
        self.role_aktif = role_aktif
        self.tema = THEMES.get(tema, THEMES["light"])

        self.title("Ubah PIN Akses")
        self.resizable(False, False)
        self.configure(bg=self.tema["canvas"])
        self.transient(parent)
        self.grab_set()

        # var_target = peran yang PIN-nya mau diubah (default Karyawan)
        self.var_target = tk.StringVar(value=ROLE_KARYAWAN)
        self.var_pin_owner = tk.StringVar()
        self.var_pin_baru = tk.StringVar()
        self.var_konfirmasi = tk.StringVar()
        self.var_error = tk.StringVar(value="")
        # Setiap kali isian diketik ulang, pesan error lama dihapus
        for var in (self.var_pin_owner, self.var_pin_baru, self.var_konfirmasi):
            var.trace_add("write", lambda *_args: self.var_error.set(""))

        self._bangun_ui()
        self.update_idletasks()
        tinggi_ubah = max(360, self.winfo_reqheight() + 16)
        pusatkan_jendela(self, 390, tinggi_ubah)
        self.bind("<Return>", lambda _e: self._simpan())
        self.bind("<Escape>", lambda _e: self.destroy())

    # [UI] Susun tampilan: pilih target peran, 3 kolom PIN, tombol Simpan/Batal
    def _bangun_ui(self) -> None:
        t = self.tema
        body = tk.Frame(self, bg=t["canvas"], padx=22, pady=18)
        body.pack(fill="both", expand=True)

        tk.Label(
            body,
            text="Peran yang Diubah PIN-nya:",
            font=("Noto Sans", 9, "bold"),
            bg=t["canvas"],
            fg=t["ink"],
        ).pack(anchor="w")

        frame_target = tk.Frame(body, bg=t["canvas"], pady=4)
        frame_target.pack(fill="x", pady=(0, 8))
        ttk.Radiobutton(
            frame_target, text="Karyawan", value=ROLE_KARYAWAN, variable=self.var_target
        ).pack(side="left", padx=(0, 16))
        ttk.Radiobutton(
            frame_target, text="Owner", value=ROLE_OWNER, variable=self.var_target
        ).pack(side="left")

        vcmd_pin = (self.register(_hanya_pin_angka), "%P")
        ivcmd_pin = (
            self.register(
                lambda: self.var_error.set(
                    "PIN hanya boleh berisi 4 sampai 6 digit angka."
                )
            ),
        )
        entries_pin: list[ttk.Entry] = []
        # [P05-Perulangan] Buat 3 kolom PIN sekaligus pakai perulangan
        for label_teks, var in (
            ("PIN Owner Saat Ini:", self.var_pin_owner),
            ("PIN Baru (4-6 digit angka):", self.var_pin_baru),
            ("Konfirmasi PIN Baru:", self.var_konfirmasi),
        ):
            tk.Label(
                body,
                text=label_teks,
                font=("Noto Sans", 9, "bold"),
                bg=t["canvas"],
                fg=t["ink"],
            ).pack(anchor="w", pady=(6, 2))
            ent = ttk.Entry(
                body,
                textvariable=var,
                show="•",
                font=("DejaVu Sans Mono", 11),
                validate="key",
                validatecommand=vcmd_pin,
                invalidcommand=ivcmd_pin,
            )
            ent.pack(fill="x", ipady=3)
            entries_pin.append(ent)

        self.entry_pin_lama, self.entry_pin_baru, self.entry_pin_konf = entries_pin

        tk.Label(
            body,
            textvariable=self.var_error,
            font=("Noto Sans", 9),
            fg=t["kritis_fg"],
            bg=t["canvas"],
            wraplength=340,
            justify="left",
        ).pack(anchor="w", pady=(8, 2))

        aksi = tk.Frame(body, bg=t["canvas"], pady=10)
        aksi.pack(fill="x")
        ttk.Button(aksi, text="Batal", command=self.destroy).pack(
            side="right", padx=(8, 0)
        )
        ttk.Button(
            aksi, text="Simpan PIN", style="Primary.TButton", command=self._simpan
        ).pack(side="right")

    # [UI][LOGIN/ROLE] Saat 'Simpan PIN' ditekan:
    # 1) PIN baru & konfirmasi harus sama
    # 2) kirim ke AuthService.ubah_pin (cek PIN Owner lama, simpan PIN baru)
    def _simpan(self) -> None:
        if self.var_pin_baru.get() != self.var_konfirmasi.get():
            self.var_error.set("Konfirmasi PIN baru harus sama dengan PIN baru.")
            self.entry_pin_konf.focus_set()
            return

        sukses, pesan = self.auth_service.ubah_pin(
            role_aktif=self.role_aktif,
            role_target=self.var_target.get(),
            pin_owner_saat_ini=self.var_pin_owner.get(),
            pin_baru=self.var_pin_baru.get(),
        )
        if not sukses:
            self.var_error.set(pesan)
            if "pin baru" in pesan.lower():
                self.entry_pin_baru.focus_set()
            else:
                self.entry_pin_lama.focus_set()
            return

        messagebox.showinfo("Berhasil", pesan, parent=self)
        self.destroy()
