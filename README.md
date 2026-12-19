<div align="center">
  <img src="docs/assets/logo_stokku.png" alt="Logo Stokku Desktop" width="88" />
  <h1>Stokku Desktop</h1>
  <p>Aplikasi manajemen inventaris dan mutasi stok gudang UMKM berbasis Python, Tkinter, dan SQLite3 yang berjalan sepenuhnya luring (<em>offline-first</em>).</p>

  <p>
    <a href="https://github.com/Curzyori/Stokku-Desktop/releases/latest"><img src="https://img.shields.io/badge/Release-v1.0.5-14532D.svg" alt="Release v1.0.5" /></a>
    <a href="https://www.python.org/"><img src="https://img.shields.io/badge/Python-3.10%2B-14532D.svg" alt="Python 3.10+" /></a>
    <img src="https://img.shields.io/badge/Database-SQLite3%20WAL-14532D.svg" alt="SQLite3 WAL" />
    <img src="https://img.shields.io/badge/Tests-43%2F43%20Lulus-065F46.svg" alt="Tests 43/43 Lulus" />
    <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-C2410C.svg" alt="License MIT" /></a>
  </p>
</div>

---

## Pratinjau Antarmuka (Dual-Theme WCAG AA)

| Mode Terang (Light) | Mode Gelap (Dark) |
| :---: | :---: |
| <img src="docs/assets/gui_owner_light.png" alt="Stokku Desktop Mode Terang" width="440" /> | <img src="docs/assets/gui_owner_dark.png" alt="Stokku Desktop Mode Gelap" width="440" /> |

---

## Fitur Utama

- **Kontrol Akses Peran (`Owner` & `Karyawan`)**: Memisahkan akses penuh Owner (kelola produk, harga beli, nilai modal, laporan, profil gudang, ubah PIN, backup/restore) dari akses operasional Karyawan (lihat stok dan catat mutasi).
- **Keamanan Autentikasi PIN**: Hashing PIN **PBKDF2-HMAC-SHA256** (`200.000` iterasi) dengan penguncian sementara otomatis (`30` detik) setelah `5` kali percobaan salah.
- **Proteksi Anti-Stok Minus & Status Kritis**: Menolak transaksi barang keluar melebihi sisa stok fisik secara real-time dan menandai produk dengan stok di bawah batas minimum.
- **Mutasi Sekaligus (`Ctrl+M`) & Impor CSV**: Mendukung transaksi masuk/keluar banyak produk sekaligus (*all-or-nothing*), tombol cepat `Simpan & Tambah Lagi` (`Ctrl+Enter`), unduh template CSV, serta impor CSV massal dengan validasi ketat dan pesan error inline.
- **Snapshot Harga Mutasi & Laporan Pandas 7 Kolom**: Memisahkan **Aset Sisa Stok** dari **Mutasi Keluar Tercatat** (snapshot harga saat transaksi), rekap kategori 7 kolom (termasuk *Estimasi Omzet*, *Potensi Laba*, & *Rata-rata Harga Beli* tertimbang per unit), serta menjaga jejak audit (`ON DELETE SET NULL`) dan ekspor CSV UTF-8 BOM aman.
- **Persistensi Luring & Backup SQLite WAL**: Mulai bersih tanpa data dummy, tersimpan lokal permanen, dan mendukung cadangkan/pulihkan basis data langsung dari aplikasi.

---

## Mulai Cepat

### 1. Unduh Rilis Siap Pakai (Tanpa Instal Python)
Unduh executable terbaru untuk **Windows (`.exe`)**, **macOS (`.zip`)**, atau **Linux** di halaman [GitHub Releases](https://github.com/Curzyori/Stokku-Desktop/releases/latest).

### 2. Menjalankan dari Kode Sumber
- Prasyarat: **Python 3.10+**, **Tkinter** (`sudo pacman -S tk` di Arch/CachyOS, atau `sudo apt install python3-tk` di Ubuntu/Debian), dan **Pandas** (opsional untuk laporan).

```bash
git clone https://github.com/Curzyori/Stokku-Desktop.git
cd Stokku-Desktop
pip install -r requirements.txt
python3 main.py
```

### 3. Menjalankan Pengujian

```bash
# Suite pengujian backend & laporan (43 test, 0 ResourceWarning)
python3 -W error::ResourceWarning -m unittest discover -s tests -q

# Suite skenario logika Fase 1 (7 kasus uji)
python3 progress_p7/test_skenario.py
```

---

## Dokumentasi Lengkap

| Dokumen | Isi |
| :--- | :--- |
| [Referensi Fitur](docs/FITUR.md) | Rincian fitur CRUD, mutasi, matriks RBAC, keamanan PIN, profil gudang, dan ekspor CSV |
| [Arsitektur Sistem](docs/ARSITEKTUR.md) | Struktur direktori, aliran dependensi modul, skema SQLite3 WAL, dan desain keamanan |
| [Panduan Pengguna](docs/PANDUAN_PENGGUNA.md) | Panduan instalasi, login awal, alur kerja Owner dan Karyawan, serta pintasan keyboard |
| [Panduan Presentasi Tim](docs/CHEATSHEET_PRESENTASI_TIM.md) | Panduan tanya jawab teknis per peran tim (Backend, UI/UX, Laporan & Keuangan) |
| [Peta Kode & Nomor Baris](docs/PETA_KODE.md) | Indeks fitur, rumus keuangan, dan lokasi `file:baris` untuk verifikasi kode |
| [Slide Presentasi Final (PDF)](docs/presentasi/STOKKU_DESKTOP_FINAL_UAS.pdf) | Salindia presentasi UAS 18 halaman ([PPTX](docs/presentasi/STOKKU_DESKTOP_FINAL_UAS.pptx)) |
| [Panduan Desain UI/UX](DESIGN.md) | Token warna Light/Dark WCAG AA, tipografi, dan tata letak antarmuka |
| [Dokumentasi Akademik UBSI](docs/AKADEMIK_UBSI.md) | Profil tim Kelompok 4, pembagian peran, makalah, poster A4, dan slide presentasi |

---

## Tim Pengembang & Lisensi

Dikembangkan oleh **Kelompok 4 (UBSI 15.1C.30)**:
- **Yuken Velino** (`15260767`, [@Curzyori](https://github.com/Curzyori))
- **Mahardika Athaillah** (`15260673`, [@dikah4300](https://github.com/dikah4300))
- **Renkyna Aftania Nasution** (`15260847`, [@renkynatania-dotcom](https://github.com/renkynatania-dotcom))

Proyek ini dirilis di bawah [Lisensi MIT](LICENSE).
