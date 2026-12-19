# Peta Kode Stokku Desktop

Dibuat otomatis oleh `python docs/buat_peta_kode.py` dari komentar `# [TAG]` di dalam kode.
Nomor baris menunjuk ke **baris kode** (def/rumus/if) tepat di bawah komentar penjelasnya.
Kalau dosen bertanya "di baris berapa?", cari topiknya di sini lalu buka `file:baris`
(VS Code: Ctrl+P lalu ketik `nama_file.py:baris`). Bisa juga Ctrl+Shift+F mencari tag, misal `[KEUANGAN]`.

**Penting:** setiap kali kode diubah, jalankan ulang `python docs/buat_peta_kode.py`.

## Arti tag

| Tag | Artinya |
| :--- | :--- |
| `[KEUANGAN]` | Hitungan uang: nilai modal, omzet, laba, format Rupiah |
| `[VALIDASI]` | Pemeriksaan input (anti stok minus, format angka, kode unik) |
| `[MUTASI]` | Transaksi barang masuk / keluar dan riwayatnya |
| `[STATUS]` | Penentuan status KRITIS / AMAN |
| `[BARANG]` | Tambah, ubah, hapus data barang |
| `[DATABASE]` | Perintah SQLite (tabel, simpan, baca) |
| `[LAPORAN]` | Laporan pandas dan ekspor CSV |
| `[LOGIN/ROLE]` | Login PIN dan hak akses Owner / Karyawan |
| `[CSV]` `[BACKUP]` `[PROFIL]` | Impor/ekspor CSV, backup/restore DB, profil gudang |
| `[UI]` `[UI-CLI]` `[TEMA]` `[TABEL]` `[MENU]` | Tampilan GUI desktop / terminal |
| `[LOG]` `[UTIL]` `[TEST]` | Pencatatan error, utilitas, pengujian |
| `[P0x-...]` / `[P10-...]` | Materi Pertemuan kuliah yang dipakai di bagian itu |

## Cari cepat (pertanyaan yang sering muncul)

