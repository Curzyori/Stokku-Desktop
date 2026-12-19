"""
Pembuat otomatis docs/PETA_KODE.md (daftar "fitur X ada di baris berapa").
Jalankan dari folder utama proyek setiap kali kode berubah:  python docs/buat_peta_kode.py
Cara kerja: membaca semua komentar bertanda '# [TAG]' di kode, lalu mencatat
nomor baris KODE pertama setelah blok komentar itu (bukan baris komentarnya).
"""
import re
from pathlib import Path

FILES = ["main.py"] + sorted(
    str(p) for d in ("app", "progress_p7") for p in Path(d).rglob("*.py") if p.name != "__init__.py"
)
POLA_TAG = re.compile(r"^\s*# (\[[^\]]+\](?:\[[^\]]+\])*)\s*(.*)$")
POLA_PENTING = re.compile(r"^\s*# (RUMUS[^:]*:\s*\S.*|.*(?:ANTI-MINUS|PENJAGA ANTI).*)$")


def baris_kode_berikut(baris: list[str], i: int) -> int:
    """Nomor baris (mulai 1) kode pertama setelah baris ke-i yang bukan komentar/kosong."""
    for j in range(i, len(baris)):
        teks = baris[j].strip()
        if teks and not teks.startswith("#"):
            return j + 1
    return i + 1


entri, penting = [], []
for f in FILES:
    baris = Path(f).read_text(encoding="utf-8").split("\n")
    for i, line in enumerate(baris):
        if m := POLA_TAG.match(line):
            entri.append((f, baris_kode_berikut(baris, i), m.group(1), m.group(2).strip()))
        elif m := POLA_PENTING.match(line):
            penting.append((f, baris_kode_berikut(baris, i), m.group(1).strip()))

CEPAT = [
    ("Anti stok minus (barang keluar > stok ditolak)", r"ANTI.?STOK MINUS|ANTI-MINUS"),
    ("Rumus nilai modal / aset gudang", r"NILAI MODAL|Nilai Modal =|stok x harga.?beli"),
    ("Rumus omzet & laba", r"Omzet =|Laba =|Laba tercatat"),
    ("Status KRITIS / AMAN", r"\[STATUS\]"),
    ("Login, PIN & hak akses Owner/Karyawan", r"\[LOGIN/ROLE\]"),
    ("Transaksi barang masuk/keluar", r"\[MUTASI\]"),
    ("Database (tabel & SQL)", r"\[DATABASE\]"),
    ("Laporan pandas (P07)", r"\[LAPORAN\]"),
    ("Menu (CLI terminal & sidebar GUI)", r"\[MENU"),
    ("Pengujian otomatis 7 kasus", r"\[TEST\]"),
]
semua = [(f, no, f"{tag} {isi}") for f, no, tag, isi in entri] + penting

out = [
    "# Peta Kode Stokku Desktop",
    "",
    "Dibuat otomatis oleh `python docs/buat_peta_kode.py` dari komentar `# [TAG]` di dalam kode.",
    "Nomor baris menunjuk ke **baris kode** (def/rumus/if) tepat di bawah komentar penjelasnya.",
    "Kalau dosen bertanya \"di baris berapa?\", cari topiknya di sini lalu buka `file:baris`",
    "(VS Code: Ctrl+P lalu ketik `nama_file.py:baris`). Bisa juga Ctrl+Shift+F mencari tag, misal `[KEUANGAN]`.",
    "",
    "**Penting:** setiap kali kode diubah, jalankan ulang `python docs/buat_peta_kode.py`.",
    "",
    "## Arti tag",
    "",
    "| Tag | Artinya |",
    "| :--- | :--- |",
    "| `[KEUANGAN]` | Hitungan uang: nilai modal, omzet, laba, format Rupiah |",
    "| `[VALIDASI]` | Pemeriksaan input (anti stok minus, format angka, kode unik) |",
    "| `[MUTASI]` | Transaksi barang masuk / keluar dan riwayatnya |",
    "| `[STATUS]` | Penentuan status KRITIS / AMAN |",
    "| `[BARANG]` | Tambah, ubah, hapus data barang |",
    "| `[DATABASE]` | Perintah SQLite (tabel, simpan, baca) |",
    "| `[LAPORAN]` | Laporan pandas dan ekspor CSV |",
    "| `[LOGIN/ROLE]` | Login PIN dan hak akses Owner / Karyawan |",
    "| `[CSV]` `[BACKUP]` `[PROFIL]` | Impor/ekspor CSV, backup/restore DB, profil gudang |",
    "| `[UI]` `[UI-CLI]` `[TEMA]` `[TABEL]` `[MENU]` | Tampilan GUI desktop / terminal |",
    "| `[LOG]` `[UTIL]` `[TEST]` | Pencatatan error, utilitas, pengujian |",
    "| `[P0x-...]` / `[P10-...]` | Materi Pertemuan kuliah yang dipakai di bagian itu |",
    "",
    "## Cari cepat (pertanyaan yang sering muncul)",
    "",
]
for judul, pola in CEPAT:
    r = re.compile(pola, re.I)
    hit = sorted({(f, no) for f, no, teks in semua if r.search(teks)})
    out.append(f"- **{judul}**: " + ", ".join(f"`{f}:{no}`" for f, no in hit))

out += ["", "## Rumus & penjaga penting (baris kodenya langsung)", "", "| Lokasi | Penjelasan |", "| :--- | :--- |"]
out += [f"| `{f}:{no}` | {teks.replace('|', '/')} |" for f, no, teks in penting]

out += ["", "## Daftar lengkap per file"]
FASE = {"progress_p7": "Fase 1 (UTS, CLI terminal)", "app": "Fase 2 (UAS, desktop + SQLite)", "main.py": "Fase 2 (UAS, desktop + SQLite)"}
sekarang = None
for f, no, tag, isi in entri:
    if f != sekarang:
        sekarang = f
        out += ["", f"### `{f}` - {FASE[f.split('/')[0]]}", "", "| Baris | Tag | Keterangan |", "| ---: | :--- | :--- |"]
    out.append(f"| {no} | `{tag}` | {isi.replace('|', '/')} |")

Path("docs/PETA_KODE.md").write_text("\n".join(out) + "\n", encoding="utf-8")
print(f"docs/PETA_KODE.md dibuat: {len(entri)} bagian bertanda, {len(penting)} rumus/penjaga.")
