# Arsitektur Sistem Stokku Desktop

Stokku Desktop dibangun dengan arsitektur berlapis (*layered architecture*) agar logika bisnis, validasi, penyimpanan data, pelaporan, dan antarmuka GUI Tkinter terpisah dengan jelas serta mudah diuji secara otomatis.

---

## 1. Struktur Direktori

```text
Stokku-Desktop/
├── main.py                      # Titik masuk aplikasi GUI Tkinter
├── requirements.txt             # Ketergantungan eksternal (pandas)
├── DESIGN.md                    # Spesifikasi desain Dual-Theme Light/Dark WCAG AA
├── app/
│   ├── database/
│   │   └── db_manager.py        # Koneksi SQLite3 WAL, skema tabel, hash PBKDF2, backup/restore
│   ├── services/
│   │   ├── validator.py         # Validasi tipe, rentang angka, format kode, karakter kontrol
│   │   ├── auth_service.py      # Verifikasi PIN, rate-limiting, matriks izin peran (RBAC)
│   │   └── stok_service.py      # Orkestrasi inventaris, mutasi stok, profil gudang
│   ├── reports/
│   │   └── pandas_reporter.py   # Analisis DataFrame Pandas, rekap kategori, ekspor CSV aman
│   ├── ui/
│   │   ├── theme.py             # Token warna Light/Dark, styling ttk, pemuat ikon logo
│   │   ├── login_dialog.py      # Dialog login PIN & dialog ubah PIN
│   │   ├── dialogs.py           # Dialog produk, mutasi stok, & profil gudang
│   │   ├── table_view.py        # Komponen tabel Treeview stok & riwayat mutasi
│   │   └── main_window.py       # Jendela utama, sidebar navigasi, 4 kartu ringkasan, laporan
│   └── utils/
│       └── logger.py            # RotatingFileHandler untuk pencatatan galat aplikasi
├── tests/
│   ├── test_suite.py            # Suite pengujian backend (DB, validasi, auth, service)
│   └── test_pandas_reporter.py  # Suite pengujian laporan Pandas & sanitasi CSV
├── progress_p7/                 # Implementasi & skenario uji Fase 1 (CLI in-memory)
└── docs/                        # Dokumentasi, poster A4, makalah, slide, & aset visual
```

---

## 2. Aliran Ketergantungan Antarmodul

```text
main.py
  └── app/ui/main_window.py (StokkuApp)
        ├── app/ui/login_dialog.py (LoginDialog, UbahPinDialog)
        ├── app/ui/dialogs.py (BarangFormDialog, MutasiDialog, ProfilGudangDialog)
        ├── app/ui/table_view.py (StokTableView, RiwayatTableView)
        ├── app/ui/theme.py (THEMES, terapkan_ttk_style)
        ├── app/reports/pandas_reporter.py (PandasReporter)
        │     └── app/services/stok_service.py
        └── app/services/stok_service.py (StokService)
              ├── app/services/auth_service.py (AuthService)
              ├── app/services/validator.py (ValidationError, validasi_*)
              └── app/database/db_manager.py (DatabaseManager)
```

Aturan batas lapisan:
- Antarmuka (`app/ui/`) tidak mengeksekusi SQL secara langsung; seluruh operasi melewati `StokService`, `AuthService`, atau `PandasReporter`.
- Ketergantungan eksternal hanya `pandas` (dan hanya diimpor di `app/reports/pandas_reporter.py` dengan fallback aman jika belum terpasang).

---

## 3. Skema Basis Data SQLite3 (`stok_gudang.db`)

Basis data berjalan dalam mode **WAL** (`PRAGMA journal_mode = WAL`) dengan `busy_timeout = 5000 ms` dan `PRAGMA foreign_keys = ON`.

| Tabel | Kolom Utama | Fungsi |
| :--- | :--- | :--- |
| `barang` | `id`, `kode_barang` (UNIQUE), `nama_barang`, `kategori`, `satuan`, `harga_beli`, `harga_jual`, `stok`, `min_stok`, `updated_at` | Menyimpan data master produk dan saldo stok fisik terkini |
| `riwayat_transaksi` | `id`, `barang_id` (FK SET NULL, jejak audit terjaga), `kode_barang`, `nama_barang`, `jenis_transaksi` (`MASUK`/`KELUAR`), `jumlah`, `stok_sebelum`, `stok_sesudah`, `pelaku`, `keterangan`, `tanggal`, `harga_beli`, `harga_jual` | Menyimpan jejak audit dan snapshot harga setiap pergerakan stok |
| `pengaturan_akses` | `role` (PK `OWNER`/`KARYAWAN`), `pin_hash`, `updated_at` | Menyimpan hash PIN PBKDF2-HMAC-SHA256 per peran |
| `pengaturan_aplikasi` | `kunci` (PK), `nilai`, `updated_at` | Menyimpan penanda `db_initialized`, `nama_gudang`, dan `nama_owner` |

Seluruh koneksi jangka pendek dikelola menggunakan *context manager* `_buka_koneksi()` atau blok `try ... finally: conn.close()` agar tidak meninggalkan *handle* terbuka (`0 ResourceWarning`).

---

## 4. Desain Keamanan & Validasi

1. **Validasi Masukan (`app/services/validator.py`)**:
   - Menolak `bool`, `float`, dan format pemisah ribuan yang tidak valid (seperti `"10.5"` atau `"10..000"`).
   - Menegakkan batas atas `MAX_HARGA` (`1_000_000_000_000`) dan `MAX_STOK` (`1_000_000_000`).
   - Menolak karakter kontrol (`\n`, `\r`, `\t`) dan membatasi panjang teks (`kode_barang`: 2-20 alfanumerik, `nama_barang`/`nama_gudang`/`nama_owner`: 80, `kategori`/`satuan`: 40, `keterangan`: 150).
2. **Keamanan PIN (`app/database/db_manager.py` & `app/services/auth_service.py`)**:
   - Hashing memakai `hashlib.pbkdf2_hmac("sha256", ..., 120_000)` dengan `secrets.token_hex(16)` sebagai *salt* dan perbandingan konstan `hmac.compare_digest`.
   - Penguncian sementara `30` detik setelah `5` kegagalan beruntun.
3. **Sanitasi Ekspor CSV (`app/reports/pandas_reporter.py`)**:
   - Fungsi `_sanitasi_sel_csv()` menambahkan prefiks `'` pada sel yang diawali `=`, `+`, `-`, `@`, `\t`, atau `\r` untuk mencegah eksekusi formula di aplikasi spreadsheet.

---

## 5. Pengujian Terotomatisasi

Jalankan seluruh pengujian dari direktori root proyek:

```bash
# Suite pengujian backend & laporan (36 test, wajib 0 ResourceWarning)
python3 -W error::ResourceWarning -m unittest discover -s tests -q

# Suite skenario logika Fase 1 (7 kasus uji)
python3 progress_p7/test_skenario.py
```