- **Anti stok minus (barang keluar > stok ditolak)**: `app/database/db_manager.py:478`, `app/services/stok_service.py:223`, `app/services/stok_service.py:244`, `app/services/validator.py:156`, `app/services/validator.py:161`, `app/ui/dialogs.py:542`, `progress_p7/engine_stok.py:193`, `progress_p7/engine_stok.py:209`, `progress_p7/main_p7.py:209`, `progress_p7/test_skenario.py:159`, `progress_p7/validasi.py:56`, `progress_p7/validasi.py:62`
- **Rumus nilai modal / aset gudang**: `app/reports/pandas_reporter.py:152`, `app/reports/pandas_reporter.py:189`, `app/reports/pandas_reporter.py:260`, `app/services/stok_service.py:72`, `app/ui/main_window.py:856`, `progress_p7/engine_stok.py:44`, `progress_p7/laporan_pandas.py:78`, `progress_p7/main_p7.py:71`, `progress_p7/test_skenario.py:217`
- **Rumus omzet & laba**: `app/reports/pandas_reporter.py:154`, `app/reports/pandas_reporter.py:156`, `app/reports/pandas_reporter.py:260`, `progress_p7/laporan_pandas.py:80`, `progress_p7/laporan_pandas.py:82`
- **Status KRITIS / AMAN**: `app/services/stok_service.py:42`, `progress_p7/display_cli.py:20`, `progress_p7/engine_stok.py:23`, `progress_p7/engine_stok.py:57`
- **Login, PIN & hak akses Owner/Karyawan**: `app/database/db_manager.py:50`, `app/database/db_manager.py:63`, `app/database/db_manager.py:570`, `app/database/db_manager.py:581`, `app/services/auth_service.py:44`, `app/services/auth_service.py:71`, `app/services/auth_service.py:92`, `app/services/auth_service.py:108`, `app/services/auth_service.py:151`, `app/services/auth_service.py:166`, `app/services/auth_service.py:176`, `app/services/auth_service.py:187`, `app/services/stok_service.py:101`, `app/services/stok_service.py:128`, `app/services/stok_service.py:344`, `app/services/validator.py:169`, `app/services/validator.py:178`, `app/ui/login_dialog.py:37`, `app/ui/login_dialog.py:196`, `app/ui/login_dialog.py:215`, `app/ui/login_dialog.py:334`, `app/ui/main_window.py:484`, `app/ui/main_window.py:609`, `app/ui/main_window.py:620`, `app/ui/main_window.py:1136`, `app/ui/main_window.py:1140`, `app/ui/main_window.py:1171`, `app/ui/table_view.py:42`, `app/ui/table_view.py:55`, `app/ui/table_view.py:123`
- **Transaksi barang masuk/keluar**: `app/database/db_manager.py:450`, `app/database/db_manager.py:550`, `app/services/stok_service.py:189`, `app/services/stok_service.py:223`, `app/services/stok_service.py:266`, `app/services/stok_service.py:344`, `app/services/validator.py:156`, `app/ui/dialogs.py:408`, `app/ui/dialogs.py:542`, `app/ui/dialogs.py:558`, `app/ui/dialogs.py:710`, `app/ui/dialogs.py:950`, `app/ui/main_window.py:375`, `app/ui/main_window.py:735`, `app/ui/main_window.py:886`, `app/ui/main_window.py:906`, `app/ui/table_view.py:196`, `app/ui/table_view.py:251`, `progress_p7/display_cli.py:98`, `progress_p7/engine_stok.py:153`, `progress_p7/engine_stok.py:193`, `progress_p7/laporan_pandas.py:106`, `progress_p7/laporan_pandas.py:165`, `progress_p7/main_p7.py:78`, `progress_p7/main_p7.py:181`, `progress_p7/main_p7.py:209`, `progress_p7/validasi.py:56`
- **Database (tabel & SQL)**: `app/database/db_manager.py:37`, `app/database/db_manager.py:89`, `app/database/db_manager.py:94`, `app/database/db_manager.py:104`, `app/database/db_manager.py:124`, `app/database/db_manager.py:282`, `app/database/db_manager.py:301`, `app/database/db_manager.py:308`, `app/database/db_manager.py:320`, `app/database/db_manager.py:391`, `app/database/db_manager.py:429`, `app/database/db_manager.py:450`, `app/database/db_manager.py:550`, `app/database/db_manager.py:570`, `app/database/db_manager.py:581`, `app/database/db_manager.py:600`, `app/database/db_manager.py:611`, `app/database/db_manager.py:624`, `app/database/db_manager.py:632`, `app/database/db_manager.py:648`, `app/database/db_manager.py:665`
- **Laporan pandas (P07)**: `app/reports/pandas_reporter.py:28`, `app/reports/pandas_reporter.py:38`, `app/reports/pandas_reporter.py:56`, `app/reports/pandas_reporter.py:74`, `app/reports/pandas_reporter.py:94`, `app/reports/pandas_reporter.py:110`, `app/reports/pandas_reporter.py:126`, `app/reports/pandas_reporter.py:165`, `app/reports/pandas_reporter.py:201`, `app/reports/pandas_reporter.py:248`, `app/reports/pandas_reporter.py:303`, `app/reports/pandas_reporter.py:318`, `app/reports/pandas_reporter.py:331`, `app/ui/main_window.py:407`, `app/ui/main_window.py:757`, `app/ui/main_window.py:923`, `app/ui/main_window.py:975`, `progress_p7/laporan_pandas.py:21`, `progress_p7/laporan_pandas.py:30`, `progress_p7/laporan_pandas.py:48`, `progress_p7/laporan_pandas.py:106`, `progress_p7/laporan_pandas.py:142`, `progress_p7/laporan_pandas.py:165`, `progress_p7/laporan_pandas.py:181`, `progress_p7/laporan_pandas.py:226`, `progress_p7/laporan_pandas.py:255`, `progress_p7/laporan_pandas.py:279`, `progress_p7/laporan_pandas.py:306`, `progress_p7/main_p7.py:237`
- **Menu (CLI terminal & sidebar GUI)**: `app/ui/main_window.py:138`, `app/ui/main_window.py:484`, `app/ui/main_window.py:518`, `main.py:8`, `progress_p7/laporan_pandas.py:306`, `progress_p7/main_p7.py:47`, `progress_p7/main_p7.py:78`, `progress_p7/main_p7.py:104`, `progress_p7/main_p7.py:181`, `progress_p7/main_p7.py:209`, `progress_p7/main_p7.py:237`, `progress_p7/main_p7.py:257`
- **Pengujian otomatis 7 kasus**: `progress_p7/test_skenario.py:29`, `progress_p7/test_skenario.py:45`, `progress_p7/test_skenario.py:63`, `progress_p7/test_skenario.py:107`, `progress_p7/test_skenario.py:133`, `progress_p7/test_skenario.py:159`, `progress_p7/test_skenario.py:191`, `progress_p7/test_skenario.py:217`

## Rumus & penjaga penting (baris kodenya langsung)

| Lokasi | Penjelasan |
| :--- | :--- |
| `app/database/db_manager.py:478` | ANTI-MINUS lapis terakhir di database |
| `app/reports/pandas_reporter.py:152` | RUMUS: Nilai Modal = stok x harga beli |
| `app/reports/pandas_reporter.py:154` | RUMUS: Estimasi Omzet = stok x harga jual |
| `app/reports/pandas_reporter.py:156` | RUMUS: Potensi Laba = (harga jual - harga beli) x stok |
| `app/reports/pandas_reporter.py:189` | RUMUS: Nilai Modal (HPP) transaksi = jumlah x harga beli saat transaksi |
| `app/reports/pandas_reporter.py:191` | RUMUS: Nilai Jual transaksi = jumlah x harga jual saat transaksi |
| `app/reports/pandas_reporter.py:260` | RUMUS: Laba tercatat = nilai jual - nilai modal dari semua barang keluar |
| `app/services/stok_service.py:72` | RUMUS UTAMA KEUANGAN: stok x harga_beli, lalu dijumlah semua (hanya jika boleh lihat modal) |
| `app/services/stok_service.py:244` | PENJAGA ANTI-MINUS: akan memunculkan error jika jumlah keluar > stok sekarang |
| `app/services/validator.py:161` | PENJAGA ANTI-MINUS: jumlah keluar lebih besar dari stok -> TOLAK |
| `app/ui/main_window.py:856` | RUMUS: nilai modal barang ini = sisa stok x harga beli |
| `progress_p7/engine_stok.py:209` | PENJAGA ANTI-MINUS (lihat validasi.py) |
| `progress_p7/laporan_pandas.py:78` | RUMUS: Nilai Modal = stok x harga beli |
| `progress_p7/laporan_pandas.py:80` | RUMUS: Estimasi Omzet = stok x harga jual |
| `progress_p7/laporan_pandas.py:82` | RUMUS: Potensi Laba = (harga jual - harga beli) x stok |
| `progress_p7/validasi.py:62` | PENJAGA ANTI-MINUS: jumlah keluar lebih besar dari stok -> TOLAK |

