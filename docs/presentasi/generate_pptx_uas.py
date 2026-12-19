"""
Generator Presentasi Final UAS Stokku Desktop (18 Slide Widescreen 16:9).
Menyusun slide per peran (Yuken: Backend, Mahardika: UI/UX, Renkyna: Laporan & Poster)
dengan visual asli aplikasi, poster, diagram, serta catatan presenter per slide.

Jalankan:
    uv run --with python-pptx --with pillow python3 docs/presentasi/generate_pptx_uas.py
"""

from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "docs" / "assets"
POSTER_PNG = ROOT / "docs" / "poster" / "POSTER_STOKKU_DESKTOP_A4.png"
OUT_PPTX = Path(__file__).resolve().parent / "STOKKU_DESKTOP_FINAL_UAS.pptx"

# Palet warna Stokku Desktop (konsisten dengan DESIGN.md)
C_PRIMARY = RGBColor(0x14, 0x53, 0x2D)
C_PRIMARY_LIGHT = RGBColor(0x16, 0xA3, 0x4A)
C_PRIMARY_SOFT = RGBColor(0xEC, 0xFD, 0xF5)
C_ACCENT = RGBColor(0xC2, 0x41, 0x0C)
C_ACCENT_SOFT = RGBColor(0xFF, 0xF7, 0xED)
C_BG = RGBColor(0xF8, 0xFA, 0xFC)
C_CARD = RGBColor(0xFF, 0xFF, 0xFF)
C_BORDER = RGBColor(0xCB, 0xD5, 0xE1)
C_DARK = RGBColor(0x0F, 0x17, 0x2A)
C_MUTED = RGBColor(0x47, 0x55, 0x69)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)

FONT_HEAD = "Noto Sans"
FONT_BODY = "Noto Sans"
FONT_MONO = "DejaVu Sans Mono"

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)


def set_bg(slide, color: RGBColor = C_BG) -> None:
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_notes(slide, text: str) -> None:
    notes_slide = slide.notes_slide
    notes_slide.notes_text_frame.text = text.strip()


def add_header(slide, badge: str, title: str, subtitle: str, page_num: int) -> None:
    # Bar atas hijau tipis
    bar = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), SLIDE_W, Inches(0.1)
    )
    bar.fill.solid()
    bar.fill.fore_color.rgb = C_PRIMARY
    bar.line.fill.background()

    # Badge kategori di kanan atas
    b_shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(9.7), Inches(0.28), Inches(3.1), Inches(0.38)
    )
    b_shape.fill.solid()
    b_shape.fill.fore_color.rgb = C_PRIMARY_SOFT
    b_shape.line.color.rgb = C_PRIMARY_LIGHT
    b_shape.line.width = Pt(1)
    tf = b_shape.text_frame
    tf.word_wrap = False
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = badge
    r.font.name = FONT_HEAD
    r.font.size = Pt(11)
    r.font.bold = True
    r.font.color.rgb = C_PRIMARY

    # Judul utama slide
    tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.24), Inches(8.9), Inches(0.92))
    tf_t = tb.text_frame
    tf_t.word_wrap = True
    tf_t.margin_left = tf_t.margin_top = tf_t.margin_right = tf_t.margin_bottom = 0
    p1 = tf_t.paragraphs[0]
    r1 = p1.add_run()
    r1.text = title
    r1.font.name = FONT_HEAD
    r1.font.size = Pt(24)
    r1.font.bold = True
    r1.font.color.rgb = C_DARK

    p2 = tf_t.add_paragraph()
    p2.space_before = Pt(3)
    r2 = p2.add_run()
    r2.text = subtitle
    r2.font.name = FONT_BODY
    r2.font.size = Pt(13)
    r2.font.color.rgb = C_MUTED

    # Garis pemisah header
    line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.55), Inches(1.22), Inches(12.23), Inches(0.02)
    )
    line.fill.solid()
    line.fill.fore_color.rgb = C_BORDER
    line.line.fill.background()

    # Footer minimalis (bersih)
    ft = slide.shapes.add_textbox(Inches(0.55), Inches(7.12), Inches(9.0), Inches(0.28))
    p_f = ft.text_frame.paragraphs[0]
    r_f = p_f.add_run()
    r_f.text = "Stokku Desktop v1.0.5  |  Kelompok 4 Dasar Pemrograman 15.1C.30  |  UBSI"
    r_f.font.name = FONT_BODY
    r_f.font.size = Pt(10)
    r_f.font.color.rgb = C_MUTED

    pg = slide.shapes.add_textbox(Inches(11.8), Inches(7.12), Inches(0.98), Inches(0.28))
    p_p = pg.text_frame.paragraphs[0]
    p_p.alignment = PP_ALIGN.RIGHT
    r_p = p_p.add_run()
    r_p.text = f"{page_num} / 18"
    r_p.font.name = FONT_HEAD
    r_p.font.size = Pt(10)
    r_p.font.bold = True
    r_p.font.color.rgb = C_PRIMARY


def add_card(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    title: str = "",
    fill_color: RGBColor = C_CARD,
    border_color: RGBColor = C_BORDER,
    title_color: RGBColor = C_PRIMARY,
):
    card = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(left),
        Inches(top),
        Inches(width),
        Inches(height),
    )
    card.adjustments[0] = 0.03
    card.fill.solid()
    card.fill.fore_color.rgb = fill_color
    card.line.color.rgb = border_color
    card.line.width = Pt(1)

    if title:
        tb = slide.shapes.add_textbox(
            Inches(left + 0.22), Inches(top + 0.14), Inches(width - 0.44), Inches(0.38)
        )
        tb.text_frame.word_wrap = True
        tb.text_frame.margin_left = tb.text_frame.margin_top = 0
        p = tb.text_frame.paragraphs[0]
        r = p.add_run()
        r.text = title
        r.font.name = FONT_HEAD
        r.font.size = Pt(15)
        r.font.bold = True
        r.font.color.rgb = title_color
    return card


def add_bullets(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    items: list[tuple[str, str]],
    font_size: int = 13,
    space_after: int = 8,
) -> None:
    tb = slide.shapes.add_textbox(
        Inches(left), Inches(top), Inches(width), Inches(height)
    )
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    for idx, (lead, body) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.2
        if lead:
            r_b = p.add_run()
            r_b.text = f"• {lead}: "
            r_b.font.name = FONT_HEAD
            r_b.font.size = Pt(font_size)
            r_b.font.bold = True
            r_b.font.color.rgb = C_DARK
        else:
            r_b = p.add_run()
            r_b.text = "• "
            r_b.font.name = FONT_HEAD
            r_b.font.size = Pt(font_size)
            r_b.font.bold = True
            r_b.font.color.rgb = C_PRIMARY
        r_t = p.add_run()
        r_t.text = body
        r_t.font.name = FONT_BODY
        r_t.font.size = Pt(font_size)
        r_t.font.color.rgb = C_MUTED


def add_code_box(
    slide, left: float, top: float, width: float, height: float, code: str, title: str = ""
) -> None:
    box = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(left),
        Inches(top),
        Inches(width),
        Inches(height),
    )
    box.adjustments[0] = 0.03
    box.fill.solid()
    box.fill.fore_color.rgb = RGBColor(0x0F, 0x17, 0x2A)
    box.line.color.rgb = RGBColor(0x33, 0x41, 0x55)
    box.line.width = Pt(1)

    y_offset = 0.14
    if title:
        tt = slide.shapes.add_textbox(
            Inches(left + 0.2), Inches(top + 0.12), Inches(width - 0.4), Inches(0.28)
        )
        tt.text_frame.margin_left = tt.text_frame.margin_top = 0
        p = tt.text_frame.paragraphs[0]
        r = p.add_run()
        r.text = title
        r.font.name = FONT_HEAD
        r.font.size = Pt(11)
        r.font.bold = True
        r.font.color.rgb = RGBColor(0x86, 0xEF, 0xAC)
        y_offset = 0.42

    tb = slide.shapes.add_textbox(
        Inches(left + 0.2),
        Inches(top + y_offset),
        Inches(width - 0.4),
        Inches(height - y_offset - 0.12),
    )
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    for idx, line in enumerate(code.strip("\n").splitlines()):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.line_spacing = 1.15
        r = p.add_run()
        r.text = line
        r.font.name = FONT_MONO
        r.font.size = Pt(11)
        r.font.color.rgb = RGBColor(0xE2, 0xE8, 0xF0)


