# Referensi Fitur Stokku Desktop

Dokumen ini merinci seluruh kapabilitas aplikasi **Stokku Desktop** yang telah diimplementasikan dan terverifikasi pada basis kode `app/`.

---

## 1. Manajemen Master Barang (CRUD)
- **Tambah & Ubah Produk** (`BarangFormDialog`):
  - **Kode Barang**: alfanumerik `2` sampai `20` karakter, otomatis diubah menjadi huruf kapital, dan dijamin unik secara *case-insensitive*. Saat mode ubah, kode dikunci (*readonly*) untuk menjaga konsistensi riwayat transaksi.
  - **Kategori & Satuan**: menggunakan dropdown `ttk.Combobox` berisi daftar kategori/satuan standar serta nilai kustom yang sudah pernah tersimpan di basis data.
  - **Harga Beli & Harga Jual**: mendukung pemisah ribuan otomatis saat mengetik (contoh: `10000` menjadi `10.000`), menolak karakter non-angka secara real-time, dengan batas maksimal `1.000.000.000.000`. Jika harga jual lebih kecil dari harga beli, aplikasi menampilkan dialog konfirmasi peringatan sebelum menyimpan.
  - **Stok Awal & Batas Minimum Stok**: hanya menerima bilangan bulat non-negatif (batas minimum stok minimal `1`, batas atas `1.000.000.000`).
- **Hapus Produk**: menghapus data produk beserta riwayat transaksinya (`ON DELETE CASCADE`) setelah konfirmasi pengguna.
- **Pencarian & Filter 1-Klik**: mencari produk berdasarkan kode atau nama secara langsung, serta menyaring produk berstatus **KRITIS** melalui tombol `Stok Kritis Saja`.

---

## 2. Transaksi Mutasi Stok & Proteksi Anti-Stok Minus
- **Barang Masuk (`+ Barang Masuk`)**: menambah stok fisik dan mencatat log transaksi `MASUK` beserta pelaku (`OWNER` atau `KARYAWAN`), timestamp, stok sebelum, stok sesudah, dan keterangan (maksimal `150` karakter).
- **Barang Keluar (`- Barang Keluar`)**:
  - Memeriksa jumlah keluar terhadap sisa stok fisik saat ini (`validasi_stok_keluar`).
  - Saat mengetik di `MutasiDialog`, apabila jumlah keluar melebihi sisa stok fisik, peringatan inline langsung tampil di bawah kolom input.
  - Transaksi keluar yang melebihi stok fisik ditolak secara mutlak di lapisan layanan maupun basis data (`Anti-Stok Minus`).

---

## 3. Deteksi Status Stok Kritis & Ringkasan Aset
- Setiap produk otomatis dievaluasi statusnya:
  - **KRITIS**: `stok <= min_stok` (ditandai warna merah pada baris tabel).
  - **AMAN**: `stok > min_stok`.
- Kartu ringkasan di bagian atas layar menampilkan:
  1. **Total Jenis Barang (SKU)**
  2. **Total Unit Fisik**
  3. **Perlu Restock (Kritis)**
  4. **Estimasi Nilai Modal** (khusus `OWNER`; terkunci untuk `KARYAWAN`).

---

## 4. Kontrol Akses Peran & Keamanan PIN
- **Pemisahan Peran (`OWNER` vs `KARYAWAN`)**:

| Fitur Sistem | Owner | Karyawan |
| :--- | :---: | :---: |
| Lihat daftar stok, cari, & filter kritis | Penuh | Penuh |
| Catat transaksi Barang Masuk & Keluar | Penuh | Penuh |
| Lihat riwayat mutasi & filter Masuk/Keluar | Penuh | Penuh |
| Lihat Harga Beli & Estimasi Nilai Modal | Ya | Terkunci |
| Tambah, Ubah, & Hapus Data Produk | Ya | Ditolak |
| Halaman Laporan Pandas & Ekspor CSV | Ya | Terkunci |
| Ubah Profil Gudang & Pemilik | Ya | Ditolak |
| Ubah PIN Akses | Ya | Ditolak |
| Backup & Restore Database SQLite | Ya | Ditolak |

- **Keamanan Autentikasi (`AuthService`)**:
  - PIN akses (`4` sampai `6` digit angka) disimpan sebagai hash **PBKDF2-HMAC-SHA256** (`120.000` iterasi dengan *salt* acak per peran).
  - *Rate limiting*: `5` kali salah memasukkan PIN mengunci login peran tersebut selama `30` detik.
  - Layar login tidak menampilkan petunjuk PIN bawaan agar kredensial Owner tetap aman.
  - Perubahan PIN melalui `UbahPinDialog` mewajibkan verifikasi PIN Owner saat ini dan menolak PIN baru yang sama dengan PIN lama.

---

## 5. Profil Gudang, Laporan Pandas & Ekspor CSV
- **Profil Gudang (`ProfilGudangDialog`)**: Owner dapat mengatur **Nama Gudang / Toko** dan **Nama Pemilik (Owner)** yang tersimpan permanen di SQLite dan langsung tampil pada judul jendela aplikasi, subjudul sidebar, ringkasan Laporan, serta header berkas CSV.
- **Analisis Tabular Pandas (`PandasReporter`)**:
  - Statistik deskriptif: Total Modal, Estimasi Omzet, Potensi Laba, produk stok terbanyak, dan produk stok tersedikit.
  - Rekapitulasi per kategori (`groupby`): jumlah SKU, total unit, dan nilai modal tiap kategori.
- **Ekspor CSV UTF-8 BOM (`utf-8-sig`)**:
  - Mengespor laporan master stok maupun riwayat mutasi (dengan filter `SEMUA`, `MASUK`, atau `KELUAR`).
  - Setiap berkas CSV menyertakan baris metadata `Nama Gudang`, `Pemilik (Owner)`, dan `Tanggal Ekspor` di bagian atas.
  - Seluruh sel teks dan metadata disanitasi terhadap *CSV Formula Injection* (`=`, `+`, `-`, `@`, tab, atau carriage return diawali tanda kutip tunggal `'`).

---

## 6. Persistensi Luring, Backup/Restore & Dual-Theme
- **Persistensi SQLite3 WAL**: penanda `db_initialized` memastikan data contoh awal hanya dibuat satu kali saat inisialisasi pertama, sehingga penghapusan seluruh produk tidak memicu kembalinya data contoh saat aplikasi dibuka ulang.
- **Backup & Restore**: Owner dapat mencadangkan basis data melalui SQLite Online Backup API dan memulihkannya dengan validasi skema tabel wajib.
- **Dual-Theme Light & Dark (WCAG AA)**: pengguna dapat berpindah antara Mode Terang dan Mode Gelap dengan 1 klik dari sidebar.
- **Validasi Input Inline**: seluruh dialog (`BarangFormDialog`, `MutasiDialog`, `ProfilGudangDialog`, `LoginDialog`, `UbahPinDialog`) menampilkan pesan error validasi inline berwarna merah, `invalidcommand` pada input terbatas, serta pemindahan fokus otomatis ke kolom yang bermasalah.