## Daftar lengkap per file

### `main.py` - Fase 2 (UAS, desktop + SQLite)

| Baris | Tag | Keterangan |
| ---: | :--- | :--- |
| 8 | `[MENU]` | TITIK MASUK APLIKASI DESKTOP. Jalankan dengan: python main.py |

### `app/database/db_manager.py` - Fase 2 (UAS, desktop + SQLite)

| Baris | Tag | Keterangan |
| ---: | :--- | :--- |
| 37 | `[DATABASE]` | Lokasi file database & PIN bawaan saat aplikasi pertama kali dipakai |
| 50 | `[LOGIN/ROLE][KEAMANAN]` | Ubah PIN menjadi HASH (sandi acak satu arah) |
| 63 | `[LOGIN/ROLE][KEAMANAN]` | Cek apakah PIN yang diketik cocok dengan hash tersimpan |
| 89 | `[DATABASE]` | Tanggal & jam sekarang, format 2026-12-19 14:30:00 |
| 94 | `[DATABASE]` | Kelas pengelola database |
| 104 | `[DATABASE]` | Buka koneksi ke file database |
| 124 | `[DATABASE]` | Membuat tabel-tabel saat aplikasi pertama kali dijalankan |
| 282 | `[DATABASE]` | Ambil semua barang (dipakai tabel utama & fitur pencarian) |
| 301 | `[DATABASE]` | Ambil 1 barang berdasarkan ID; None kalau tidak ada |
| 308 | `[DATABASE]` | Ambil 1 barang berdasarkan kode (huruf besar/kecil dianggap sama) |
| 320 | `[DATABASE][BARANG]` | Simpan barang baru |
| 391 | `[DATABASE][BARANG]` | Ubah data barang. Kolom STOK sengaja TIDAK ikut diubah, |
| 429 | `[DATABASE][BARANG]` | Hapus barang. Riwayat mutasinya tetap disimpan (audit). |
| 450 | `[DATABASE][MUTASI][KEUANGAN]` | INTI TRANSAKSI MUTASI STOK |
| 475 | `[P04-Percabangan]` | Tentukan stok baru berdasarkan jenis transaksi |
| 496 | `[KEUANGAN]` | 'Snapshot' harga: simpan harga beli & jual saat transaksi terjadi. |
| 550 | `[DATABASE][MUTASI]` | Ambil riwayat mutasi, terbaru di atas (ORDER BY id DESC) |
| 570 | `[DATABASE][LOGIN/ROLE]` | Ambil hash PIN suatu peran |
| 581 | `[DATABASE][LOGIN/ROLE]` | Simpan hash PIN baru |
| 600 | `[DATABASE]` | Baca satu pengaturan berdasarkan kunci, kalau tidak ada pakai default |
| 611 | `[DATABASE]` | Simpan/timpa satu pengaturan (INSERT OR REPLACE) |
| 624 | `[DATABASE][PROFIL]` | Ambil nama gudang & pemilik |
| 632 | `[DATABASE][PROFIL]` | Simpan nama gudang & pemilik |
| 648 | `[DATABASE][BACKUP]` | Salin seluruh database ke file cadangan |
| 665 | `[DATABASE][BACKUP]` | Pulihkan database dari file cadangan |

### `app/reports/pandas_reporter.py` - Fase 2 (UAS, desktop + SQLite)

| Baris | Tag | Keterangan |
| ---: | :--- | :--- |
| 28 | `[LAPORAN]` | Coba impor pandas. Kalau belum terinstal, aplikasi TIDAK crash; |
| 38 | `[LAPORAN]` | Urutan 12 kolom tabel laporan barang |
| 56 | `[LAPORAN]` | Urutan 13 kolom tabel laporan riwayat mutasi |
| 74 | `[LAPORAN]` | Cek apakah pandas terpasang |
| 81 | `[KEUANGAN][P03-Format]` | Ubah angka jadi format Rupiah: 1500000 -> 'Rp 1.500.000' |
| 94 | `[LAPORAN][KEAMANAN]` | Amankan isi sel CSV dari 'CSV injection'. |
| 110 | `[LAPORAN]` | Kelas penyusun laporan (KHUSUS OWNER) |
| 126 | `[LAPORAN][KEUANGAN][P07-Pandas]` | Tabel laporan BARANG (12 kolom) |
| 136 | `[P05-Perulangan]` | Susun 1 baris laporan untuk setiap barang |
| 165 | `[LAPORAN][KEUANGAN][P07-Pandas]` | Tabel laporan RIWAYAT MUTASI |
| 201 | `[LAPORAN][KEUANGAN][P07-Pandas]` | REKAP PER KATEGORI (groupby) |
| 248 | `[LAPORAN][KEUANGAN][P07-Pandas]` | STATISTIK RINGKAS (kartu di halaman laporan) |
| 303 | `[LAPORAN][CSV]` | Tulis file CSV: 3 baris info (nama gudang, pemilik, tanggal ekspor), |
| 318 | `[LAPORAN][CSV]` | Ekspor laporan barang ke file CSV |
| 331 | `[LAPORAN][CSV]` | Ekspor laporan riwayat mutasi ke file CSV (bisa difilter MASUK/KELUAR) |