def add_picture_fit(
    slide, img_path: Path, left: float, top: float, max_w: float, max_h: float
) -> None:
    if not img_path.is_file():
        raise FileNotFoundError(f"Gambar tidak ditemukan: {img_path}")
    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = min(max_w / iw, max_h / ih)
    w = iw * ratio
    h = ih * ratio
    x = left + (max_w - w) / 2
    y = top + (max_h - h) / 2
    slide.shapes.add_picture(str(img_path), Inches(x), Inches(y), Inches(w), Inches(h))


def add_table(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    headers: list[str],
    rows: list[list[str]],
    col_widths: list[float] | None = None,
    font_size: int = 12,
) -> None:
    table_shape = slide.shapes.add_table(
        len(rows) + 1, len(headers), Inches(left), Inches(top), Inches(width), Inches(height)
    )
    tbl = table_shape.table
    if col_widths:
        for i, cw in enumerate(col_widths):
            tbl.columns[i].width = Inches(cw)

    for c_idx, h_text in enumerate(headers):
        cell = tbl.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_PRIMARY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER if c_idx > 0 else PP_ALIGN.LEFT
        r = p.add_run()
        r.text = h_text
        r.font.name = FONT_HEAD
        r.font.size = Pt(font_size)
        r.font.bold = True
        r.font.color.rgb = C_WHITE

    for r_idx, row in enumerate(rows, start=1):
        bg = C_CARD if r_idx % 2 == 1 else RGBColor(0xF1, 0xF5, 0xF9)
        for c_idx, val in enumerate(row):
            cell = tbl.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if c_idx > 0 and len(val) < 18 else PP_ALIGN.LEFT
            r = p.add_run()
            r.text = val
            r.font.name = FONT_BODY
            r.font.size = Pt(font_size - 1)
            r.font.color.rgb = C_DARK if c_idx == 0 else C_MUTED
            if c_idx == 0:
                r.font.bold = True


