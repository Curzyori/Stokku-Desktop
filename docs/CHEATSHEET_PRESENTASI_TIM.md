# Panduan Pembelaan & Tanya Jawab Presentasi (Kelompok 4)

Dokumen ini disusun sebagai pegangan cepat saat tanya jawab dosen penguji, dibagi tepat sesuai peran masing-masing anggota tim.

---

## 1. Yuken Velino (`15260767`) - Backend, Database & Keamanan

**Berkas tanggung jawab:** `app/database/db_manager.py`, `app/services/validator.py`, `app/services/auth_service.py`, `app/services/stok_service.py`, `app/utils/paths.py`, `tests/test_suite.py`

### Pertanyaan Umum & Jawaban Siap Pakai

1. **Kenapa memakai SQLite3 (bukan MySQL/PostgreSQL)?**
   - Stokku Desktop dirancang *offline-first* untuk UMKM agar bisa langsung dijalankan tanpa instalasi server database terpisah. SQLite3 sudah bawaan standar Python, mendukung transaksi ACID (`commit()`/`rollback()`), dan berjalan dalam mode **WAL** (`PRAGMA journal_mode = WAL`) dengan `busy_timeout = 5000 ms`.
2. **Bagaimana memastikan stok tidak pernah minus?**
   - Validasi dilakukan berlapis: di `validator.py` (`validasi_stok_keluar`), di `stok_service.py` (`transaksi_keluar`), dan dikunci ulang secara atomik di `db_manager.py` (`catat_mutasi`) sebelum `UPDATE barang`. Jika kuantitas melebihi `stok_sebelum`, transaksi di-`rollback()` otomatis.
3. **Bagaimana kondisi database saat aplikasi pertama kali dijalankan?**
   - Aplikasi memulai dari **database kosong (0 produk)** tanpa data contoh dummy agar pencatatan gudang UMKM langsung bersih dan akurat sejak hari pertama. Produk dapat ditambahkan satuan atau banyak sekaligus melalui fitur **Impor CSV**.
4. **Bagaimana cara mengamankan PIN dan mencegah brute-force?**
   - PIN tidak disimpan sebagai teks biasa, melainkan di-hash menggunakan **PBKDF2-HMAC-SHA256** (`200.000` iterasi dengan *salt* acak 16-byte per peran) dan dibandingkan memakai `hmac.compare_digest`. Jika salah 5 kali berturut-turut, login peran tersebut dikunci `30` detik (`AuthService._sisa_kunci`).
5. **Bagaimana agar user tidak perlu input barang satu per satu?**
   - Owner dapat mengunduh **Template CSV** lalu mengimpor banyak produk sekaligus via **Impor CSV** (`StokService.impor_csv_barang`). Setiap baris tetap melewati `validasi_data_barang()`, dan jika ada baris duplikat atau salah format, hanya baris tersebut yang dilewati dengan laporan nomor barisnya.
6. **Bagaimana database tetap aman saat aplikasi dibuild jadi `.exe` / binary?**
   - Modul `app/utils/paths.py` mendeteksi mode *frozen* (`sys.frozen`). Pada build binary, `stok_gudang.db` disimpan di folder executable (Windows/Linux) atau `~/Library/Application Support/StokkuDesktop/` (macOS), bukan di folder sementara PyInstaller (`_MEIPASS`).

---

## 2. Mahardika Athaillah (`15260673`) - Frontend GUI, UI/UX & Validasi Interaktif

**Berkas tanggung jawab:** `app/ui/main_window.py`, `app/ui/dialogs.py`, `app/ui/login_dialog.py`, `app/ui/table_view.py`, `app/ui/theme.py`, `DESIGN.md`

### Pertanyaan Umum & Jawaban Siap Pakai

1. **Kenapa memakai Tkinter (bukan web/Electron)?**
   - Tkinter adalah pustaka GUI bawaan standar Python, ringan tanpa membutuhkan runtime browser ratusan MB, berjalan native di Windows, macOS, dan Linux, serta sesuai dengan lingkup silabus Dasar Pemrograman Python UBSI.
2. **Bagaimana pemisahan tampilan antara Owner dan Karyawan?**
   - Melalui `StokkuApp.terapkan_peran(role)` di `main_window.py`: saat login sebagai `KARYAWAN`, tombol **Tambah Produk**, **Ubah**, **Hapus**, **Impor CSV**, **Profil Gudang**, **Ubah PIN**, serta menu **Laporan & Backup** disembunyikan dari layar. Di `StokTableView`, kolom `Harga Beli` otomatis dihilangkan dan kartu `Estimasi Nilai Modal` menampilkan `Terkunci (Owner)`.