### `app/services/auth_service.py` - Fase 2 (UAS, desktop + SQLite)

| Baris | Tag | Keterangan |
| ---: | :--- | :--- |
| 44 | `[LOGIN/ROLE]` | TABEL HAK AKSES (siapa boleh apa) |
| 71 | `[LOGIN/ROLE]` | Kelas layanan login & pemeriksa izin |
| 92 | `[LOGIN/ROLE]` | Hitung sisa detik penguncian. 0 artinya tidak sedang dikunci. |
| 108 | `[LOGIN/ROLE][P04-Percabangan]` | PROSES LOGIN |
| 151 | `[LOGIN/ROLE]` | Cek apakah masih memakai PIN bawaan pabrik |
| 166 | `[LOGIN/ROLE]` | Cek izin: lihat tabel HAK_AKSES di atas, kembalikan True/False |
| 176 | `[LOGIN/ROLE]` | Versi 'tegas' dari punya_izin: kalau tidak berizin, |
| 187 | `[LOGIN/ROLE]` | Ganti PIN (KHUSUS OWNER) |

### `app/services/stok_service.py` - Fase 2 (UAS, desktop + SQLite)

| Baris | Tag | Keterangan |
| ---: | :--- | :--- |
| 42 | `[STATUS][P04-Percabangan]` | Penentu status stok KRITIS / AMAN |
| 59 | `[KEUANGAN][P05-Perulangan]` | Hitung ringkasan gudang (kartu angka di dashboard) |
| 88 | `[LAYANAN]` | Kelas StokService = pusat semua operasi persediaan |
| 101 | `[LOGIN/ROLE][P05-Perulangan]` | Ambil daftar barang untuk ditampilkan di tabel |
| 128 | `[KEUANGAN][LOGIN/ROLE]` | Ringkasan dashboard sesuai peran |
| 138 | `[BARANG]` | Tambah barang baru (KHUSUS OWNER) |
| 150 | `[P10-Eksepsi]` | Tangkap semua jenis error yang mungkin, ubah jadi pesan untuk layar |
| 156 | `[BARANG]` | Ubah/edit data barang (KHUSUS OWNER) |
| 172 | `[BARANG]` | Hapus barang (KHUSUS OWNER) |
| 189 | `[MUTASI]` | Transaksi BARANG MASUK (stok bertambah) |
| 223 | `[MUTASI][VALIDASI][P04-Percabangan]` | Transaksi BARANG KELUAR + ANTI STOK MINUS |
| 266 | `[MUTASI][VALIDASI]` | Transaksi MASSAL (banyak barang sekaligus) |
| 344 | `[MUTASI][LOGIN/ROLE]` | Ambil riwayat transaksi masuk/keluar |
| 353 | `[BACKUP]` | Cadangkan (backup) database ke file lain (KHUSUS OWNER) |
| 367 | `[PROFIL]` | Ambil nama gudang & nama pemilik |
| 372 | `[PROFIL]` | Ubah nama gudang & pemilik (KHUSUS OWNER), maksimal 80 karakter |
| 387 | `[CSV]` | Buat file contoh (template) CSV untuk impor barang massal (KHUSUS OWNER) |
| 418 | `[CSV]` | Impor banyak barang dari file CSV (lihat penjelasan lengkap di versi kedua di bawah) |
| 494 | `[BACKUP]` | Pulihkan (restore) database dari file cadangan (KHUSUS OWNER) |
| 505 | `[PROFIL]` | Ambil nama gudang & nama pemilik (versi yang AKTIF dipakai) |
| 511 | `[PROFIL]` | Ubah nama gudang & nama pemilik (KHUSUS OWNER) - versi AKTIF |
| 528 | `[CSV]` | Buat file template CSV (KHUSUS OWNER) - versi AKTIF |
| 569 | `[CSV][VALIDASI]` | Impor barang massal dari file CSV (KHUSUS OWNER) - versi AKTIF |
| 629 | `[KEUANGAN]` | Deteksi potensi rugi: harga jual lebih murah dari harga beli |

### `app/services/validator.py` - Fase 2 (UAS, desktop + SQLite)

| Baris | Tag | Keterangan |
| ---: | :--- | :--- |
| 19 | `[VALIDASI]` | Batas maksimal angka supaya tidak ada input ngawur/berlebihan |
| 33 | `[VALIDASI][P10-Eksepsi]` | Jenis error buatan sendiri khusus kesalahan input |
| 46 | `[VALIDASI][P03-String]` | Validasi KODE BARANG |
| 64 | `[VALIDASI]` | Validasi TEKS umum (nama barang, kategori, satuan, nama gudang, dll) |
| 84 | `[VALIDASI]` | Validasi KETERANGAN transaksi (boleh kosong, maksimal 150 karakter) |
| 102 | `[VALIDASI][P04-Percabangan]` | Validasi ANGKA BULAT (harga, stok, jumlah transaksi) |
| 156 | `[VALIDASI][MUTASI][P04-Percabangan]` | ANTI STOK MINUS (aturan bisnis paling penting) |
| 169 | `[VALIDASI][LOGIN/ROLE]` | Validasi PIN login: harus 4 sampai 6 digit angka |
| 178 | `[VALIDASI][LOGIN/ROLE]` | Validasi PERAN: hanya 'OWNER' atau 'KARYAWAN' |
| 190 | `[VALIDASI][BARANG]` | Validasi SELURUH isian form barang sekaligus |

