"""
Sistem Tema Dual-Theme (Light & Dark Mode) Terverifikasi WCAG AA (Sesuai DESIGN.md)
PIC: YUKEN VELINO (15260767) - Kelompok 4 Dasar Pemrograman 15.1C.30
"""

# =====================================================================
# GAMBARAN BESAR FILE INI
# Mengatur WARNA dan GAYA tampilan aplikasi. Ada 2 tema: terang (light) dan
# gelap (dark). Kode warna ditulis dalam format HEX, misal #14532D = hijau tua.
# Kombinasi warnanya sudah dicek kontrasnya (standar WCAG AA) supaya teks
# tetap mudah dibaca.
# =====================================================================
from pathlib import Path
import tkinter as tk
from tkinter import ttk

from app.utils.paths import get_asset_path

# [UI] Lokasi file gambar logo kecil di pojok aplikasi
LOGO_ICON_PATH = get_asset_path("docs", "assets", "logo_stokku_icon.png")

# [UI][TEMA] Kamus palet warna. Arti beberapa kunci:
#   canvas/surface   = warna latar belakang halaman / kartu
#   ink / ink_muted  = warna teks utama / teks redup
#   brand            = warna utama (hijau Stokku)
#   accent           = warna penegas (oranye) untuk tombol penting
#   kritis_fg/bg     = warna baris barang berstatus KRITIS (merah)
#   aman_fg/bg       = warna status AMAN / transaksi MASUK (hijau)
#   keluar_fg/bg     = warna transaksi KELUAR (kuning/oranye)
#   badge_owner/karyawan_bg = warna label peran di pojok atas
THEMES = {
    "light": {
        "nama": "light",
        "canvas": "#F4F6F8",
        "surface": "#FFFFFF",
        "surface_alt": "#F9FAFB",
        "sidebar_bg": "#FFFFFF",
        "sidebar_active_bg": "#ECFDF5",
        "sidebar_active_fg": "#14532D",
        "border": "#DCE1E7",
        "ink": "#111827",
        "ink_muted": "#4B5563",
        "brand": "#14532D",
        "brand_hover": "#166534",
        "brand_graphic": "#14532D",
        "accent": "#C2410C",
        "accent_hover": "#9A3412",
        "kritis_fg": "#991B1B",
        "kritis_bg": "#FEF2F2",
        "aman_fg": "#065F46",
        "aman_bg": "#ECFDF5",
        "keluar_fg": "#92400E",
        "keluar_bg": "#FFFBEB",
        "heading_bg": "#14532D",
        "heading_fg": "#FFFFFF",
        "select_bg": "#DCFCE7",
        "select_fg": "#111827",
        "btn_bg": "#E5E7EB",
        "btn_fg": "#111827",
        "btn_hover": "#D1D5DB",
        "badge_owner_bg": "#14532D",
        "badge_karyawan_bg": "#C2410C",
    },
    # Tema GELAP: kunci sama, nilai warnanya versi gelap
    "dark": {
        "nama": "dark",
        "canvas": "#0F1419",
        "surface": "#182026",
        "surface_alt": "#212B34",
        "sidebar_bg": "#182026",
        "sidebar_active_bg": "#102F24",
        "sidebar_active_fg": "#6EE7B7",
        "border": "#2D3945",
        "ink": "#F3F4F6",
        "ink_muted": "#9CA3AF",
        "brand": "#15803D",
        "brand_hover": "#166534",
        "brand_graphic": "#22C55E",
        "accent": "#C2410C",
        "accent_hover": "#9A3412",
        "kritis_fg": "#FCA5A5",
        "kritis_bg": "#3B181C",
        "aman_fg": "#6EE7B7",
        "aman_bg": "#102F24",
        "keluar_fg": "#FCD34D",
        "keluar_bg": "#362612",
        "heading_bg": "#212B34",
        "heading_fg": "#F3F4F6",
        "select_bg": "#1E3A2F",
        "select_fg": "#F3F4F6",
        "btn_bg": "#212B34",
        "btn_fg": "#F3F4F6",
        "btn_hover": "#2D3945",
        "badge_owner_bg": "#15803D",
        "badge_karyawan_bg": "#C2410C",
    },
}


# [UI] Muat gambar logo; kalau file tidak ada/rusak, kembalikan None (tidak crash)
def muat_ikon_logo() -> tk.PhotoImage | None:
    """Memuat ikon logo Stokku 36x36 jika berkas PNG tersedia."""
    if not LOGO_ICON_PATH.is_file():
        return None
    try:
        return tk.PhotoImage(file=str(LOGO_ICON_PATH))
    except tk.TclError:
        return None


