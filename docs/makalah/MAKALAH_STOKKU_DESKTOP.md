# MAKALAH TUGAS PROYEK DASAR PEMROGRAMAN (KODE: 894)

> **Status berkas: FINAL (Evaluasi UAS, Pertemuan 1 s.d. 16).**
> Mencakup implementasi lengkap Fase 1 (CLI in-memory dan analisis Pandas UTS) serta Fase 2 (basis data SQLite3 permanen, kontrol akses peran Owner dan Karyawan berbasis PIN, antarmuka desktop Tkinter, ekspor laporan CSV, dan poster A4).

---

## RANCANG BANGUN APLIKASI MANAJEMEN PERSEDIAAN GUDANG UMKM BERBASIS PYTHON (STOKKU DESKTOP)

---

**Diajukan untuk Memenuhi Penilaian Ujian Tengah Semester (UTS) dan Ujian Akhir Semester (UAS)**  
**Mata Kuliah: Dasar Pemrograman (894) - 4 SKS**  
**Program Studi: Teknik Informatika**  
**Fakultas Teknologi Informasi - Universitas Bina Sarana Informatika**

---

### Disusun Oleh: KELOMPOK 4 (KELAS 15.1C.30)

| No | NIM | Nama Mahasiswa | Peran & Tanggung Jawab |
| :---: | :---: | :--- | :--- |
| 1. | **15260767** | **YUKEN VELINO** | Project Lead, Backend, SQLite3, Validasi, Auth PIN & Test Suite |
| 2. | **15260673** | **MAHARDIKA ATHAILLAH** | Antarmuka Desktop Tkinter, CLI Display, Poster A4 & Presentasi |
| 3. | **15260847** | **RENKYNA AFTANIA NASUTION** | Modul Analisis & Ekspor Pandas serta Penyusunan Makalah Resmi |

**Dosen Pengampu:**  
**Ali Mustopa, M.Kom** (Kode Dosen: AOP)

**UNIVERSITAS BINA SARANA INFORMATIKA**  
**JAKARTA**  
**2026**

---

## KATA PENGANTAR

Puji syukur kami panatkan ke hadirat Tuhan Yang Maha Esa atas rahmat-Nya sehingga kami dapat menyelesaikan makalah tugas proyek mata kuliah **Dasar Pemrograman (Kode: 894)** berjudul **"Rancang Bangun Aplikasi Manajemen Persediaan Gudang UMKM Berbasis Python (Stokku Desktop)"**.

Makalah dan perangkat lunak ini disusun untuk memenuhi capaian pembelajaran silabus Dasar Pemrograman di Universitas Bina Sarana Informatika (UBSI) dari Pertemuan 1 hingga Pertemuan 16. Pada Fase 1 (UTS), aplikasi dibangun dalam bentuk antarmuka terminal (CLI) dengan penyimpanan memori dan analisis data Pandas. Pada Fase 2 (UAS), sistem ditingkatkan menjadi aplikasi desktop berbasis `tkinter` dan `ttk.Treeview`, penyimpanan permanen `sqlite3`, pemisahan hak akses peran **Owner** dan **Karyawan** berbasis PIN, serta ekspor laporan ke format CSV.

Dalam proses penyusunan makalah dan pengembangan aplikasi ini, kami menyampaikan terima kasih kepada:
1. Bapak **Ali Mustopa, M.Kom (AOP)** selaku Dosen Pengampu mata kuliah Dasar Pemrograman kelas 15.1C.30 yang telah membimbing dan mengarahkan pengerjaan proyek dari tahap perencanaan hingga evaluasi akhir.
2. Rekan-rekan mahasiswa kelas **15.1C.30 Program Studi Teknik Informatika UBSI** atas diskusi dan masukan selama perkuliahan.
3. Orang tua dan keluarga atas dukungan serta doa yang diberikan.

Kami menyadari makalah ini masih memiliki ruang perbaikan. Kritik dan saran dari Dosen Pengampu maupun pembaca sangat kami harapkan untuk pengembangan perangkat lunak pada proyek berikutnya.