def build_deck() -> None:
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H
    blank = prs.slide_layouts[6]

    # ------------------------------------------------------------------
    # SLIDE 1: COVER & TIM PENGEMBANG
    # ------------------------------------------------------------------
    s1 = prs.slides.add_slide(blank)
    set_bg(s1, C_PRIMARY)

    # Panel kiri hijau tua dengan logo, panel kanan kartu putih tim
    add_picture_fit(s1, ASSETS / "logo_ubsi.png", 0.65, 0.5, 0.95, 0.95)
    add_picture_fit(s1, ASSETS / "logo_stokku.png", 1.75, 0.45, 1.05, 1.05)

    tb1 = s1.shapes.add_textbox(Inches(0.65), Inches(1.75), Inches(6.2), Inches(4.5))
    tf1 = tb1.text_frame
    tf1.word_wrap = True
    p = tf1.paragraphs[0]
    r = p.add_run()
    r.text = "PROYEK TUGAS AKHIR DASAR PEMROGRAMAN (894)"
    r.font.name = FONT_HEAD
    r.font.size = Pt(12)
    r.font.bold = True
    r.font.color.rgb = RGBColor(0x86, 0xEF, 0xAC)

    p2 = tf1.add_paragraph()
    p2.space_before = Pt(10)
    r2 = p2.add_run()
    r2.text = "STOKKU DESKTOP"
    r2.font.name = FONT_HEAD
    r2.font.size = Pt(42)
    r2.font.bold = True
    r2.font.color.rgb = C_WHITE

    p3 = tf1.add_paragraph()
    p3.space_before = Pt(6)
    r3 = p3.add_run()
    r3.text = "Sistem Manajemen Inventaris & Mutasi Stok UMKM\nBerbasis Python, Tkinter, SQLite3 WAL, dan Pandas (Offline-First)"
    r3.font.name = FONT_BODY
    r3.font.size = Pt(16)
    r3.font.color.rgb = RGBColor(0xE2, 0xE8, 0xF0)

    p4 = tf1.add_paragraph()
    p4.space_before = Pt(24)
    r4 = p4.add_run()
    r4.text = "Universitas Bina Sarana Informatika  |  Kelas 15.1C.30  |  Kelompok 4\nDosen Pengampu: Ali Mustopa, M.Kom (AOP)  |  Rilis v1.0.5"
    r4.font.name = FONT_BODY
    r4.font.size = Pt(13)
    r4.font.color.rgb = RGBColor(0xBB, 0xF7, 0xD0)

    # Kartu 3 Anggota Tim dengan Foto Asli di sisi kanan
    anggota = [
        (
            "Yuken Velino",
            "NIM: 15260767",
            "Backend, SQLite3 WAL & Keamanan PIN",
            ASSETS / "foto_yuken.jpg",
        ),
        (
            "Mahardika Athaillah",
            "NIM: 15260673",
            "Frontend GUI Tkinter & UI/UX Dialog",
            ASSETS / "foto_mahardika.jpg",
        ),
        (
            "Renkyna Aftania Nasution",
            "NIM: 15260847",
            "Laporan Pandas, Keuangan, CSV & Poster",
            ASSETS / "foto_renkyna.jpg",
        ),
    ]
    for i, (nama, nim, peran, foto) in enumerate(anggota):
        y = 0.65 + i * 2.15
        add_card(s1, 7.25, y, 5.45, 1.9, fill_color=C_CARD, border_color=C_PRIMARY_LIGHT)
        add_picture_fit(s1, foto, 7.45, y + 0.2, 1.25, 1.5)
        tb_m = s1.shapes.add_textbox(Inches(8.88), Inches(y + 0.25), Inches(3.65), Inches(1.4))
        tf_m = tb_m.text_frame
        tf_m.word_wrap = True
        pm1 = tf_m.paragraphs[0]
        rm1 = pm1.add_run()
        rm1.text = nama
        rm1.font.name = FONT_HEAD
        rm1.font.size = Pt(16)
        rm1.font.bold = True
        rm1.font.color.rgb = C_DARK

        pm2 = tf_m.add_paragraph()
        pm2.space_before = Pt(3)
        rm2 = pm2.add_run()
        rm2.text = nim
        rm2.font.name = FONT_MONO
        rm2.font.size = Pt(12)
        rm2.font.bold = True
        rm2.font.color.rgb = C_PRIMARY

        pm3 = tf_m.add_paragraph()
        pm3.space_before = Pt(6)
        rm3 = pm3.add_run()
        rm3.text = peran
        rm3.font.name = FONT_BODY
        rm3.font.size = Pt(12)
        rm3.font.color.rgb = C_MUTED

    add_notes(
        s1,
        "Pembicara: Yuken (Pembuka).\nPerkenalkan anggota tim & pembagian peran jelas: Backend (Yuken), Frontend UI/UX (Mahardika), Laporan & Poster (Renkyna).",
    )

    # ------------------------------------------------------------------
    # SLIDE 2: MASALAH UMKM & SOLUSI STOKKU DESKTOP
    # ------------------------------------------------------------------
    s2 = prs.slides.add_slide(blank)
    set_bg(s2)
    add_header(
        s2,
        "PEMBUKAAN",
        "Latar Belakang Masalah & Solusi",
        "Mengapa UMKM membutuhkan pencatatan inventaris luring yang terkontrol",
        2,
    )
    add_card(
        s2,
        0.55,
        1.48,
        5.9,
        5.35,
        "Masalah di Gudang UMKM",
        fill_color=C_ACCENT_SOFT,
        border_color=C_ACCENT,
        title_color=C_ACCENT,
    )
    add_bullets(
        s2,
        0.8,
        2.05,
        5.4,
        4.5,
        [
            ("Selisih Stok Fisik", "Pencatatan manual di buku/spreadsheet sering terlewat atau menyebabkan stok minus."),
            ("Kebocoran Harga Modal", "Karyawan gudang dapat melihat harga beli dan margin keuntungan pemilik."),
            ("Laporan Tidak Akurat", "Perubahan harga barang merusak perhitungan laba transaksi masa lalu."),
            ("Butuh Internet & Server", "Aplikasi kasir cloud sulit dijalankan di gudang dengan koneksi tidak stabil."),
        ],
        font_size=14,
        space_after=14,
    )

    add_card(
        s2,
        6.88,
        1.48,
        5.9,
        5.35,
        "Solusi Stokku Desktop v1.0.5",
        fill_color=C_PRIMARY_SOFT,
        border_color=C_PRIMARY_LIGHT,
        title_color=C_PRIMARY,
    )
    add_bullets(
        s2,
        7.13,
        2.05,
        5.4,
        4.5,
        [
            ("Proteksi Anti-Stok Minus", "Validasi 3 lapis menolak transaksi keluar melebihi sisa stok fisik."),
            ("Kontrol Akses Owner & Karyawan", "PIN ter-hash PBKDF2 memisahkan hak akses harga modal dan laporan."),
            ("Audit Trail & Snapshot Harga", "Histori mutasi dan HPP lama tetap utuh meski harga berubah atau produk dihapus."),
            ("100% Luring (Offline-First)", "Cukup 1 file SQLite3 WAL + executable siap pakai (Windows, macOS, Linux)."),
        ],
        font_size=14,
        space_after=14,
    )
    add_notes(
        s2,
        "Pembicara: Yuken.\nPoin fokus: Jelaskan batasan sistem (Non-Goals), yaitu fokus pada manajemen stok dan mutasi gudang, bukan mesin kasir POS atau cetak struk termal.",
    )

    # ------------------------------------------------------------------
    # SLIDE 3: ARSITEKTUR 3-LAYER
    # ------------------------------------------------------------------
    s3 = prs.slides.add_slide(blank)
    set_bg(s3)
    add_header(
        s3,
        "ARSITEKTUR",
        "Arsitektur Modular 3-Layer",
        "Pemisahan tegas antara tampilan (UI), logika bisnis (Service), dan penyimpanan (Database)",
        3,
    )
    layers = [
        (
            "1. Layer Antarmuka (app/ui/)",
            "Mahardika Athaillah",
            "main_window.py, dialogs.py, login_dialog.py, table_view.py, theme.py\nMenampilkan GUI Tkinter, tema Light/Dark, dan validasi input awal tanpa menulis query SQL.",
            C_CARD,
        ),
        (
            "2. Layer Layanan & Pelaporan (app/services/ & app/reports/)",
            "Yuken Velino & Renkyna A. N.",
            "stok_service.py, auth_service.py, validator.py, pandas_reporter.py\nPusat aturan bisnis, pengecekan izin RBAC, validasi ketat, agregasi Pandas, dan ekspor CSV.",
            C_PRIMARY_SOFT,
        ),
        (
            "3. Layer Basis Data & Utilitas (app/database/ & app/utils/)",
            "Yuken Velino",
            "db_manager.py, logger.py, paths.py\nKoneksi SQLite3 WAL, transaksi atomik commit/rollback, parameterized query, dan path permanen.",
            C_CARD,
        ),
    ]
    for i, (judul, pic, desc, bg) in enumerate(layers):
        y = 1.52 + i * 1.78
        add_card(s3, 0.55, y, 7.1, 1.55, judul, fill_color=bg)
        tb = s3.shapes.add_textbox(Inches(0.77), Inches(y + 0.52), Inches(6.65), Inches(0.95))
        tb.text_frame.word_wrap = True
        tb.text_frame.margin_left = tb.text_frame.margin_top = 0
        p = tb.text_frame.paragraphs[0]
        r1 = p.add_run()
        r1.text = f"PIC: {pic}  —  "
        r1.font.name = FONT_HEAD
        r1.font.size = Pt(11)
        r1.font.bold = True
        r1.font.color.rgb = C_PRIMARY
        r2 = p.add_run()
        r2.text = desc
        r2.font.name = FONT_BODY
        r2.font.size = Pt(11)
        r2.font.color.rgb = C_MUTED

    add_card(s3, 7.9, 1.52, 4.88, 5.1, "Aliran Dependensi Sistem")
    add_picture_fit(s3, ASSETS / "diagrams" / "01-arsitektur-sistem.png", 8.05, 2.02, 4.58, 4.4)
    add_notes(
        s3,
        "Pembicara: Yuken.\nPoin fokus: Pemisahan UI dari Service dan DB membuat aturan bisnis dan SQLite tetap dapat dipakai ulang jika tampilan diganti.",
    )

    # ------------------------------------------------------------------
    # SLIDE 4 (YUKEN 1): SQLITE3 WAL & 4 TABEL
    # ------------------------------------------------------------------
    s4 = prs.slides.add_slide(blank)
    set_bg(s4)
    add_header(
        s4,
        "BACKEND & DATABASE",
        "Basis Data SQLite3 Mode WAL & Skema 4 Tabel",
        "Penyimpanan lokal ringan tanpa server terpisah dengan integritas tipe data ketat",
        4,
    )
    add_card(s4, 0.55, 1.48, 6.2, 5.35, "Konfigurasi Koneksi (db_manager.py)")
    add_bullets(
        s4,
        0.8,
        2.02,
        5.7,
        2.5,
        [
            ("Offline-First", "Bawaan standar Python (sqlite3), cukup 1 file stok_gudang.db tanpa setup MySQL/XAMPP."),
            ("PRAGMA journal_mode = WAL", "Write-Ahead Logging: operasi baca dan tulis tidak saling memblokir."),
            ("PRAGMA foreign_keys = ON", "Relasi antar tabel diaktifkan di setiap koneksi dengan busy_timeout = 5000 ms."),
            ("Database Bersih (0 Dummy)", "Inisialisasi awal kosong (0 produk) agar pencatatan gudang bersih sejak hari pertama."),
        ],
        font_size=13,
        space_after=10,
    )
    add_code_box(
        s4,
        0.8,
        4.68,
        5.7,
        1.9,
        """conn = sqlite3.connect(self.db_path)
conn.row_factory = sqlite3.Row
conn.execute("PRAGMA busy_timeout = 5000")
conn.execute("PRAGMA foreign_keys = ON")
conn.execute("PRAGMA journal_mode = WAL")""",
        "app/database/db_manager.py:104-131",
    )

    add_card(s4, 7.0, 1.48, 5.78, 5.35, "Struktur 4 Tabel SQLite")
    add_table(
        s4,
        7.22,
        2.05,
        5.34,
        4.45,
        ["Tabel", "Fungsi & Batasan Kunci"],
        [
            ["barang", "Master produk. kode_barang UNIQUE NOT NULL; harga & stok INTEGER."],
            ["riwayat_transaksi", "Log mutasi. CHECK jenis ('MASUK'/'KELUAR'), CHECK jumlah > 0, snapshot harga."],
            ["pengaturan_akses", "Menyimpan role ('OWNER'/'KARYAWAN') dan pin_hash PBKDF2."],
            ["pengaturan_aplikasi", "Profil nama_gudang, nama_owner, dan penanda db_initialized."],
        ],
        col_widths=[1.85, 3.49],
        font_size=12,
    )
    add_notes(
        s4,
        "Pembicara: Yuken.\nPoin fokus: Alasan pemilihan SQLite3 mode WAL (ringan, tanpa server) serta peran batasan UNIQUE dan CHECK pada skema tabel.",
    )

    # ------------------------------------------------------------------
    # SLIDE 5 (YUKEN 2): AUDIT TRAIL ON DELETE SET NULL & SNAPSHOT HARGA
    # ------------------------------------------------------------------
    s5 = prs.slides.add_slide(blank)
    set_bg(s5)
    add_header(
        s5,
        "BACKEND & DATABASE",
        "Audit Trail ON DELETE SET NULL & Snapshot Harga",
        "Menjaga histori keuangan masa lalu tetap akurat meski harga diubah atau barang dihapus",
        5,
    )
    add_card(s5, 0.55, 1.48, 5.9, 5.35, "Mengapa Bukan ON DELETE CASCADE?")
    add_bullets(
        s5,
        0.8,
        2.05,
        5.4,
        4.5,
        [
            ("Jejak Audit Tidak Hilang", "Saat produk dihapus dari tabel barang, FOREIGN KEY barang_id diubah menjadi NULL (ON DELETE SET NULL)."),
            ("Data Historis Utuh", "Kolom kode_barang, nama_barang, jumlah, pelaku, dan tanggal tetap tersimpan di riwayat_transaksi."),
            ("Snapshot Harga Transaksi", "Setiap mutasi merekam harga_beli dan harga_jual SAAT kejadian berlangsung."),
            ("Migrasi Otomatis Skema Lama", "init_db() mengecek PRAGMA table_info dan memigrasikan DB lama secara otomatis tanpa kehilangan data."),
        ],
        font_size=13,
        space_after=12,
    )
    add_code_box(
        s5,
        6.72,
        1.48,
        6.06,
        2.55,
        """FOREIGN KEY (barang_id)
  REFERENCES barang (id) ON DELETE SET NULL

# Snapshot harga saat catat_mutasi():
harga_beli_snap = int(row["harga_beli"])
harga_jual_snap = int(row["harga_jual"])
conn.execute("INSERT INTO riwayat_transaksi (...) VALUES (?, ...)", ...)""",
        "app/database/db_manager.py:171 & 406-434",
    )
    add_card(
        s5,
        6.72,
        4.25,
        6.06,
        2.58,
        "Ilustrasi Dampak Akuntansi",
        fill_color=C_PRIMARY_SOFT,
        border_color=C_PRIMARY_LIGHT,
    )
    add_bullets(
        s5,
        6.95,
        4.78,
        5.6,
        1.9,
        [
            ("Kemarin", "Beras Pandan Wangi (Beli Rp 60.000, Jual Rp 72.000) keluar 2 sak -> HPP Rp 120.000, Margin Rp 24.000."),
            ("Hari Ini", "Owner menaikkan Harga Jual jadi Rp 80.000, atau menghapus produk tersebut."),
            ("Hasil Laporan", "Margin transaksi kemarin TETAP Rp 24.000; transaksi baru memakai harga Rp 80.000."),
        ],
        font_size=12,
        space_after=8,
    )
    add_notes(
        s5,
        "Pembicara: Yuken.\nPoin fokus: Snapshot harga dan ON DELETE SET NULL menjaga laporan laba serta histori lama tetap akurat saat harga berubah atau barang dihapus.",
    )

    # ------------------------------------------------------------------
    # SLIDE 6 (YUKEN 3): KEAMANAN PIN PBKDF2 & RBAC
    # ------------------------------------------------------------------
    s6 = prs.slides.add_slide(blank)
    set_bg(s6)
    add_header(
        s6,
        "KEAMANAN",
        "Autentikasi PIN PBKDF2-HMAC-SHA256 & RBAC",
        "Hashing satu arah dengan salt acak per peran dan pemisahan hak akses di backend",
        6,
    )
    add_card(s6, 0.55, 1.48, 5.75, 5.35, "Keamanan PIN & Anti Brute-Force")
    add_bullets(
        s6,
        0.8,
        2.05,
        5.25,
        2.9,
        [
            ("Hashing Satu Arah", "PIN tidak disimpan sebagai teks asli, melainkan hash PBKDF2-HMAC-SHA256 (200.000 iterasi + salt acak 16 byte)."),
            ("Perbandingan Aman", "Verifikasi memakai hmac.compare_digest untuk mencegah timing attack."),
            ("Rate Limiting Login", "Salah PIN 5 kali berturut-turut mengunci login peran tersebut selama 30 detik."),
            ("Tanpa Bocoran PIN", "Dialog login tidak menampilkan hint PIN default agar keamanan tetap terjaga."),
        ],
        font_size=13,
        space_after=10,
    )
    add_code_box(
        s6,
        0.8,
        5.05,
        5.25,
        1.55,
        """pbkdf2_sha256$200000$<salt_16_byte>$<digest>
# Salt acak per peran -> PIN sama pun hasil hash berbeda""",
        "Format Hash di tabel pengaturan_akses",
    )

    add_card(s6, 6.55, 1.48, 6.23, 5.35, "Matriks Hak Akses Backend (HAK_AKSES)")
    add_table(
        s6,
        6.78,
        2.05,
        5.77,
        4.45,
        ["Fitur / Izin", "Owner", "Karyawan"],
        [
            ["Catat Mutasi Masuk / Keluar / Sekaligus", "Ya", "Ya"],
            ["Lihat Stok Fisik, Status & Riwayat", "Ya", "Ya"],
            ["Lihat Harga Beli & Nilai Modal", "Ya", "Ditolak"],
            ["Tambah / Ubah / Hapus Produk & Impor CSV", "Ya", "Ditolak"],
            ["Laporan Pandas & Ekspor CSV", "Ya", "Ditolak"],
            ["Ubah Profil Gudang, Ubah PIN & Backup/Restore", "Ya", "Ditolak"],
        ],
        col_widths=[3.47, 1.15, 1.15],
        font_size=12,
    )
    add_notes(
        s6,
        "Pembicara: Yuken.\nPoin fokus: Perbedaan hash satu arah PBKDF2 vs enkripsi, serta penegakan izin RBAC di backend (PermissionError di auth_service.py).",
    )

    # ------------------------------------------------------------------
    # SLIDE 7 (YUKEN 4): ANTI STOK MINUS & MUTASI SEKALIGUS
    # ------------------------------------------------------------------
    s7 = prs.slides.add_slide(blank)
    set_bg(s7)
    add_header(
        s7,
        "LOGIKA BISNIS",
        "Proteksi Anti-Stok Minus 3 Lapis & Mutasi Sekaligus",
        "Menjamin transaksi atomik (commit/rollback) dan konsistensi All-or-Nothing",
        7,
    )
    add_card(s7, 0.55, 1.48, 5.9, 5.35, "Validasi Anti-Stok Minus 3 Lapis")
    add_bullets(
        s7,
        0.8,
        2.05,
        5.4,
        4.5,
        [
            ("Lapis 1 — UI Real-Time", "Dialog mutasi keluar menampilkan peringatan merah langsung saat kuantitas > sisa stok."),
            ("Lapis 2 — Service Layer", "StokService.transaksi_keluar() memanggil validasi_stok_keluar() sebelum menyentuh DB."),
            ("Lapis 3 — Database Atomik", "catat_mutasi() membaca stok_sebelum dari DB; jika kurang, raise ValueError + conn.rollback()."),
            ("Parameterized Query (?)", "Seluruh perintah SQL memakai placeholder ? sehingga aman dari SQL Injection."),
        ],
        font_size=13,
        space_after=12,
    )

    add_card(
        s7,
        6.72,
        1.48,
        6.06,
        5.35,
        "Mutasi Sekaligus: Prinsip All-or-Nothing",
        fill_color=C_PRIMARY_SOFT,
        border_color=C_PRIMARY_LIGHT,
    )
    add_bullets(
        s7,
        6.95,
        2.05,
        5.6,
        2.4,
        [
            ("Validasi Penuh di Memori", "Semua baris diperiksa terlebih dahulu sebelum satu pun UPDATE dijalankan."),
            ("Akumulasi per Barang", "akumulasi_keluar menjumlahkan permintaan keluar per barang_id agar tidak lolos ganda."),
            ("Gagal 1 = Batal Semua", "Jika barang ke-4 stoknya kurang, barang ke-1 s.d. ke-3 tidak terpotong sama sekali."),
        ],
        font_size=13,
        space_after=10,
    )
    add_code_box(
        s7,
        6.95,
        4.55,
        5.6,
        2.05,
        """# 1. Validasi seluruh item dulu di memori
for entri in daftar_item:
    total_diminta = akumulasi_keluar.get(barang_id, 0) + qty
    validasi_stok_keluar(stok_kini, total_diminta)
# 2. Baru eksekusi ke DB jika semua lolos
for barang_id, qty in item_valid:
    self.db.catat_mutasi(...)""",
        "app/services/stok_service.py:240-290",
    )
    add_notes(
        s7,
        "Pembicara: Yuken.\nPoin fokus: Mekanisme commit()/rollback() pada catat_mutasi dan validasi All-or-Nothing di transaksi_mutasi_massal.",
    )

    # ------------------------------------------------------------------
    # SLIDE 8 (YUKEN 5): VALIDATOR, LOGGER & PATH RESOLVER
    # ------------------------------------------------------------------
    s8 = prs.slides.add_slide(blank)
    set_bg(s8)
    add_header(
        s8,
        "KEANDALAN PRODUKSI",
        "Validasi Regex, Logging Berotasi & Path Binary",
        "Menjaga stabilitas input, pelacakan galat, dan persistensi data saat dibuild menjadi .exe",
        8,
    )
    add_card(s8, 0.55, 1.48, 3.9, 5.35, "1. Satpam Input (validator.py)")
    add_bullets(
        s8,
        0.75,
        2.05,
        3.5,
        4.5,
        [
            ("Regex Ribuan", "Menerima 10000, '10.000', '10,000' dan mengonversinya ke int."),
            ("Tolak Tipe Salah", "Menolak float ('10.5'), huruf ('10abc'), dan bool (True)."),
            ("Batas Aman", "MAX_HARGA = 1 triliun, MAX_STOK = 1 miliar unit."),
            ("ValidationError", "Eksepsi khusus untuk pesan error ramah di UI."),
        ],
        font_size=12,
        space_after=12,
    )

    add_card(s8, 4.72, 1.48, 3.9, 5.35, "2. Log Berotasi (logger.py)")
    add_bullets(
        s8,
        4.92,
        2.05,
        3.5,
        4.5,
        [
            ("Kotak Hitam", "Mencatat error dan aktivitas penting ke logs/stokku.log."),
            ("RotatingFileHandler", "Maksimal 1 MB per file dengan backupCount=3 (total maks ~4 MB)."),
            ("Otomatis Bersih", "Arsip log tertua otomatis terhapus agar disk tidak penuh."),
            ("Anti Duplikat", "Mencegah handler terpasang ganda saat dipanggil dari banyak modul."),
        ],
        font_size=12,
        space_after=12,
    )

    add_card(s8, 8.88, 1.48, 3.9, 5.35, "3. Path Binary (paths.py)")
    add_bullets(
        s8,
        9.08,
        2.05,
        3.5,
        4.5,
        [
            ("Deteksi sys.frozen", "Membedakan mode python3 main.py vs bundle PyInstaller (.exe)."),
            ("DB Permanen", "Windows/Linux: disimpan di sebelah file .exe; macOS: Application Support."),
            ("Bukan _MEIPASS", "Folder _MEIPASS hanya untuk aset sementara (ikon/logo), bukan database."),
            ("Data Aman", "Perubahan stok tetap tersimpan saat aplikasi ditutup dan dibuka ulang."),
        ],
        font_size=12,
        space_after=12,
    )
    add_notes(
        s8,
        "Pembicara: Yuken.\nPoin fokus: Penyimpanan DB permanen di luar _MEIPASS dan pembatasan ukuran log dengan RotatingFileHandler.",
    )

    # ------------------------------------------------------------------
    # SLIDE 9 (MAHARDIKA 1): TKINTER & DUAL-THEME
    # ------------------------------------------------------------------
    s9 = prs.slides.add_slide(blank)
    set_bg(s9)
    add_header(
        s9,
        "FRONTEND & UI/UX",
        "Antarmuka Tkinter & Dual-Theme Light/Dark",
        "Desktop native ringan tanpa runtime browser eksternal dengan kontras WCAG AA",
        9,
    )
    add_card(s9, 0.55, 1.48, 5.95, 3.65, "Mode Terang (Light) — Owner")
    add_picture_fit(s9, ASSETS / "gui_owner_light.png", 0.72, 1.95, 5.6, 3.05)

    add_card(s9, 6.83, 1.48, 5.95, 3.65, "Mode Gelap (Dark) — Owner")
    add_picture_fit(s9, ASSETS / "gui_owner_dark.png", 7.0, 1.95, 5.6, 3.05)

    add_card(s9, 0.55, 5.32, 12.23, 1.52, "Mengapa Tkinter + Sistem Desain (DESIGN.md)?")
    add_bullets(
        s9,
        0.78,
        5.82,
        11.8,
        0.95,
        [
            ("Ringan & Native", "Tkinter bawaan Python berjalan mulus di Windows, macOS, dan Linux tanpa membebani RAM seperti Electron/browser."),
            ("Dual-Theme Konsisten", "Seluruh warna kartu, tombol, dan baris tabel [KRITIS] dikelola terpusat di theme.py dengan kontras WCAG AA."),
        ],
        font_size=12,
        space_after=4,
    )
    add_notes(
        s9,
        "Pembicara: Mahardika.\nPoin fokus: Pemilihan Tkinter native ringan dan pergantian tema Light/Dark secara dinamis dari theme.py.",
    )

    # ------------------------------------------------------------------
    # SLIDE 10 (MAHARDIKA 2): TAMPILAN OWNER VS KARYAWAN
    # ------------------------------------------------------------------
    s10 = prs.slides.add_slide(blank)
    set_bg(s10)
    add_header(
        s10,
        "FRONTEND & UI/UX",
        "Isolasi Tampilan Owner vs Karyawan di GUI",
        "Menyembunyikan harga modal, laporan keuangan, dan aksi manajemen dari peran Karyawan",
        10,
    )
    add_card(s10, 0.55, 1.48, 5.95, 3.7, "Tampilan Owner (Akses Penuh)")
    add_picture_fit(s10, ASSETS / "gui_owner.png", 0.72, 1.95, 5.6, 3.1)

    add_card(s10, 6.83, 1.48, 5.95, 3.7, "Tampilan Karyawan (Operasional Gudang)")
    add_picture_fit(s10, ASSETS / "gui_karyawan.png", 7.0, 1.95, 5.6, 3.1)

    add_card(s10, 0.55, 5.35, 12.23, 1.48, "Perbedaan Elemen UI per Peran")
    add_bullets(
        s10,
        0.78,
        5.84,
        11.8,
        0.92,
        [
            ("Kartu KPI & Tabel", "Kartu Estimasi Nilai Modal menampilkan 'Terkunci (Owner)' dan kolom Harga Beli disembunyikan (kolom Status tetap utuh)."),
            ("Tombol & Sidebar", "Menu Laporan & Backup, Profil Gudang, Ubah PIN, serta tombol Tambah/Ubah/Hapus/Impor CSV otomatis disembunyikan."),
        ],
        font_size=12,
        space_after=4,
    )
    add_notes(
        s10,
        "Pembicara: Mahardika.\nPoin fokus: Elemen UI yang disembunyikan atau dikunci pada peran Karyawan (harga beli, nilai modal, dan menu manajemen).",
    )

    # ------------------------------------------------------------------
    # SLIDE 11 (MAHARDIKA 3): UX FORM & VALIDASI INLINE
    # ------------------------------------------------------------------
    s11 = prs.slides.add_slide(blank)
    set_bg(s11)
    add_header(
        s11,
        "FRONTEND & UI/UX",
        "UX Dialog Produk & Validasi Inline Real-Time",
        "Mencegah kesalahan ketik sebelum tombol simpan ditekan dan mempercepat input beruntun",
        11,
    )
    add_card(s11, 0.55, 1.48, 5.9, 5.35, "Perbaikan UX di Dialog Produk (dialogs.py)")
    add_bullets(
        s11,
        0.8,
        2.05,
        5.4,
        4.5,
        [
            ("Dropdown Kategori & Satuan", "Combobox terisi otomatis opsi umum (ATK, Sembako, Pcs, Rim, Dus) namun tetap bisa diketik bebas."),
            ("Auto-Format Pemisah Ribuan", "Mengetik '10000' di kolom Harga otomatis diformat menjadi '10.000' saat fokus berpindah."),
            ("Validasi Inline Real-Time", "Pesan error merah muncul langsung di dalam dialog jika ada simbol terlarang, huruf di angka, atau keluar > stok."),
            ("Simpan & Tambah Lagi", "Menyimpan produk lalu langsung mengosongkan form untuk input produk berikutnya (Ctrl+Enter)."),
        ],
        font_size=13,
        space_after=12,
    )

    add_card(s11, 6.72, 1.48, 6.06, 5.35, "Peringatan Hapus & Keamanan Dialog")
    add_bullets(
        s11,
        6.95,
        2.05,
        5.6,
        4.5,
        [
            ("Konfirmasi Hapus Berbasis Nilai", "Menampilkan sisa unit fisik dan nilai modal produk yang akan dihapus agar Owner tidak salah hapus aset bernilai besar."),
            ("Tanpa Hint PIN Default", "LoginDialog menghapus petunjuk PIN bawaan demi mencegah karyawan menebak PIN Owner."),
            ("Profil Gudang Dinamis", "Owner dapat mengganti nama gudang/toko dan nama pemilik yang langsung tampil di judul jendela, sidebar, dan header CSV."),
            ("Sorotan Baris Kritis", "Produk dengan stok <= min_stok ditandai warna merah lembut dan label [KRITIS] di Treeview."),
        ],
        font_size=13,
        space_after=12,
    )
    add_notes(
        s11,
        "Pembicara: Mahardika.\nPoin fokus: Validasi input angka real-time di dialog dan alur cepat Simpan & Tambah Lagi.",
    )

    # ------------------------------------------------------------------
    # SLIDE 12 (MAHARDIKA 4): MUTASI SEKALIGUS & PINTASAN KEYBOARD
    # ------------------------------------------------------------------
    s12 = prs.slides.add_slide(blank)
    set_bg(s12)
    add_header(
        s12,
        "FRONTEND & UI/UX",
        "Antarmuka Mutasi Sekaligus & Pintasan Keyboard",
        "Mempercepat transaksi banyak barang dalam satu aksi tanpa input satu per satu",
        12,
    )
    add_card(s12, 0.55, 1.48, 5.8, 5.35, "Dialog Mutasi Stok Sekaligus")
    add_bullets(
        s12,
        0.8,
        2.05,
        5.3,
        4.5,
        [
            ("Akses Langsung di Toolbar", "Tombol 'Mutasi Sekaligus' berada tepat di sebelah '- Barang Keluar' (atau tekan Ctrl+M)."),
            ("Pilih Mode Sekali Klik", "Radio button Barang Masuk atau Barang Keluar + kolom Keterangan untuk seluruh batch."),
            ("Isi Kolom Jumlah yang Berubah", "Daftar seluruh produk aktif tampil dalam tabel scrollable; barang yang tidak berubah cukup dikosongkan."),
            ("Simpan Semua (Ctrl+Enter)", "Langsung diproses atomik oleh transaksi_mutasi_massal()."),
        ],
        font_size=13,
        space_after=12,
    )

    add_card(s12, 6.62, 1.48, 6.16, 5.35, "Pintasan Keyboard di Jendela Utama")
    add_table(
        s12,
        6.85,
        2.05,
        5.7,
        4.45,
        ["Pintasan", "Aksi", "Hak Akses"],
        [
            ["Ctrl + N", "Tambah Produk Baru", "Owner"],
            ["Ctrl + E", "Ubah Produk Terpilih", "Owner"],
            ["Delete", "Hapus Produk Terpilih", "Owner"],
            ["Ctrl + I", "Catat Barang Masuk", "Owner & Karyawan"],
            ["Ctrl + O", "Catat Barang Keluar", "Owner & Karyawan"],
            ["Ctrl + M", "Buka Mutasi Sekaligus", "Owner & Karyawan"],
            ["Ctrl + F", "Fokus ke Kotak Pencarian", "Owner & Karyawan"],
        ],
        col_widths=[1.5, 2.5, 1.7],
        font_size=12,
    )
    add_notes(
        s12,
        "Pembicara: Mahardika.\nPoin fokus: Demonstrasi tombol Mutasi Sekaligus dan pintasan Ctrl+M untuk memproses banyak barang sekaligus.",
    )

    # ------------------------------------------------------------------
    # SLIDE 13 (MAHARDIKA 5): ALUR PENGGUNAAN END-TO-END
    # ------------------------------------------------------------------
    s13 = prs.slides.add_slide(blank)
    set_bg(s13)
    add_header(
        s13,
        "ALUR OPERASIONAL",
        "Alur Operasional Harian Aplikasi",
        "Dari inisialisasi gudang baru hingga pemantauan stok kritis dan riwayat mutasi",
        13,
    )
    steps = [
        ("1. Login PIN", "Pilih Owner atau Karyawan dan masukkan PIN."),
        ("2. Isi Master Produk", "Database mulai bersih (0 SKU). Tambah satuan, Simpan & Tambah Lagi, atau Impor CSV."),
        ("3. Mutasi Harian", "Catat Barang Masuk/Keluar tunggal atau Mutasi Sekaligus (Ctrl+M)."),
        ("4. Pantau Kritis", "Gunakan filter 'Stok Kritis Saja' dan pencarian cepat (Ctrl+F)."),
        ("5. Audit & Backup", "Owner mengecek Laporan Pandas, ekspor CSV, dan Backup DB."),
    ]
    for i, (judul, isi) in enumerate(steps):
        x = 0.55 + i * 2.48
        add_card(
            s13,
            x,
            1.65,
            2.32,
            2.5,
            judul,
            fill_color=C_PRIMARY_SOFT if i % 2 == 1 else C_CARD,
            border_color=C_PRIMARY_LIGHT if i % 2 == 1 else C_BORDER,
        )
        tb = s13.shapes.add_textbox(Inches(x + 0.16), Inches(2.22), Inches(2.0), Inches(1.7))
        tb.text_frame.word_wrap = True
        tb.text_frame.margin_left = tb.text_frame.margin_top = 0
        p = tb.text_frame.paragraphs[0]
        r = p.add_run()
        r.text = isi
        r.font.name = FONT_BODY
        r.font.size = Pt(12)
        r.font.color.rgb = C_MUTED

    add_card(s13, 0.55, 4.42, 12.23, 2.4, "Alur Keamanan & Sinkronisasi Layar")
    add_bullets(
        s13,
        0.8,
        4.95,
        11.75,
        1.7,
        [
            ("Ganti Akun Instan", "Tombol 'Ganti Akun' membuka kembali LoginDialog tanpa perlu menutup aplikasi; jika dibatalkan, sesi aktif tetap berjalan."),
            ("Sinkronisasi Otomatis", "Setiap selesai tambah/ubah/hapus/mutasi atau pulihkan backup, seluruh KPI, tabel stok, riwayat, dan laporan diperbarui serentak."),
        ],
        font_size=13,
        space_after=10,
    )
    add_notes(
        s13,
        "Pembicara: Mahardika (atau transisi ke Renkyna).\nCocok sebagai jembatan sebelum masuk ke bagian Laporan & Keuangan oleh Renkyna.",
    )

    # ------------------------------------------------------------------
    # SLIDE 14 (RENKYNA 1): LAPORAN KEUANGAN (ASET VS REALISASI)
    # ------------------------------------------------------------------
    s14 = prs.slides.add_slide(blank)
    set_bg(s14)
    add_header(
        s14,
        "LAPORAN & KEUANGAN",
        "Pemisahan Aset Sisa Stok vs Mutasi Keluar Tercatat",
        "Menghindari kerancuan akuntansi antara nilai persediaan gudang dan realisasi barang keluar",
        14,
    )
    add_card(
        s14,
        0.55,
        1.48,
        5.9,
        5.35,
        "1. Valuasi Aset Sisa Stok (Saat Ini)",
        fill_color=C_PRIMARY_SOFT,
        border_color=C_PRIMARY_LIGHT,
    )
    add_bullets(
        s14,
        0.8,
        2.05,
        5.4,
        2.4,
        [
            ("Modal Tersimpan", "Total dari (Stok saat ini x Harga Beli) seluruh SKU aktif."),
            ("Proyeksi Omzet", "Total dari (Stok saat ini x Harga Jual) jika seluruh sisa stok terjual."),
            ("Proyeksi Laba", "Selisih antara Proyeksi Omzet dan Modal Tersimpan."),
        ],
        font_size=13,
        space_after=12,
    )
    add_code_box(
        s14,
        0.8,
        4.65,
        5.4,
        1.9,
        """Nilai Modal    = stok * harga_beli
Estimasi Omzet = stok * harga_jual
Potensi Laba   = (harga_jual - harga_beli) * stok""",
        "pandas_reporter.py:152-156",
    )

    add_card(
        s14,
        6.88,
        1.48,
        5.9,
        5.35,
        "2. Realisasi Mutasi Keluar Tercatat (Histori)",
        fill_color=C_ACCENT_SOFT,
        border_color=C_ACCENT,
        title_color=C_ACCENT,
    )
    add_bullets(
        s14,
        7.13,
        2.05,
        5.4,
        2.4,
        [
            ("Berdasarkan Snapshot", "Dihitung dari baris jenis KELUAR di riwayat_transaksi memakai harga saat kejadian."),
            ("HPP & Nilai Jual Keluar", "HPP = jumlah x harga_beli_snap; Nilai Jual = jumlah x harga_jual_snap."),
            ("Margin Keluar Tercatat", "Selisih Nilai Jual Keluar dikurangi HPP Keluar."),
        ],
        font_size=13,
        space_after=12,
    )
    add_code_box(
        s14,
        7.13,
        4.65,
        5.4,
        1.9,
        """# Tidak ikut berubah saat harga master diubah!
nilai_keluar_modal = sum(r["jumlah"] * r["harga_beli"])
nilai_keluar_jual  = sum(r["jumlah"] * r["harga_jual"])
laba_keluar        = nilai_keluar_jual - nilai_keluar_modal""",
        "pandas_reporter.py:200-206",
    )
    add_notes(
        s14,
        "Pembicara: Renkyna.\nPoin fokus: Perbedaan Proyeksi Laba (potensi sisa stok) dan Margin Keluar (realisasi mutasi keluar tercatat).",
    )

    # ------------------------------------------------------------------
    # SLIDE 15 (RENKYNA 2): REKAP KATEGORI PANDAS GROUPBY + CARA HITUNG
    # ------------------------------------------------------------------
    s15 = prs.slides.add_slide(blank)
    set_bg(s15)
    add_header(
        s15,
        "LAPORAN & KEUANGAN",
        "Rekapitulasi Kategori Pandas groupby & Cara Hitung",
        "Diinput manual dari 0 produk (BRG01 sisa 8, BRG02 sisa 3, MIN01 sisa 5) sesuai tampilan aplikasi",
        15,
    )
    add_card(s15, 0.55, 1.48, 12.23, 2.72, "Keluaran Tabel Rekapitulasi di UI Laporan (Input Sendiri dari 0)")
    add_table(
        s15,
        0.78,
        1.98,
        11.77,
        2.0,
        [
            "Kategori",
            "Jumlah SKU",
            "Total Unit",
            "Total Nilai Modal",
            "Estimasi Omzet",
            "Potensi Laba",
            "Rata-rata Harga Beli",
        ],
        [
            ["Minuman", "1", "5", "Rp 100.000", "Rp 125.000", "Rp 25.000", "Rp 20.000"],
            ["Sembako", "2", "11", "Rp 525.000", "Rp 630.000", "Rp 105.000", "Rp 47.727"],
        ],
        col_widths=[1.4, 1.25, 1.25, 2.0, 1.9, 1.8, 2.17],
        font_size=12,
    )

    add_card(s15, 0.55, 4.4, 6.05, 2.45, "Cara Hitung Kategori Sembako (2 SKU, 11 Unit)")
    add_bullets(
        s15,
        0.78,
        4.92,
        5.6,
        1.85,
        [
            ("BRG01 (8 Sak)", "Modal = 8 x 60.000 = Rp 480.000  |  Omzet = 8 x 72.000 = Rp 576.000."),
            ("BRG02 (3 Botol)", "Modal = 3 x 15.000 = Rp 45.000  |  Omzet = 3 x 18.000 = Rp 54.000."),
            ("Total Sembako", "Modal = Rp 525.000 | Omzet = Rp 630.000 | Laba = 630.000 - 525.000 = Rp 105.000."),
        ],
        font_size=11,
        space_after=6,
    )

    add_card(s15, 6.8, 4.4, 5.98, 2.45, "Rata-rata Tertimbang & Total Gudang")
    add_bullets(
        s15,
        7.03,
        4.92,
        5.52,
        1.85,
        [
            ("Rata-rata Harga Beli Sembako", "Total Modal / Total Unit = Rp 525.000 / 11 = Rp 47.727."),
            ("Minuman (5 Dus)", "Modal 5 x 20.000 = Rp 100.000 | Omzet 5 x 25.000 = Rp 125.000 | Laba Rp 25.000."),
            ("Total Gudang", "16 unit | Modal Rp 625.000 | Omzet Rp 755.000 | Proyeksi Laba Rp 130.000."),
        ],
        font_size=11,
        space_after=6,
    )
    add_notes(
        s15,
        "Pembicara: Renkyna.\nPoin fokus: Perhitungan Rata-rata Harga Beli tertimbang per unit (Total Modal / Total Unit) agar mencerminkan bobot jumlah stok, serta penjumlahan dari data asli tiap produk.",
    )

    # ------------------------------------------------------------------
    # SLIDE 16 (RENKYNA 3): IMPOR & EKSPOR CSV AMAN
    # ------------------------------------------------------------------
    s16 = prs.slides.add_slide(blank)
    set_bg(s16)
    add_header(
        s16,
        "LAPORAN & CSV",
        "Impor CSV Massal & Ekspor CSV Aman (UTF-8 BOM)",
        "Mempercepat pengisian banyak produk sekaligus dan melindungi file ekspor saat dibuka di Excel",
        16,
    )
    add_card(s16, 0.55, 1.48, 5.9, 5.35, "Impor Produk Massal dari CSV")
    add_bullets(
        s16,
        0.8,
        2.05,
        5.4,
        4.5,
        [
            ("Template CSV Bawaan", "Owner dapat mengunduh template_impor_stokku.csv dengan format 8 kolom standar."),
            ("Cek Header Wajib", "Memastikan 7 kolom wajib tersedia sebelum memproses baris data."),
            ("Skip Baris Rusak/Duplikat", "Jika 1 baris salah format atau kodenya kembar, hanya baris itu yang dilewati dengan laporan nomor barisnya; baris valid lain tetap masuk."),
            ("Peringatan Harga Jual Rugi", "Memberi peringatan jika ada baris impor dengan harga_jual < harga_beli."),
        ],
        font_size=13,
        space_after=12,
    )

    add_card(s16, 6.88, 1.48, 5.9, 5.35, "Ekspor CSV Stok & Mutasi (Excel-Ready)")
    add_bullets(
        s16,
        7.13,
        2.05,
        5.4,
        2.6,
        [
            ("Encoding UTF-8 BOM", "Memakai utf-8-sig agar kolom langsung rapi saat dibuka di Microsoft Excel."),
            ("Metadata Profil Gudang", "3 baris teratas CSV memuat Nama Gudang, Pemilik (Owner), dan Tanggal Ekspor."),
            ("Kolom Nilai di CSV Mutasi", "Memuat 13 kolom lengkap termasuk Harga Beli, Harga Jual, Nilai Modal (HPP), dan Nilai Jual."),
        ],
        font_size=13,
        space_after=10,
    )
    add_code_box(
        s16,
        7.13,
        4.78,
        5.4,
        1.78,
        """# Anti CSV Formula Injection (_sanitasi_sel_csv):
if teks[0] in ("=", "+", "-", "@", "\\t", "\\r"):
    return f"'{teks}"  # '=SUM(...) aman sebagai teks""",
        "app/reports/pandas_reporter.py:94",
    )
    add_notes(
        s16,
        "Pembicara: Renkyna.\nPoin fokus: Proteksi _sanitasi_sel_csv anti formula injection dan penanganan baris bermasalah saat impor CSV.",
    )

    # ------------------------------------------------------------------
    # SLIDE 17 (RENKYNA 4): POSTER A4, BACKUP DB & PENGUJIAN
    # ------------------------------------------------------------------
    s17 = prs.slides.add_slide(blank)
    set_bg(s17)
    add_header(
        s17,
        "POSTER, BACKUP & QA",
        "Backup SQLite, Verifikasi Pengujian & Poster A4",
        "Cadangan basis data aman, 50 pengujian otomatis, QA GUI manual, dan poster cetak A4",
        17,
    )
    add_card(s17, 0.55, 1.48, 7.35, 2.5, "Backup & Restore SQLite WAL")
    add_bullets(
        s17,
        0.78,
        2.0,
        6.9,
        1.8,
        [
            ("API sqlite3.Connection.backup()", "Menyalin data sekaligus menggabungkan transaksi di file -wal, bukan copy file biasa yang rawan korup."),
            ("Validasi Restore Ketat", "Memeriksa keutuhan tabel wajib di file cadangan sebelum menimpa database aktif."),
        ],
        font_size=12,
        space_after=8,
    )

    add_card(s17, 0.55, 4.18, 7.35, 2.65, "Hasil Verifikasi Pengujian (100% Lulus)")
    add_bullets(
        s17,
        0.78,
        4.7,
        6.9,
        2.0,
        [
            ("43 Unit Test Backend & Laporan", "Dijalankan dengan -W error::ResourceWarning -> 0 kebocoran koneksi."),
            ("7 Skenario Logika Fase 1 (P7)", "Seluruh kasus uji UTS (TC-01 s.d. TC-07) lulus 100%."),
            ("Manual GUI QA & Smoke Test CI", "13 skenario manual GUI (xdotool) & smoke test binary Windows/macOS/Linux lulus."),
        ],
        font_size=12,
        space_after=8,
    )

    add_card(s17, 8.15, 1.48, 4.63, 5.35, "Poster Proyek A4 (Siap Cetak)")
    add_picture_fit(s17, POSTER_PNG, 8.32, 1.98, 4.29, 4.7)
    add_notes(
        s17,
        "Pembicara: Renkyna.\nJelaskan desain poster A4 (QR code aktif mengarah ke repo, tampilan dual-theme, pembagian tim) serta metode Backup/Restore dan pengujian.",
    )

    # ------------------------------------------------------------------
    # SLIDE 18: PENUTUP & RILIS MULTIPLATFORM
    # ------------------------------------------------------------------
    s18 = prs.slides.add_slide(blank)
    set_bg(s18, C_PRIMARY)

    add_picture_fit(s18, ASSETS / "logo_stokku.png", 0.75, 0.65, 1.1, 1.1)
    tb_end = s18.shapes.add_textbox(Inches(2.05), Inches(0.68), Inches(7.2), Inches(1.2))
    tf_e = tb_end.text_frame
    tf_e.word_wrap = True
    pe1 = tf_e.paragraphs[0]
    re1 = pe1.add_run()
    re1.text = "Terima Kasih"
    re1.font.name = FONT_HEAD
    re1.font.size = Pt(36)
    re1.font.bold = True
    re1.font.color.rgb = C_WHITE

    pe2 = tf_e.add_paragraph()
    re2 = pe2.add_run()
    re2.text = "Siap Didemokan & Sesi Tanya Jawab"
    re2.font.name = FONT_BODY
    re2.font.size = Pt(16)
    re2.font.color.rgb = RGBColor(0x86, 0xEF, 0xAC)

    add_card(s18, 0.75, 2.05, 7.6, 4.6, "Rilis Multiplatform v1.0.5 & Dokumentasi")
    add_bullets(
        s18,
        1.0,
        2.62,
        7.1,
        3.8,
        [
            ("Windows x64", "Stokku-Desktop-Windows-x64.exe (portable, tanpa instal Python)."),
            ("macOS Universal", "Stokku-Desktop-macOS.zip (aplikasi native .app)."),
            ("Linux x64", "Stokku-Desktop-Linux-x64 (executable siap jalan)."),
            ("Repositori GitHub", "github.com/Curzyori/Stokku-Desktop/releases"),
            ("Dokumentasi Lengkap", "Tersedia README, FITUR, ARSITEKTUR, PETA_KODE, MAKALAH & POSTER A4."),
        ],
        font_size=14,
        space_after=12,
    )

    add_card(s18, 8.65, 2.05, 3.93, 4.6, "Poster & QR Repositori")
    add_picture_fit(s18, POSTER_PNG, 8.85, 2.55, 3.53, 3.92)

    add_notes(
        s18,
        "Pembicara: Bersama (Yuken menutup presentasi dan mempersilakan dosen menguji aplikasi atau bertanya).",
    )

    prs.save(OUT_PPTX)
    print(f"Berhasil membuat: {OUT_PPTX} ({len(prs.slides)} slide)")


if __name__ == "__main__":
    build_deck()
