<div align="center">
  <img src="docs/assets/logo_stokku.png" alt="Logo Stokku Desktop" width="88" />
  <h1>Stokku Desktop</h1>
  <p>Aplikasi manajemen inventaris dan mutasi stok gudang UMKM berbasis Python, Tkinter, dan SQLite3 yang berjalan sepenuhnya luring (<em>offline-first</em>).</p>

  <p>
    <a href="https://www.python.org/"><img src="https://img.shields.io/badge/Python-3.10%2B-14532D.svg" alt="Python 3.10+" /></a>
    <img src="https://img.shields.io/badge/Database-SQLite3%20WAL-14532D.svg" alt="SQLite3 WAL" />
    <img src="https://img.shields.io/badge/Tests-36%2F36%20Lulus-065F46.svg" alt="Tests 36/36 Lulus" />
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
- **Keamanan Autentikasi PIN**: Hashing PIN **PBKDF2-HMAC-SHA256** (`120.000` iterasi) dengan penguncian sementara otomatis (`30` detik) setelah `5` kali percobaan salah.
- **Proteksi Anti-Stok Minus & Status Kritis**: Menolak transaksi barang keluar melebihi sisa stok fisik secara real-time dan menandai produk dengan stok di bawah batas minimum.
- **Validasi Input Ketat & Pesan Error Inline**: Menolak karakter ilegal, angka desimal/pemisah rusak, maupun teks berlebih dengan umpan balik langsung di setiap formulir.
- **Laporan Pandas & Ekspor CSV Aman**: Statistik modal, estimasi omzet, rekap kategori, serta ekspor CSV UTF-8 BOM lengkap dengan identitas nama gudang, pemilik, dan sanitasi *CSV Formula Injection*.
- **Persistensi Luring & Backup SQLite WAL**: Data tersimpan lokal secara permanen dengan fitur cadangkan dan pulihkan basis data langsung dari aplikasi.

---

## Mulai Cepat

### 1. Prasyarat
- **Python 3.10+** dan **Tkinter** (`sudo pacman -S tk` di Arch/CachyOS, atau `sudo apt install python3-tk` di Ubuntu/Debian).
- **Pandas** (opsional untuk fitur analisis laporan dan ekspor CSV).

### 2. Instalasi & Menjalankan Aplikasi

```bash
git clone https://github.com/Curzyori/Stokku-Desktop.git
cd Stokku-Desktop
pip install -r requirements.txt
python3 main.py
```

### 3. Menjalankan Pengujian

```bash
# Suite pengujian backend & laporan (36 test, 0 ResourceWarning)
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
| [Panduan Desain UI/UX](DESIGN.md) | Token warna Light/Dark WCAG AA, tipografi, dan tata letak antarmuka |
| [Dokumentasi Akademik UBSI](docs/AKADEMIK_UBSI.md) | Profil tim Kelompok 4, pembagian peran, makalah, poster A4, dan slide presentasi |

---

## Tim Pengembang & Lisensi

Dikembangkan oleh **Kelompok 4 (UBSI 15.1C.30)**:
- **Yuken Velino** (`15260767`, [@Curzyori](https://github.com/Curzyori))
- **Mahardika Athaillah** (`15260673`, [@dikah4300](https://github.com/dikah4300))
- **Renkyna Aftania Nasution** (`15260847`, [@renkynatania-dotcom](https://github.com/renkynatania-dotcom))

Proyek ini dirilis di bawah [Lisensi MIT](LICENSE).