3. **Bagaimana validasi input bekerja di antarmuka?**
   - Setiap kolom sensitif memakai `validate="key"` dan `invalidcommand` (kode barang hanya alfanumerik maks 20 karakter + auto-uppercase; kolom harga dan stok hanya angka bulat; PIN hanya 4-6 digit angka).
   - Pada `MutasiDialog` (Barang Keluar), mengetik jumlah melebihi sisa stok fisik langsung menampilkan peringatan merah *real-time* di dalam dialog, dan saat simpan gagal kursor otomatis diarahkan ke kolom yang bermasalah.
4. **Kenapa layar login tidak menampilkan PIN default?**
   - Menghindari kebocoran kredensial Owner kepada Karyawan yang membuka aplikasi di komputer gudang.
5. **Bagaimana penerapan Dual-Theme Light & Dark?**
   - Seluruh token warna didefinisikan terpusat di `app/ui/theme.py` (`THEMES["light"]` dan `THEMES["dark"]`) mengacu pada `DESIGN.md` agar kontras teks tetap memenuhi standar keterbacaan WCAG AA di kedua mode.

---

## 3. Renkyna Aftania Nasution (`15260847`) - Laporan, Bisnis & Logika Keuangan

**Berkas tanggung jawab:** `app/reports/pandas_reporter.py`, `tests/test_pandas_reporter.py`, `docs/makalah/MAKALAH_STOKKU_DESKTOP.md`, `docs/poster/`

### Pertanyaan Umum & Jawaban Siap Pakai

1. **Apakah Stokku Desktop bisa cetak struk? Kenapa tidak ada fitur kasir?**
   - **Tidak, karena Stokku Desktop adalah Sistem Manajemen Inventaris Gudang, bukan aplikasi Kasir (POS).** Di ruang lingkup proyek, fokus kita adalah pengendalian stok fisik, deteksi stok kritis, mutasi keluar-masuk, valuasi aset gudang, dan laporan manajerial CSV. Pembayaran dan cetak struk berada di luar ruang lingkup kasir agar sistem fokus mencegah selisih stok dan stok minus.
2. **Kenapa saat barang keluar, angka Total Modal / Proyeksi Omzet ikut turun? Apakah itu cacat logika?**
   - **Tidak cacat**, karena di panel Laporan dua metrik itu sengaja dipisahkan secara akuntansi gudang:
     1. **Aset Sisa Stok** (*Modal Tersimpan*, *Proyeksi Omzet Sisa Stok*, *Proyeksi Laba Sisa Stok*): menghitung nilai barang yang **masih tersisa di gudang**. Wajar jika nilainya turun saat barang keluar dari rak.
     2. **Mutasi Keluar Tercatat** (*Unit Keluar*, *HPP Keluar*, *Nilai Jual Keluar*, *Margin Keluar*): menghitung realisasi barang yang **sudah keluar dari gudang**, sehingga nilainya **naik** setiap kali ada mutasi keluar.
3. **Bagaimana jika harga jual barang diubah di bulan depan? Apakah nilai mutasi lama ikut berubah?**
   - **Tidak ikut berubah.** Saat mutasi dicatat (`catat_mutasi`), sistem menyimpan *snapshot* `harga_beli` dan `harga_jual` saat transaksi itu terjadi di tabel `riwayat_transaksi`. Jika produk dihapus di kemudian hari, relasi memakai `ON DELETE SET NULL` sehingga jejak riwayat keuangan masa lalu tetap terjaga untuk audit (diverifikasi oleh `test_08` dan `test_18`).
4. **Apa fungsi Pandas di aplikasi ini?**
   - `PandasReporter` mengolah data menjadi `DataFrame` 12 kolom untuk menghitung `Nilai Modal`, `Estimasi Omzet`, `Potensi Laba` per SKU, melakukan agregasi per kategori menggunakan `groupby("Kategori")`, serta melacak produk stok terbanyak (`idxmax`) dan tersedikit (`idxmin`).
5. **Bagaimana keamanan file CSV yang diekspor?**
   - Ekspor menggunakan encoding **UTF-8 BOM** (`utf-8-sig`) agar langsung rapi dibuka di Microsoft Excel, menyertakan baris metadata **Nama Gudang**, **Pemilik (Owner)**, dan **Tanggal Ekspor**, serta mensterilkan setiap sel via `_sanitasi_sel_csv()` (menambah tanda kutip tunggal `'` di depan karakter `=`, `+`, `-`, `@`) untuk mencegah serangan *CSV Formula Injection*.