Jakarta, 16 Desember 2026  
**Tim Penyusun (Kelompok 4)**

---

## DAFTAR ISI

- **HALAMAN JUDUL**
- **KATA PENGANTAR**
- **DAFTAR ISI**
- **BAB I: PENDAHULUAN**
  - 1.1 Latar Belakang Masalah
  - 1.2 Maksud dan Tujuan
  - 1.3 Ruang Lingkup dan Batasan Masalah
  - 1.4 Metode Pengembangan Perangkat Lunak
- **BAB II: PEMBAHASAN**
  - 2.1 Analisis Kebutuhan, Aturan Bisnis, dan Kontrol Akses Peran
  - 2.2 Perancangan Basis Data Relasional SQLite3 (Fase 2)
  - 2.3 Arsitektur Modular dan Desain Antarmuka Desktop Tkinter
  - 2.4 Pemetaan Implementasi Terhadap Silabus Perkuliahan UBSI (P01 - P16)
  - 2.5 Modul Analisis Tabular dan Ekspor CSV Berbasis Pandas
  - 2.6 Hasil Pengujian Sistem Menyeluruh (43 Kasus Uji)
- **BAB III: PENUTUP**
  - 3.1 Kesimpulan
  - 3.2 Saran Pengembangan
- **DAFTAR PUSTAKA**
- **LAMPIRAN**
  - Lampiran 1: Cuplikan Kode Inti Basis Data, Autentikasi PIN, dan Pelaporan Pandas
  - Lampiran 2: Ringkasan Hasil Eksekusi 43 Pengujian

---

## BAB I: PENDAHULUAN

### 1.1 Latar Belakang Masalah
Usaha Mikro, Kecil, dan Menengah (UMKM), seperti toko kelontong, kios alat tulis kantor (ATK), dan distributor skala rumahan, sebagian besar masih mengandalkan buku catatan fisik untuk merekam arus keluar-masuk barang. Pola pencatatan manual tersebut memunculkan empat kendala operasional:
1. **Ketiadaan Visibilitas Stok Riil:** Pemilik usaha harus menghitung fisik barang di rak (*stock opname*) hanya untuk mengetahui sisa stok saat itu.
2. **Keterlambatan Pemesanan Ulang:** Barang habis di rak baru disadari setelah pelanggan menanyakan barang tersebut, karena tidak ada penanda batas minimum stok aman.
3. **Selisih Stok Tidak Terlacak:** Barang rusak, kedaluwarsa, atau pemakaian internal toko sering terlewat dicatat, sehingga saldo persediaan tidak cocok dengan kondisi gudang.
4. **Ketidakpastian Nilai Modal Tertahan:** Pemilik usaha kesulitan menghitung total modal belanja yang masih tersimpan dalam bentuk barang tanpa menjumlahkan harga beli satu per satu.

Untuk menjawab keempat kendala tersebut, dikembangkan **Stokku Desktop**, aplikasi desktop manajemen persediaan dan pencatatan mutasi gudang berbasis Python. Aplikasi ini berjalan sepenuhnya luring (*offline-first*) tanpa server dan tanpa koneksi internet, menjaga agar stok tidak pernah bernilai negatif, membedakan hak akses antara pemilik usaha (*Owner*) dan staf gudang (*Karyawan*), serta menyimpan data secara permanen di komputer pengguna.