### `app/ui/dialogs.py` - Fase 2 (UAS, desktop + SQLite)

| Baris | Tag | Keterangan |
| ---: | :--- | :--- |
| 25 | `[UI]` | Pilihan bawaan dropdown Kategori (P06: tuple = daftar yang tidak bisa diubah) |
| 37 | `[UI]` | Pilihan bawaan dropdown Satuan |
| 54 | `[UI][KEUANGAN]` | Format angka harga saat diketik: '10000' -> '10.000' |
| 66 | `[UI][VALIDASI]` | Penjaga ketikan (dipanggil setiap tombol keyboard ditekan): |
| 82 | `[UI][BARANG]` | FORM TAMBAH / UBAH BARANG (khusus Owner) |
| 115 | `[P02-Dict]` | Kamus penampung isi setiap kolom form |
| 146 | `[UI]` | Isi dropdown = pilihan bawaan + kategori/satuan yang sudah pernah dipakai |
| 155 | `[UI]` | Saat harga diketik, langsung diformat jadi ribuan & kursor pindah ke ujung |
| 162 | `[UI]` | Susun isi form baris demi baris |
| 207 | `[P05-Perulangan]` | Buat label + kolom isian untuk setiap field |
| 217 | `[P04-Percabangan]` | Jenis kolom ditentukan oleh nama field-nya |
| 321 | `[UI]` | Kode barang otomatis jadi HURUF BESAR saat diketik |
| 330 | `[UI]` | Arahkan kursor ke kolom yang salah berdasarkan isi pesan error |
| 352 | `[UI][BARANG][KEUANGAN]` | Saat tombol Simpan ditekan: |
| 362 | `[KEUANGAN]` | Peringatan potensi rugi |
| 408 | `[UI][MUTASI]` | FORM BARANG MASUK / KELUAR untuk satu barang |
| 455 | `[UI]` | Susun tampilan form mutasi |
| 542 | `[UI][VALIDASI][MUTASI]` | Peringatan ANTI-MINUS secara langsung saat mengetik |
| 558 | `[UI][MUTASI]` | Saat 'Simpan Transaksi' ditekan: |
| 589 | `[UI][PROFIL]` | FORM PROFIL GUDANG: ubah nama gudang & nama pemilik (khusus Owner) |
| 629 | `[UI]` | Susun tampilan form profil |
| 689 | `[UI][PROFIL]` | Simpan profil lewat StokService.ubah_profil_gudang |
| 710 | `[UI][MUTASI]` | FORM MUTASI MASSAL (banyak barang sekaligus) |
| 754 | `[UI]` | Saat jenis diganti, keterangan default ikut diganti (kalau belum diubah user) |
| 763 | `[UI]` | Susun tampilan: header, pilihan jenis + keterangan, tabel isian, tombol |
| 873 | `[P05-Perulangan]` | Buat 1 baris isian untuk setiap barang |
| 950 | `[UI][MUTASI]` | Saat 'Simpan Semua' ditekan: |

### `app/ui/login_dialog.py` - Fase 2 (UAS, desktop + SQLite)

| Baris | Tag | Keterangan |
| ---: | :--- | :--- |
| 21 | `[UI]` | Letakkan jendela tepat di tengah layar monitor |
| 32 | `[UI][VALIDASI]` | Penjaga kolom PIN saat mengetik: |
| 37 | `[UI][LOGIN/ROLE]` | Jendela LOGIN |
| 89 | `[UI]` | Susun tampilan login: header hijau + logo, pilihan peran, kolom PIN, tombol |
| 196 | `[UI][LOGIN/ROLE]` | Saat tombol 'Masuk' ditekan: |
| 209 | `[UI]` | Batal login: hasil_role dikosongkan (saat login pertama aplikasi ditutup; saat Ganti Akun, sesi lama tetap jalan) |
| 215 | `[UI][LOGIN/ROLE]` | Jendela UBAH PIN (khusus Owner) |
| 254 | `[UI]` | Susun tampilan: pilih target peran, 3 kolom PIN, tombol Simpan/Batal |
| 286 | `[P05-Perulangan]` | Buat 3 kolom PIN sekaligus pakai perulangan |
| 334 | `[UI][LOGIN/ROLE]` | Saat 'Simpan PIN' ditekan: |

### `app/ui/main_window.py` - Fase 2 (UAS, desktop + SQLite)