# [UI][TEMA] Terapkan warna tema ke semua komponen (tabel, kolom isian, tombol, dll)
# Dipanggil saat aplikasi dibuka dan saat user menekan tombol ganti tema.
def terapkan_ttk_style(root: tk.Misc, nama_tema: str = "light") -> dict:
    """Menerapkan palet tema ke seluruh widget ttk di jendela aktif."""
    tema = THEMES.get(nama_tema, THEMES["light"])
    style = ttk.Style(root)
    # 'clam' = gaya dasar Tkinter yang paling mudah diwarnai ulang
    if "clam" in style.theme_names():
        style.theme_use("clam")

    font_ui = ("Noto Sans", 9)
    font_bold = ("Noto Sans", 9, "bold")

    style.configure("TFrame", background=tema["surface"])
    style.configure("Canvas.TFrame", background=tema["canvas"])

    # Gaya tabel (Treeview): tinggi baris 28 piksel, warna saat baris dipilih
    style.configure(
        "Treeview",
        background=tema["surface"],
        fieldbackground=tema["surface"],
        foreground=tema["ink"],
        bordercolor=tema["border"],
        rowheight=28,
        font=font_ui,
    )
    style.map(
        "Treeview",
        background=[("selected", tema["select_bg"])],
        foreground=[("selected", tema["select_fg"])],
    )
    # Gaya judul kolom tabel (header hijau, teks putih)
    style.configure(
        "Treeview.Heading",
        background=tema["heading_bg"],
        foreground=tema["heading_fg"],
        relief="flat",
        font=font_bold,
        padding=(6, 5),
    )
    style.map(
        "Treeview.Heading",
        background=[("active", tema["brand_hover"])],
    )

    # Gaya kolom isian teks (Entry)
    style.configure(
        "TEntry",
        fieldbackground=tema["surface"],
        foreground=tema["ink"],
        insertcolor=tema["ink"],
        bordercolor=tema["border"],
        padding=4,
    )

    # Gaya pilihan dropdown (Combobox)
    style.configure(
        "TCombobox",
        fieldbackground=tema["surface"],
        background=tema["btn_bg"],
        foreground=tema["ink"],
        arrowcolor=tema["ink"],
        bordercolor=tema["border"],
        padding=4,
    )
    style.map(
        "TCombobox",
        fieldbackground=[("readonly", tema["surface"])],
        foreground=[("readonly", tema["ink"])],
    )
    root.option_add("*TCombobox*Listbox.background", tema["surface"])
    root.option_add("*TCombobox*Listbox.foreground", tema["ink"])
    root.option_add("*TCombobox*Listbox.selectBackground", tema["select_bg"])
    root.option_add("*TCombobox*Listbox.selectForeground", tema["select_fg"])

    # Gaya tombol biasa
    style.configure(
        "TButton",
        background=tema["btn_bg"],
        foreground=tema["btn_fg"],
        bordercolor=tema["border"],
        focusthickness=1,
        font=font_ui,
        padding=(10, 5),
    )
    style.map(
        "TButton",
        background=[("disabled", tema["surface_alt"]), ("active", tema["btn_hover"])],
        foreground=[("disabled", tema["ink_muted"])],
    )

    # Tombol utama (hijau), misal 'Simpan'
    style.configure(
        "Primary.TButton",
        background=tema["brand"],
        foreground="#FFFFFF",
        bordercolor=tema["brand"],
        font=font_bold,
        padding=(12, 6),
    )
    style.map(
        "Primary.TButton",
        background=[("disabled", tema["surface_alt"]), ("active", tema["brand_hover"])],
        foreground=[("disabled", tema["ink_muted"])],
    )

    # Tombol penegas (oranye), misal 'Barang Keluar'
    style.configure(
        "Accent.TButton",
        background=tema["accent"],
        foreground="#FFFFFF",
        bordercolor=tema["accent"],
        font=font_bold,
        padding=(12, 6),
    )
    style.map(
        "Accent.TButton",
        background=[("disabled", tema["surface_alt"]), ("active", tema["accent_hover"])],
        foreground=[("disabled", tema["ink_muted"])],
    )

    # Gaya tombol pilihan bulat (Radiobutton)
    style.configure(
        "TRadiobutton",
        background=tema["canvas"],
        foreground=tema["ink"],
        font=font_ui,
    )
    style.map(
        "TRadiobutton",
        background=[("active", tema["canvas"])],
        foreground=[("active", tema["ink"])],
    )

    # Gaya batang gulir (Scrollbar)
    style.configure(
        "TScrollbar",
        background=tema["surface_alt"],
        troughcolor=tema["canvas"],
        bordercolor=tema["border"],
        arrowcolor=tema["ink_muted"],
    )

    return tema
