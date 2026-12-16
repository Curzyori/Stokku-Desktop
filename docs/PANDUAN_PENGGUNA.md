# Panduan Pengguna Stokku Desktop

Panduan praktis pemasangan, penggunaan harian untuk Owner dan Karyawan, serta pemecahan masalah umum.

---

## 1. Prasyarat & Instalasi

### Prasyarat Sistem
- **Python 3.10+**
- **Tkinter** (biasanya sudah terpasang bersama Python di Windows/macOS; di beberapa distro Linux perlu dipasang terpisah).
- **Pandas** (opsional, diperlukan untuk tab Analisis Laporan & Ekspor CSV).

### Instalasi Tkinter di Linux (Jika Belum Ada)
- **Arch / CachyOS**: `sudo pacman -S tk`
- **Ubuntu / Debian**: `sudo apt install python3-tk`
- **Fedora**: `sudo dnf install python3-tkinter`

### Instalasi Dependensi & Menjalankan Aplikasi

```bash
git clone https://github.com/Curzyori/Stokku-Desktop.git
cd Stokku-Desktop
pip install -r requirements.txt
python3 main.py
```

---

## 2. Login Pertama Kali & Keamanan PIN

Saat aplikasi pertama kali dijalankan, sistem menyiapkan dua peran dengan PIN awal bawaan:
- **Owner (Akses Penuh)**: `1234`
- **Karyawan (Gudang)**: `0000`

> **Penting:** Untuk menjaga keamanan, layar login sengaja tidak menampilkan teks PIN bawaan. Segera ubah PIN bawaan Owner dan Karyawan setelah login pertama melalui tombol **Ubah PIN** di sidebar.

Jika PIN salah dimasukkan sebanyak `5` kali berturut-turut, akses login untuk peran tersebut akan terkunci sementara selama `30` detik.

---

## 3. Panduan Operasional Owner

1. **Mengatur Profil Gudang & Pemilik**:
   - Klik **Profil Gudang** pada sidebar kiri.
   - Isi **Nama Gudang / Toko** dan **Nama Pemilik (Owner)**, lalu klik **Simpan Profil**.
   - Perubahan langsung tampil di judul jendela, sidebar, ringkasan Laporan, dan baris header file CSV yang diekspor.
2. **Mengelola Data Produk**:
   - Klik **Tambah Produk** untuk mendaftarkan barang baru, atau pilih baris di tabel lalu klik **Ubah** / **Hapus**.
   - Gunakan kolom **Cari Kode/Nama** atau klik **Stok Kritis Saja** untuk memantau barang yang stoknya sudah mencapai batas minimum.
3. **Melihat Laporan & Ekspor CSV**:
   - Buka menu **Laporan & Backup** di sidebar.
   - Ringkasan modal, estimasi omzet, potensi laba, serta tabel rekap per kategori dihitung otomatis.
   - Klik **Ekspor CSV Stok** atau **Ekspor CSV Riwayat** untuk menyimpan laporan berformat UTF-8 BOM yang siap dibuka di Excel atau LibreOffice Calc.
4. **Backup & Restore Basis Data**:
   - Di menu **Laporan & Backup**, gunakan **Cadangkan Database (.db)** secara berkala ke media penyimpanan aman.
   - Gunakan **Pulihkan Database** untuk mengembalikan data dari berkas `.db` cadangan yang valid.

---

## 4. Panduan Operasional Karyawan

1. **Mencatat Barang Masuk (Restock)**:
   - Pilih produk pada tabel **Stok Barang**, klik **+ Barang Masuk**.
   - Masukkan kuantitas dan keterangan (misalnya `Pasokan Pemasok`), lalu tekan `Enter` atau klik **Simpan Transaksi**.
2. **Mencatat Barang Keluar (Penjualan)**:
   - Pilih produk pada tabel, klik **- Barang Keluar**.
   - Masukkan jumlah barang keluar. Jika jumlah melebihi sisa stok fisik, aplikasi langsung menampilkan peringatan dan menolak penyimpanan agar stok tidak pernah minus.
3. **Melihat Riwayat Mutasi**:
   - Buka menu **Riwayat Mutasi** dan gunakan filter **Semua**, **Barang Masuk**, atau **Barang Keluar**.

---

## 5. Pintasan Keyboard & Tema

- `Enter`: Mengirim form pada seluruh dialog (Login, Produk, Mutasi, Profil Gudang, Ubah PIN).
- `Escape`: Menutup dialog aktif tanpa menyimpan.
- `Ctrl + C` (di terminal): Menutup aplikasi dengan aman.
- **Mode Terang / Mode Gelap**: Klik tombol **Mode Gelap** / **Mode Terang** di sidebar kiri untuk mengganti tema secara instan.