| Baris | Tag | Keterangan |
| ---: | :--- | :--- |
| 43 | `[UI]` | Kelas aplikasi utama |
| 50 | `[UI]` | Persiapan awal aplikasi (dijalankan sekali saat program dibuka): |
| 85 | `[UI]` | Kolom pencarian: setiap kali diketik, tabel stok langsung disaring ulang |
| 117 | `[UI]` | Kerangka utama: sidebar di kiri, area konten di kanan |
| 138 | `[UI][MENU]` | Bangun SIDEBAR: logo + nama gudang, 3 tombol menu, |
| 170 | `[P05-Perulangan]` | Buat 3 tombol menu sekaligus |
| 227 | `[UI]` | Judul & subjudul halaman di bagian atas konten |
| 248 | `[UI][KEUANGAN]` | 4 KARTU RINGKASAN di atas tabel: |
| 278 | `[UI]` | Siapkan 3 halaman (stok, riwayat, laporan); yang tampil hanya satu |
| 302 | `[UI][BARANG]` | Bangun HALAMAN STOK: |
| 375 | `[UI][MUTASI]` | Bangun HALAMAN RIWAYAT: tombol filter Semua/Masuk/Keluar + tabel riwayat |
| 407 | `[UI][LAPORAN]` | Bangun HALAMAN LAPORAN & BACKUP (khusus Owner): |
| 484 | `[UI][MENU][LOGIN/ROLE]` | Pindah halaman saat menu sidebar diklik |
| 518 | `[UI][MENU]` | Tombol menu yang aktif diberi warna sorot & huruf tebal |
| 539 | `[UI][TEMA]` | Tombol 'Mode Gelap/Terang': tukar tema |
| 546 | `[UI][TEMA]` | Terapkan warna tema ke SEMUA bagian jendela. |
| 609 | `[UI][LOGIN/ROLE]` | Warna label peran: hijau = Owner, oranye = Karyawan |
| 620 | `[UI][LOGIN/ROLE]` | Atur tampilan sesuai PERAN yang login: |
| 652 | `[UI][PROFIL]` | Tampilkan nama gudang di sidebar & judul jendela |
| 659 | `[UI]` | Muat ulang SEMUA data di layar (dipanggil setelah transaksi/edit berhasil) |
| 671 | `[UI][KEUANGAN]` | Isi 4 kartu ringkasan dari StokService.ringkasan() |
| 693 | `[UI][BARANG]` | Isi tabel stok sesuai kata kunci pencarian & filter kritis, |
| 715 | `[P04-Percabangan]` | Pesan berbeda untuk: filter kritis kosong, pencarian tidak ketemu, gudang kosong |
| 735 | `[UI][MUTASI]` | Isi tabel riwayat sesuai filter (Semua/Masuk/Keluar) |
| 757 | `[UI][LAPORAN][KEUANGAN]` | Isi halaman laporan (khusus Owner): |
| 784 | `[P05-Perulangan]` | iterrows = ulangi setiap baris tabel rekap pandas |
| 800 | `[UI]` | Klik 'Semua' / 'Stok Kritis Saja' |
| 805 | `[UI]` | Klik filter riwayat Semua / Masuk / Keluar |
| 810 | `[UI][BARANG]` | Buka form TAMBAH barang |
| 821 | `[UI][BARANG]` | Buka form UBAH barang (harus pilih baris di tabel dulu) |
| 843 | `[UI][BARANG][KEUANGAN]` | HAPUS barang terpilih (khusus Owner) |
| 886 | `[UI][MUTASI]` | Buka form Barang Masuk / Keluar untuk barang yang dipilih di tabel |
| 906 | `[UI][MUTASI]` | Buka form Mutasi Sekaligus (ditolak jika belum ada barang) |
| 923 | `[UI][LAPORAN][CSV]` | Tombol 'Ekspor Stok (CSV)': pilih lokasi simpan, lalu ekspor |
| 942 | `[UI][CSV]` | Tombol 'Impor CSV' |
| 958 | `[UI][CSV]` | Tombol 'Template CSV' (versi pertama, tertimpa versi di bawah) |
| 975 | `[UI][LAPORAN][CSV]` | Tombol 'Ekspor Mutasi (CSV)', mengikuti filter riwayat yang aktif |
| 994 | `[UI][CSV]` | Tombol 'Impor CSV' (versi AKTIF): pilih file, impor, lalu refresh layar |
| 1010 | `[UI][CSV]` | Tombol 'Template CSV' (versi AKTIF): simpan file contoh CSV |
| 1027 | `[UI][BACKUP]` | Tombol 'Backup DB': pilih lokasi simpan file cadangan .db |
| 1046 | `[UI][BACKUP]` | Tombol 'Restore DB': pilih file cadangan, konfirmasi |
| 1072 | `[LOG][P10-Eksepsi]` | Penangkap error di tampilan: catat ke file log |
| 1088 | `[UI]` | PINTASAN KEYBOARD: |
| 1126 | `[UI][PROFIL]` | Buka form Profil Gudang |
| 1136 | `[UI][LOGIN/ROLE]` | Buka form Ubah PIN |
| 1140 | `[UI][LOGIN/ROLE]` | Tombol 'Ganti Akun': munculkan login lagi, lalu terapkan peran baru |
| 1150 | `[UI]` | Supaya Ctrl+C di terminal bisa menutup aplikasi dengan rapi. |
| 1171 | `[UI][LOGIN/ROLE]` | TITIK MULAI APLIKASI (dipanggil dari main.py): |

### `app/ui/table_view.py` - Fase 2 (UAS, desktop + SQLite)

| Baris | Tag | Keterangan |
| ---: | :--- | :--- |
| 22 | `[UI][KEUANGAN][P03-Format]` | Format angka ke Rupiah: 25000 -> 'Rp 25.000' |
| 36 | `[UI][TABEL]` | Tabel daftar barang |
| 42 | `[LOGIN/ROLE]` | Kolom untuk OWNER (9 kolom, termasuk Harga Beli). |
| 55 | `[LOGIN/ROLE]` | Kolom untuk KARYAWAN (8 kolom, TANPA Harga Beli) |
| 93 | `[UI][TEMA]` | Atur warna baris: 'kritis' merah, 'aman' selang-seling 2 warna |
| 123 | `[UI][TABEL][LOGIN/ROLE][P05-Perulangan]` | Isi ulang tabel dengan data barang terbaru |
| 141 | `[P04-Percabangan]` | KRITIS = merah; selain itu warna selang-seling |
| 178 | `[UI][TABEL]` | ID barang yang sedang diklik/dipilih user (None kalau belum pilih) |
| 186 | `[UI][TABEL]` | Data lengkap barang yang sedang dipilih |
| 196 | `[UI][TABEL][MUTASI]` | Tabel riwayat transaksi |
| 240 | `[UI][TEMA]` | Warna baris: hijau untuk MASUK, kuning untuk KELUAR |
| 251 | `[UI][TABEL][MUTASI]` | Isi tabel riwayat. Jumlah diberi tanda + (masuk) atau - (keluar), |