### 1.2 Maksud dan Tujuan
Maksud dan tujuan penyusunan makalah serta rancang bangun Stokku Desktop adalah:
1. **Memenuhi Capaian Akademik:** Mengimplementasikan seluruh materi silabus Dasar Pemrograman (Kode: 894) dari Pertemuan 1 sampai Pertemuan 16 untuk penilaian UTS dan UAS.
2. **Sentralisasi dan Persistensi Data:** Menyimpan data master barang, riwayat mutasi keluar-masuk, dan pengaturan akses secara permanen pada berkas basis data lokal `stok_gudang.db` (SQLite3).
3. **Proteksi Anti-Stok Minus:** Menolak transaksi pengeluaran barang secara otomatis jika kuantitas yang diminta melebihi sisa stok fisik di gudang (`stok >= 0`).
4. **Peringatan Stok Kritis Otomatis:** Menandai barang berstatus `[KRITIS]` dengan sorotan warna merah pada tabel saat `stok <= min_stok`.
5. **Pemisahan Peran Berbasis PIN:** Melindungi data sensitif toko (harga beli modal, total nilai aset gudang, ubah/hapus barang, serta laporan laba) agar hanya dapat diakses oleh **Owner**, sedangkan **Karyawan** fokus pada operasional pencatatan masuk/keluar barang.
6. **Analisis dan Ekspor Data Pandas:** Menyediakan ringkasan statistik deskriptif, rekapitulasi per kategori (`groupby`), dan ekspor laporan ke berkas CSV yang aman dari injeksi formula.

### 1.3 Ruang Lingkup dan Batasan Masalah
Ruang lingkup aplikasi ditetapkan sesuai batasan akademik semester 1 sebagai berikut:
1. **Fase 1 (UTS, Pertemuan 1 s.d. 8 | Folder `progress_p7/`):**
   - Antarmuka baris perintah (CLI) di terminal dengan 8 pilihan menu (`0` s.d. `7`).
   - Penyimpanan sementara di memori (*list of dictionaries* untuk barang dan *list of tuples* untuk log mutasi).
2. **Fase 2 (UAS, Pertemuan 9 s.d. 16 | Folder `app/`, `main.py`, dan `docs/poster/`):**
   - Antarmuka desktop grafis (GUI) menggunakan pustaka standar `tkinter` dan `ttk.Treeview`.
   - Basis data relasional lokal `sqlite3` (`stok_gudang.db`) dengan transaksi atomik `commit`/`rollback`.
   - Kontrol akses 2 peran tetap (`OWNER` dan `KARYAWAN`) dengan PIN 4 sampai 6 digit.
   - Poster proyek ukuran A4 siap cetak (PDF dan PNG) di `docs/poster/`.
3. **Batasan Sistem (*Non-Goals*):**
   - Tidak mencakup sistem kasir Point of Sale (POS), pembayaran nontunai, atau pencetakan struk termal.
   - Tidak memerlukan jaringan *client-server*, sinkronisasi *cloud*, maupun pemindai kode batang eksternal.