### `app/ui/theme.py` - Fase 2 (UAS, desktop + SQLite)

| Baris | Tag | Keterangan |
| ---: | :--- | :--- |
| 20 | `[UI]` | Lokasi file gambar logo kecil di pojok aplikasi |
| 31 | `[UI][TEMA]` | Kamus palet warna. Arti beberapa kunci: |
| 101 | `[UI]` | Muat gambar logo; kalau file tidak ada/rusak, kembalikan None (tidak crash) |
| 113 | `[UI][TEMA]` | Terapkan warna tema ke semua komponen (tabel, kolom isian, tombol, dll) |

### `app/utils/logger.py` - Fase 2 (UAS, desktop + SQLite)

| Baris | Tag | Keterangan |
| ---: | :--- | :--- |
| 25 | `[LOG]` | Siapkan pencatat (logger) yang menulis ke file |
| 65 | `[LOG][P10-Eksepsi]` | Penangkap error GLOBAL |

### `app/utils/paths.py` - Fase 2 (UAS, desktop + SQLite)

| Baris | Tag | Keterangan |
| ---: | :--- | :--- |
| 18 | `[UTIL]` | Folder penyimpanan data permanen (database stokku.db & folder logs) |
| 32 | `[UTIL]` | Lokasi file aset (ikon, gambar) baik saat dari kode sumber maupun .exe |

### `progress_p7/data_store.py` - Fase 1 (UTS, CLI terminal)

| Baris | Tag | Keterangan |
| ---: | :--- | :--- |
| 17 | `[DATA][P02-Dict][P06-List]` | DATA AWAL barang contoh |
| 52 | `[DATA][P06-List]` | daftar_barang = salinan DATA_AWAL yang dipakai & diubah program |
| 55 | `[DATA][P06-Tuple]` | log_mutasi = list riwayat transaksi. Tiap riwayat berupa TUPLE: |
| 60 | `[DATA][P05-Perulangan]` | Catat stok awal setiap barang sebagai transaksi MASUK |
| 81 | `[DATA]` | Kembalikan semua data ke kondisi awal (dipakai saat pengujian otomatis) |

### `progress_p7/display_cli.py` - Fase 1 (UTS, CLI terminal)

| Baris | Tag | Keterangan |
| ---: | :--- | :--- |
| 11 | `[KEUANGAN][P03-Format]` | Format Rupiah: 1500000 -> 'Rp 1.500.000' |
| 20 | `[STATUS][P04-Percabangan]` | Label status: [KRITIS] kalau stok <= minimum, selain itu [AMAN] |
| 25 | `[UI-CLI]` | Cetak banner judul aplikasi. '=' * 96 = garis 96 karakter |
| 36 | `[UI-CLI][KEUANGAN]` | Cetak kotak RINGKASAN GUDANG: |
| 58 | `[UI-CLI][P05-Perulangan]` | Cetak TABEL BARANG |
| 98 | `[UI-CLI][MUTASI][P05-Perulangan]` | Cetak TABEL RIWAYAT MUTASI |
| 122 | `[P06-Tuple]` | Ambil isi tuple berdasarkan posisi: 0=tanggal, 1=kode, ..., 7=keterangan |
| 152 | `[UI-CLI]` | Cetak pesan berhasil / pesan error dengan awalan yang jelas |

### `progress_p7/engine_stok.py` - Fase 1 (UTS, CLI terminal)

| Baris | Tag | Keterangan |
| ---: | :--- | :--- |
| 23 | `[STATUS][P04-Percabangan]` | Status stok: stok <= minimum -> KRITIS, selain itu AMAN |
| 31 | `[KEUANGAN][P05-Perulangan]` | Total unit fisik = jumlah stok semua barang |
| 44 | `[KEUANGAN][P05-Perulangan]` | TOTAL NILAI MODAL GUDANG |
| 57 | `[STATUS][P05-Perulangan]` | Hitung berapa jenis barang yang KRITIS (stok <= minimum) |
| 67 | `[KEUANGAN][P02-Dict]` | Gabungkan 4 angka ringkasan menjadi satu dict |
| 81 | `[BARANG][VALIDASI]` | Tambah barang baru (Fase 1) |
| 111 | `[P04-Percabangan]` | Tolak angka negatif |
| 121 | `[P02-Dict]` | Susun data barang baru |
| 132 | `[P06-List]` | append = tambahkan ke akhir list |
| 137 | `[P06-Tuple]` | Catat riwayat dalam bentuk tuple |
| 153 | `[MUTASI]` | BARANG MASUK (Fase 1): stok_sesudah = stok_sebelum + jumlah |
| 193 | `[MUTASI][VALIDASI]` | BARANG KELUAR + ANTI STOK MINUS (Fase 1) |

### `progress_p7/laporan_pandas.py` - Fase 1 (UTS, CLI terminal)

| Baris | Tag | Keterangan |
| ---: | :--- | :--- |
| 21 | `[LAPORAN]` | Kalau pandas belum terinstal, program tetap jalan (fitur laporan dimatikan) |
| 30 | `[LAPORAN]` | Cek pandas terpasang atau tidak |
| 36 | `[KEUANGAN][P03-Format]` | Format Rupiah: 1500000 -> 'Rp 1.500.000' |
| 48 | `[LAPORAN][KEUANGAN][P07-Pandas]` | List barang -> DataFrame 12 kolom |
| 66 | `[P05-Perulangan]` | Hitung setiap barang lalu kumpulkan sebagai baris |
| 84 | `[P04-Percabangan]` | KRITIS jika stok <= batas minimum |
| 106 | `[LAPORAN][MUTASI][P07-Pandas]` | List tuple riwayat -> DataFrame 8 kolom |
| 124 | `[P06-Tuple]` | Bongkar tuple riwayat menjadi 8 variabel |
| 142 | `[LAPORAN][KEUANGAN][P07-Pandas]` | REKAP PER KATEGORI dengan groupby |
| 165 | `[LAPORAN][MUTASI][P07-Pandas]` | Saring riwayat: MASUK saja / KELUAR saja / SEMUA |
| 181 | `[LAPORAN][KEUANGAN][P07-Pandas]` | STATISTIK DESKRIPTIF gudang: |
| 226 | `[LAPORAN][UI-CLI]` | Cetak tabel barang hasil DataFrame (sub-menu 1) |
| 255 | `[LAPORAN][UI-CLI]` | Cetak tabel rekap per kategori (sub-menu 2) |
| 279 | `[LAPORAN][UI-CLI]` | Cetak tabel riwayat mutasi (sub-menu 4, 5, 6) |
| 306 | `[MENU 6][LAPORAN][P05-Perulangan]` | SUB-MENU LAPORAN (dipanggil dari main_p7.py menu 6) |
| 347 | `[KEUANGAN]` | Sub-menu 3: cetak ringkasan modal, omzet, laba, kritis |

### `progress_p7/main_p7.py` - Fase 1 (UTS, CLI terminal)

| Baris | Tag | Keterangan |
| ---: | :--- | :--- |
| 31 | `[UI-CLI]` | Banner judul program |
| 40 | `[KEUANGAN][P03-Format]` | Format Rupiah: 1500000 -> 'Rp 1.500.000' |
| 47 | `[MENU 1][UI-CLI]` | Tampilkan tabel stok + ringkasan |
| 63 | `[P05-Perulangan]` | Cetak 1 baris per barang beserta status KRITIS/AMAN |
| 71 | `[KEUANGAN]` | Ringkasan: total SKU, total unit, total modal (stok x harga beli), jumlah kritis |
| 78 | `[MENU 5][MUTASI][UI-CLI]` | Tampilkan riwayat mutasi |
| 95 | `[P06-Tuple]` | 'Membongkar' tuple riwayat ke 8 variabel sekaligus |
| 104 | `[MENU 2][BARANG][VALIDASI]` | Form tambah barang lewat keyboard |
| 181 | `[MENU 3][MUTASI]` | Barang masuk: cari barang -> tampilkan stok sekarang -> |
| 209 | `[MENU 4][MUTASI][VALIDASI]` | Barang keluar dengan ANTI STOK MINUS: |
| 237 | `[MENU 6][LAPORAN]` | Laporan analisis pandas (materi P07). |
| 257 | `[MENU][P05-Perulangan][P04-Percabangan]` | MENU UTAMA |

### `progress_p7/test_skenario.py` - Fase 1 (UTS, CLI terminal)

| Baris | Tag | Keterangan |
| ---: | :--- | :--- |
| 29 | `[TEST]` | Fungsi utama pengujian. reset_data() dulu supaya hasil selalu sama setiap dijalankan. |
| 45 | `[TEST]` | TC-01 Data awal: 3 barang + 3 riwayat saldo awal |
| 63 | `[TEST]` | TC-02 Tambah barang + tolak kode kembar |
| 107 | `[TEST]` | TC-03 Barang masuk menambah stok |
| 133 | `[TEST]` | TC-04 Barang keluar normal mengurangi stok |
| 159 | `[TEST]` | TC-05 ANTI STOK MINUS: keluar melebihi stok harus ditolak |
| 191 | `[TEST]` | TC-06 Status KRITIS muncul saat stok <= minimum |
| 217 | `[TEST][KEUANGAN]` | TC-07 Total unit & total nilai modal (stok x harga beli) benar |

### `progress_p7/validasi.py` - Fase 1 (UTS, CLI terminal)

| Baris | Tag | Keterangan |
| ---: | :--- | :--- |
| 15 | `[VALIDASI][P03-String][P05-Perulangan]` | Cek KODE BARANG: tidak kosong, hanya huruf/angka, |
| 34 | `[VALIDASI][P03-String][P04-Percabangan]` | Cek ANGKA: harus bilangan bulat & >= min_val |
| 56 | `[VALIDASI][MUTASI][P04-Percabangan]` | ANTI STOK MINUS (Fase 1) |
| 73 | `[VALIDASI]` | Cek teks wajib diisi (nama, kategori, satuan) |
| 82 | `[DATA][P05-Perulangan]` | Cari barang berdasarkan kode (huruf besar/kecil sama saja) |