### 1.4 Metode Pengembangan Perangkat Lunak
Pengembangan Stokku Desktop menerapkan pendekatan modular (*modular development*) dengan pembagian berkas terisolasi untuk mencegah konflik penggabungan kode pada Git:
1. **Lapisan Basis Data (`app/database/db_manager.py`, PIC: Yuken Velino):** Koneksi SQLite3 WAL, pembuatan skema 4 tabel bersih tanpa data dummy bawaan (`db_initialized`), *backup*/*restore*, dan kueri berparameter.
2. **Lapisan Layanan & Validasi (`app/services/`, PIC: Yuken Velino):** Validasi input (`validator.py`), autentikasi PIN serta kontrol izin (`auth_service.py`), dan layanan mutasi stok (`stok_service.py`).
3. **Lapisan Pelaporan (`app/reports/pandas_reporter.py`, PIC: Renkyna Aftania Nasution):** Pengolahan DataFrame Pandas, agregasi kategori, statistik deskriptif, dan ekspor CSV.
4. **Lapisan Antarmuka & Poster (`app/ui/` dan `docs/poster/`, PIC: Mahardika Athaillah):** Dialog login PIN, tabel `ttk.Treeview`, dialog form tambah/ubah/mutasi, jendela utama, dan poster A4.
5. **Pengujian Otomatis (`tests/` dan `progress_p7/test_skenario.py`):** Verifikasi regresi menyeluruh sebanyak 43 pengujian terotomatisasi.

---

## BAB II: PEMBAHASAN

### 2.1 Analisis Kebutuhan, Aturan Bisnis, dan Kontrol Akses Peran
Sistem berjalan berdasarkan aturan bisnis utama berikut:
1. **Keunikan Kode Barang:** Setiap produk wajib memiliki kode alfanumerik unik yang dinormalisasi ke huruf kapital secara otomatis (`atk01` menjadi `ATK01`).
2. **Validasi Input Ketat:** Harga beli, harga jual, dan stok awal berupa bilangan bulat minimal 0; kuantitas transaksi masuk/keluar minimal 1; batas minimum stok minimal 1 (bawaan `5`). Masukan bukan angka ditolak melalui blok `try...except ValueError`.
3. **Proteksi Anti-Stok Minus:**
   $$\text{Validasi Mutasi Keluar} = \begin{cases} \text{Diterima}, & \text{jika } Q_{\text{keluar}} \le S_{\text{saat\_ini}} \\ \text{Ditolak (Batal)}, & \text{jika } Q_{\text{keluar}} > S_{\text{saat\_ini}} \end{cases}$$
4. **Perhitungan Nilai Modal & Status Stok:**
   $$\text{Total Nilai Modal Gudang} = \sum_{i=1}^{n} (\text{Stok}_i \times \text{Harga Beli}_i)$$
   $$\text{Status Stok} = \begin{cases} \text{[KRITIS]}, & \text{jika } \text{Stok} \le \text{min\_stok} \\ \text{[AMAN]}, & \text{jika } \text{Stok} > \text{min\_stok} \end{cases}$$
5. **Matriks Hak Akses Peran (Owner vs Karyawan):**

| Fitur Aplikasi | Karyawan (Gudang) | Owner (Pemilik) | Tujuan Pemisahan |
| :--- | :---: | :---: | :--- |
| Lihat daftar stok, status `[KRITIS]`, harga jual, dan cari barang | Diizinkan | Diizinkan | Kebutuhan operasional gudang |
| Transaksi barang masuk & keluar (anti-stok minus) | Diizinkan | Diizinkan | Pencatatan arus barang harian |
| Lihat riwayat mutasi (`SEMUA` / `MASUK` / `KELUAR`) | Baca saja | Baca saja | Transparansi catatan transaksi |
| Lihat kolom harga beli & kartu total nilai modal (Rp) | Terkunci | Diizinkan | Menjaga kerahasiaan modal & margin |
| Tambah, ubah, dan hapus data master barang | Terkunci | Diizinkan | Mencegah perubahan harga atau penghapusan |
| Tab Laporan Pandas, ekspor CSV, dan Ubah PIN | Terkunci | Diizinkan | Pelaporan keuangan & administrasi akses |

Setiap mutasi yang dilakukan turut merekam kolom `pelaku` (`OWNER` atau `KARYAWAN`) di riwayat transaksi sebagai jejak audit. Untuk keamanan autentikasi luring, PIN disimpan dalam bentuk hash `PBKDF2-HMAC-SHA256` (`200.000` iterasi dengan salt acak 16 byte per peran), diperiksa menggunakan `hmac.compare_digest`, serta dibatasi maksimal 5 kali salah berturut-turut sebelum terkunci sementara selama 30 detik.

### 2.2 Perancangan Basis Data Relasional SQLite3 (Fase 2)
Pada Fase 2, penyimpanan data dipindahkan dari memori ke berkas SQLite lokal `stok_gudang.db` yang dikelola oleh `DatabaseManager` dengan `PRAGMA foreign_keys = ON`. Skema basis data terdiri atas tiga tabel:

```sql
CREATE TABLE IF NOT EXISTS barang (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    kode_barang TEXT UNIQUE NOT NULL,
    nama_barang TEXT NOT NULL,
    kategori TEXT NOT NULL,
    satuan TEXT NOT NULL,
    harga_beli INTEGER NOT NULL DEFAULT 0,
    harga_jual INTEGER NOT NULL DEFAULT 0,
    stok INTEGER NOT NULL DEFAULT 0,
    min_stok INTEGER NOT NULL DEFAULT 5,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS riwayat_transaksi (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    barang_id INTEGER NOT NULL,
    kode_barang TEXT NOT NULL,
    nama_barang TEXT NOT NULL,
    jenis_transaksi TEXT NOT NULL CHECK(jenis_transaksi IN ('MASUK', 'KELUAR')),
    jumlah INTEGER NOT NULL CHECK(jumlah > 0),
    stok_sebelum INTEGER NOT NULL,
    stok_sesudah INTEGER NOT NULL,
    pelaku TEXT NOT NULL CHECK(pelaku IN ('OWNER', 'KARYAWAN')),
    keterangan TEXT,
    tanggal TEXT NOT NULL,
    FOREIGN KEY (barang_id) REFERENCES barang (id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS pengaturan_akses (
    role TEXT PRIMARY KEY CHECK(role IN ('OWNER', 'KARYAWAN')),
    pin_hash TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS pengaturan_aplikasi (
    kunci TEXT PRIMARY KEY,
    nilai TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
```

Saat `init_db()` dipanggil pertama kali, sistem otomatis membuat keempat tabel tersebut dalam mode WAL (`PRAGMA journal_mode = WAL`), mengisi PIN bawaan awal dalam bentuk hash PBKDF2, mengisi profil gudang bawaan (`nama_gudang` dan `nama_owner`), serta mengisi 3 data produk awal (`ATK01`, `ATK02`, `KRT01`) hanya apabila penanda `db_initialized` belum tercatat dan tabel `barang` masih kosong. Dengan penanda `db_initialized`, penghapusan seluruh produk oleh pengguna tidak memicu kembalinya data dummy saat aplikasi dibuka ulang. Seluruh koneksi ditutup secara deterministik lewat *context manager* `_buka_koneksi()` sehingga bebas kebocoran resource (`0` `ResourceWarning`), seluruh mutasi stok dibungkus transaksi `commit()`/`rollback()`, dan Owner dapat mencadangkan maupun memulihkan basis data via SQLite Online Backup API.

### 2.3 Arsitektur Modular dan Desain Antarmuka Desktop Tkinter
Titik masuk aplikasi desktop berada di `main.py`, yang memanggil kelas `StokkuApp` di `app/ui/main_window.py`. Arsitektur antarmuka mengacu pada spesifikasi `DESIGN.md` (Dual-Theme Light & Dark WCAG AA) dan dibagi menjadi lima komponen:
1. **`app/ui/theme.py`:** Mendefinisikan token warna Light & Dark Mode terverifikasi WCAG AA, styling `ttk`, serta pemuat ikon logo Stokku.
2. **`app/ui/login_dialog.py`:** Memuat `LoginDialog` (pilihan peran `OWNER`/`KARYAWAN`, input PIN bertopeng `•` tanpa menampilkan petunjuk PIN bawaan, `invalidcommand` real-time, serta *shortcut* `Enter` dan `Escape`) dan `UbahPinDialog` khusus `Owner` dengan pesan error inline.
3. **`app/ui/table_view.py`:** Memuat `StokTableView` (kolom adaptif 9 kolom untuk `Owner` dan 8 kolom tanpa `harga_beli` untuk `Karyawan`, serta sorotan baris merah untuk status `[KRITIS]`) dan `RiwayatTableView` (tanda `+`/`-`, kolom `Pelaku`, serta warna pembeda `MASUK`/`KELUAR`).
4. **`app/ui/dialogs.py`:** Memuat `BarangFormDialog` (mode Tambah dan Ubah dengan dropdown `ttk.Combobox`, pemisah ribuan otomatis, konfirmasi peringatan saat harga jual lebih rendah dari harga beli), `MutasiDialog` (Barang Masuk dan Barang Keluar dengan peringatan real-time `Anti-Stok Minus`), serta `ProfilGudangDialog` untuk mengubah nama gudang dan nama pemilik; seluruhnya dilengkapi pesan error validasi inline serta pemindahan fokus otomatis.
5. **`app/ui/main_window.py`:** Menyajikan sidebar navigasi 1-klik (`Stok Barang`, `Riwayat Mutasi`, `Laporan & Backup` khusus Owner), tombol pindah tema Terang/Gelap, tombol **Profil Gudang**, **Ubah PIN**, **Ganti Akun**, 4 kartu ringkasan di bagian atas, pencarian langsung, dan *empty state* saat data kosong.

![Tampilan Antarmuka Owner Stokku Desktop](../assets/gui_owner.png)

![Tampilan Antarmuka Karyawan Stokku Desktop](../assets/gui_karyawan.png)

Selain aplikasi desktop, kelompok juga menyusun poster proyek ukuran A4 siap cetak sebagai ringkasan visual sistem:

![Poster Proyek A4 Stokku Desktop](../poster/POSTER_STOKKU_DESKTOP_A4.png)

### 2.4 Pemetaan Implementasi Terhadap Silabus Perkuliahan UBSI
Seluruh materi Dasar Pemrograman dari Pertemuan 1 hingga Pertemuan 16 diterapkan secara bertahap pada kode program:

| Pertemuan | Materi Perkuliahan UBSI | Penerapan Konkret pada Stokku Desktop | Lokasi Berkas |
| :---: | :--- | :--- | :--- |
| **P01** | Pengenalan Python & Lingkungan Kerja | Struktur paket rapi, PEP 8, dan docstring per fungsi/kelas. | Seluruh berkas `.py` |
| **P02** | Variabel dan Tipe Data | Tipe `str`, `int`, `bool`, `dict` untuk representasi produk dan ringkasan. | `data_store.py`, `db_manager.py` |
| **P03** | String, Operator, dan Format Angka | Normalisasi `.strip().upper()`, format Rupiah, operator `+=` dan `-=`. | `validasi.py`, `table_view.py` |
| **P04** | Percabangan (`if...elif...else`) | Proteksi anti-stok minus, deteksi `[KRITIS]`, kontrol izin peran. | `validator.py`, `auth_service.py` |
| **P05** | Perulangan (`while` dan `for`) | Menu CLI `while True`, iterasi pencetakan tabel & hitung nilai modal. | `main_p7.py`, `stok_service.py` |
| **P06** | List dan Tuple | Koleksi `list[dict]` produk dan `list[tuple]` log mutasi pada Fase 1. | `data_store.py`, `engine_stok.py` |
| **P07** | Matriks dan Analisis Data Pandas | `DataFrame` 12 kolom, `groupby` kategori, `idxmax`, `idxmin`, filter boolean. | `laporan_pandas.py`, `pandas_reporter.py` |
| **P08** | Evaluasi UTS | Demonstrasi CLI Fase 1 dan eksekusi TC-01 s.d. TC-07. | `progress_p7/` |
| **P09** | Fungsi Modular (`def` & `return`) | Pemisahan fungsi independen dengan parameter bawaan (`min_stok=5`) tanpa state global. | `app/services/*.py` |
| **P10** | Multi-Modul, Eksepsi & SQLite3 | Penanganan `try...except ValueError`, `ValidationError`, `sqlite3.IntegrityError`, dan `stok_gudang.db`. | `db_manager.py`, `validator.py` |
| **P11 - P12** | Antarmuka Desktop Tkinter & Ekspor | `ttk.Treeview`, dialog modal, kartu ringkasan, login PIN, dan ekspor CSV Pandas. | `app/ui/*.py`, `pandas_reporter.py` |
| **P13 - P16** | Laporan, Poster, Slide & Demo UAS | Finalisasi makalah resmi UBSI, poster A4 siap cetak, presentasi, dan demo sistem. | `docs/makalah/`, `docs/poster/`, `docs/presentasi/` |

### 2.5 Modul Analisis Tabular dan Ekspor CSV Berbasis Pandas
Pada Fase 1 (`progress_p7/laporan_pandas.py`) dan Fase 2 (`app/reports/pandas_reporter.py`), modul pelaporan Pandas disusun untuk mengolah data persediaan menjadi informasi manajerial bagi **Owner**:
1. **DataFrame Master Barang (12 Kolom):** Menghitung kolom turunan `Nilai Modal`, `Estimasi Omzet`, `Potensi Laba`, dan `Status`.
2. **Rekapitulasi per Kategori (`groupby`):** Mengagregasi jumlah SKU (`count`), total unit (`sum`), total modal (`sum`), dan rata-rata harga beli (`mean`).
3. **Statistik Deskriptif:** Menghitung total modal, estimasi omzet, potensi laba, jumlah produk kritis, serta melacak produk dengan stok terbanyak (`idxmax`) dan tersedikit (`idxmin`).
4. **Ekspor CSV Aman dengan Metadata Gudang:** Mengekspor tabel barang maupun riwayat mutasi (termasuk kolom `Pelaku`) ke berkas CSV UTF-8 BOM yang diawali baris metadata `Nama Gudang`, `Pemilik (Owner)`, dan `Tanggal Ekspor`. Sebelum ditulis ke CSV, setiap sel teks dan metadata disanitasi (`_sanitasi_sel_csv`) dengan awalan tanda kutip tunggal `'` jika diawali `=`, `+`, `-`, `@`, tab, atau carriage return untuk mencegah *CSV formula injection* di aplikasi spreadsheet.

### 2.6 Hasil Pengujian Sistem Menyeluruh (43 Kasus Uji)
Pengujian sistem dijalankan secara otomatis pada dua lapisan (Fase 1 CLI dan Fase 2 Desktop/SQLite/Pandas) dengan hasil **43 dari 43 pengujian lulus (100%)** dan **0 `ResourceWarning`**:

| Suite Pengujian | Berkas Pengujian | Jumlah | Hasil | Cakupan Utama |
| :--- | :--- | :---: | :---: | :--- |
| Skenario CLI (Fase 1) | `progress_p7/test_skenario.py` | 7 | **7 lulus** | TC-01 s.d. TC-07 (saldo awal, kode duplikat, masuk/keluar, anti-minus, kritis, modal) |
| Unit Test Tampilan CLI | `tests/test_display_cli.py` | 9 | **9 lulus** | Format Rupiah, status stok, banner, tabel barang kosong/berisi, tabel riwayat |
| Unit Test Pandas CLI | `tests/test_laporan_pandas.py` | 6 | **6 lulus** | DataFrame barang/mutasi, filter jenis, rekap kategori, statistik deskriptif |
| Unit Test Backend & PIN (Fase 2) | `tests/test_suite.py` | 14 | **14 lulus** | Skema 4 tabel SQLite, backup/restore, logger, PBKDF2 & rate limit PIN, `db_initialized`, profil gudang, validasi angka & teks ketat |
| Unit Test Pandas Reporter (Fase 2) | `tests/test_pandas_reporter.py` | 7 | **7 lulus** | DataFrame 12 & 9 kolom, rekap `groupby`, ekspor CSV + metadata gudang, blokir Karyawan, sanitasi formula CSV |
| **Total Keseluruhan** | | **43** | **43 lulus** | **Seluruh kasus uji lulus tanpa error dan tanpa kebocoran koneksi** |

---

## BAB III: PENUTUP

### 3.1 Kesimpulan
1. Aplikasi **Stokku Desktop** berhasil dibangun secara bertahap mengikuti silabus Dasar Pemrograman UBSI dari Pertemuan 1 hingga Pertemuan 16, mulai dari purwarupa CLI in-memory (Fase 1) hingga aplikasi desktop GUI Tkinter Dual-Theme (Light & Dark WCAG AA) dengan basis data SQLite3 WAL permanen (Fase 2).
2. Aturan bisnis inti berjalan konsisten pada kedua fase: kode barang unik alfanumerik, penolakan mutasi keluar melebihi sisa stok fisik (*anti-stok minus*), deteksi otomatis status `[KRITIS]`, serta perhitungan total nilai modal gudang.
3. Penambahan sistem kontrol akses dua peran (**Owner** dan **Karyawan**) berbasis PIN (`PBKDF2-HMAC-SHA256` dengan batas 5 kali percobaan), profil gudang yang sinkron hingga ke ekspor CSV, serta validasi input inline melindungi integritas data tanpa menghambat operasional gudang harian.
4. Seluruh 43 kasus uji otomatis (7 skenario Fase 1 dan 36 unit test Fase 1 & 2) lulus 100% tanpa galat dan tanpa `ResourceWarning`, serta dilengkapi poster proyek ukuran A4 siap cetak dengan QR Code repositori GitHub.

### 3.2 Saran Pengembangan
1. Menambahkan sinkronisasi cadangan otomatis ke penyimpanan *cloud* opsional bagi UMKM yang mengoperasikan lebih dari satu cabang toko.
2. Menambahkan dukungan ekspor laporan langsung ke format Excel (`.xlsx`) atau PDF terformat bagi UMKM yang membutuhkan arsip cetak bulanan.
3. Mengintegrasikan dukungan pembaca *barcode scanner* USB (yang bekerja sebagai input keyboard) pada kolom pencarian kode barang untuk mempercepat transaksi di gudang.

---

## DAFTAR PUSTAKA

1. Mustopa, Ali. (2026). *Modul Pembelajaran Praktikum Dasar Pemrograman (Python)*. Jakarta: Program Studi Teknik Informatika, Universitas Bina Sarana Informatika.
2. McKinney, Wes. (2022). *Python for Data Analysis: Data Wrangling with pandas, NumPy, and Jupyter (3rd ed.)*. Sebastopol, CA: O'Reilly Media.
3. Python Software Foundation. (2026). *Python Standard Library Documentation (sqlite3, tkinter, hashlib, unittest)*. Diakses dari https://docs.python.org/3/
4. Hipp, D. Richard. (2026). *SQLite Documentation: Appropriate Uses For SQLite & Transactions*. Diakses dari https://www.sqlite.org/docs.html
5. Sweigart, Al. (2019). *Automate the Boring Stuff with Python: Practical Programming for Total Beginners (2nd ed.)*. San Francisco: No Starch Press.

---

## LAMPIRAN

### Lampiran 1: Cuplikan Kode Inti Fase 2

#### A. Transaksi Mutasi Anti-Stok Minus (`app/database/db_manager.py`)
```python
stok_sebelum = int(row["stok"])
if jenis_bersih == "KELUAR":
    if kuantitas > stok_sebelum:
        raise ValueError(
            f"Stok tidak mencukupi. Sisa stok fisik saat ini: "
            f"{stok_sebelum} {row['satuan']}."
        )
    stok_sesudah = stok_sebelum - kuantitas
    ket_default = "Penjualan Toko"
else:
    stok_sesudah = stok_sebelum + kuantitas
    ket_default = "Pasokan Pemasok"
```

#### B. Hash PIN PBKDF2-HMAC-SHA256 (`app/database/db_manager.py`)
```python
PBKDF2_ITERATIONS = 200_000

def hash_pin(pin: str, role: str, salt: str | None = None) -> str:
    salt_hex = salt or secrets.token_hex(16)
    payload = f"stokku-v2:{role.strip().upper()}:{pin.strip()}".encode("utf-8")
    digest = hashlib.pbkdf2_hmac(
        "sha256", payload, bytes.fromhex(salt_hex), PBKDF2_ITERATIONS
    ).hex()
    return f"pbkdf2_sha256${PBKDF2_ITERATIONS}${salt_hex}${digest}"
```

#### C. Sanitasi Formula CSV (`app/reports/pandas_reporter.py`)
```python
def _sanitasi_sel_csv(nilai: Any) -> Any:
    if isinstance(nilai, str) and nilai.startswith(("=", "+", "-", "@", "\t", "\r")):
        return f"'{nilai}"
    return nilai
```

### Lampiran 2: Ringkasan Eksekusi Pengujian Otomatis
```text
$ python3 -W error::ResourceWarning -m unittest discover -s tests -q
----------------------------------------------------------------------
Ran 36 tests in 9.451s

OK

$ python3 progress_p7/test_skenario.py
========================================================================
 HASIL AKHIR: 7 dari 7 kasus uji LULUS (100.0%)
========================================================================
 KESIMPULAN: Mesin Logika Stokku Desktop Fase 1 Siap untuk Penilaian UTS.
```
