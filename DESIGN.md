# DESIGN.md - Sistem Desain Stokku Desktop

Dokumen ini menjadi sumber arah visual dan UX untuk antarmuka desktop Tkinter (`app/ui/`) serta poster proyek (`docs/poster/`). Seluruh keputusan desain mengikuti prinsip **antislop** (setiap elemen punya alasan fungsional, kontras terukur WCAG AA, bebas dekorasi generik AI).

---

## 1. Identitas & Arah Visual

- **Karakter:** *Industrial Utilitarian* (alat kerja gudang harian yang tegas, tenang, cepat dipindai mata, dan langsung dipahami staf toko dalam hitungan detik).
- **Dial:** `ENERGY 2 / RHYTHM 2 / MOTION 1`
  - **ENERGY 2:** Seimbang, fokus pada keterbacaan angka stok dan tombol aksi utama.
  - **RHYTHM 2:** Struktur konsisten dengan pemisahan jelas antara navigasi sidebar, strip metrik, dan tabel kerja.
  - **MOTION 1:** Tanpa animasi dekoratif; hanya respons langsung pada hover, fokus keyboard, dan pergantian tema.
- **Anti-Pattern yang Ditolak:**
  - Tidak memakai gradien biru-ungu AI, efek blur/glassmorphism, atau bayangan mengambang di setiap kotak.
  - Tidak memakai label ALL-CAPS dengan jarak huruf lebar sebagai hiasan, tidak memakai emoji di tombol/judul, dan tidak memakai karakter *em dash*.
  - Tidak menyamakan gaya poster dengan kotak penuh; poster harus lega dan fokus pada satu tangkapan layar utama aplikasi.

---

## 2. Sistem Warna Dual-Theme (Terverifikasi WCAG AA >= 4.5:1)

Seluruh pasangan warna dibatasi pada **2 warna inti netral + 1 warna brand (Deep Forest Pine) + 1 aksen aksi (Signal Orange)** serta warna semantik status gudang.

### A. Light Mode (Default Siang / Ruang Terang)

| Token | Hex | Peran & Alasan Satu Baris (R-31) |
| :--- | :--- | :--- |
| `canvas` | `#F4F6F8` | Latar kerja abu-dingin netral agar mata tidak silau saat menatap layar seharian. |
| `surface` | `#FFFFFF` | Permukaan tabel, kartu ringkasan, dan dialog agar baris data kontras tajam. |
| `surface_alt` | `#F9FAFB` | Baris selang-seling tabel untuk membantu mata melacak baris panjang. |
| `border` | `#DCE1E7` | Garis pemisah tipis agar struktur area kerja tegas tanpa memakai bayangan. |
| `ink` | `#111827` | Teks utama (rasio `16.37:1` di atas `canvas`). |
| `ink_muted` | `#4B5563` | Teks sekunder dan label kolom (rasio `7.56:1` di atas `surface`). |
| `brand` | `#14532D` | Warna brand *Deep Forest Pine* untuk header sidebar dan tombol primer seperti `+ Barang Masuk` (`9.11:1` dengan teks `#FFFFFF`). |
| `brand_hover` | `#166534` | Umpan balik hover yang terukur pada tombol primer. |
| `accent` | `#C2410C` | Warna aksen tunggal *Signal Orange* untuk aksi pengeluaran stok `- Barang Keluar` agar tidak tertukar dengan masuk (`5.18:1` dengan teks `#FFFFFF`). |
| `kritis_fg` / `kritis_bg` | `#991B1B` / `#FEF2F2` | Penanda stok di bawah batas minimum (`7.60:1`). |
| `aman_fg` / `aman_bg` | `#065F46` / `#ECFDF5` | Penanda stok aman dan mutasi masuk (`7.29:1`). |
| `keluar_fg` / `keluar_bg` | `#92400E` / `#FFFBEB` | Penanda mutasi keluar di tabel riwayat (`6.84:1`). |

### B. Dark Mode (Kerja Malam / Gudang Redup)

| Token | Hex | Peran & Alasan Satu Baris (R-31) |
| :--- | :--- | :--- |
| `canvas` | `#0F1419` | Latar gelap slate-charcoal (bukan hitam pekat) agar nyaman di ruangan redup. |
| `surface` | `#182026` | Permukaan kartu, sidebar, dan tabel yang terangkat satu tingkat dari latar. |
| `surface_alt` | `#212B34` | Baris selang-seling tabel dan panel terangkat untuk hierarki tanpa bayangan. |
| `border` | `#2D3945` | Garis tepi halus pemisah komponen pada permukaan gelap. |
| `ink` | `#F3F4F6` | Teks utama kontras tinggi (rasio `16.82:1` di atas `canvas`). |
| `ink_muted` | `#9CA3AF` | Teks sekunder dan label kolom (rasio `6.50:1` di atas `surface`). |
| `brand` | `#15803D` | Warna tombol primer *Pine* versi gelap (`5.02:1` dengan teks `#FFFFFF`). |
| `brand_graphic` | `#22C55E` | Aksen garis/indikator aktif di sidebar gelap agar tetap terbaca jelas. |
| `accent` | `#C2410C` | Warna aksen tunggal untuk aksi `- Barang Keluar` (`5.18:1` dengan teks `#FFFFFF`). |
| `kritis_fg` / `kritis_bg` | `#FCA5A5` / `#3B181C` | Penanda stok kritis pada permukaan gelap (`8.30:1`). |
| `aman_fg` / `aman_bg` | `#6EE7B7` / `#102F24` | Penanda stok aman dan mutasi masuk (`9.47:1`). |
| `keluar_fg` / `keluar_bg` | `#FCD34D` / `#362612` | Penanda mutasi keluar pada mode gelap (`10.09:1`). |

**Aturan Tema (R-34):** Pengguna dapat beralih **Terang / Gelap** langsung dari tombol di footer sidebar, dan seluruh jendela, `ttk.Treeview`, kartu, serta dialog aktif wajib mengikuti tema secara konsisten tanpa teks yang menyatu dengan latar.

---

## 3. Tipografi

- **Antarmuka & Judul (`UI Sans`):** `Noto Sans` (atau `Segoe UI` di Windows, `DejaVu Sans` sebagai cadangan). Dipilih karena netral, bersih di layar desktop, dan seragam di Linux maupun Windows.
- **Data Numerik & Kode (`Tabular Mono`):** `DejaVu Sans Mono` khusus untuk kode barang (`ATK01`), jumlah stok, batas minimum, dan nominal Rupiah agar angka lurus sejajar secara vertikal saat memindai tabel.
- **Aturan Penulisan:** Gunakan *sentence case* alami pada tombol, label, dan pesan error. Hindari teks ALL-CAPS panjang dan hindari pesan yang menyalahkan pengguna.

---

## 4. Arsitektur UX Aplikasi Stok Barang (`app/ui/`)

Tata letak dirancang agar pemilik toko maupun staf baru langsung paham alur kerja tanpa membaca panduan:

```text
+--------------------+----------------------------------------------------------+
| SIDEBAR (220px)    | HEADER HALAMAN + STRIP METRIK RINGKAS                    |
|                    |                                                          |
| [Logo Stokku]      | [ Cari kode/nama... ]  [ Semua | Kritis Saja ]          |
| Stokku Desktop     | [+ Barang Masuk] [- Barang Keluar] | [Tambah] [Ubah] [Hapus]
|                    |                                                          |
| > Stok Barang      | +------------------------------------------------------+ |
|   Riwayat Mutasi   | | Kode | Nama Barang | Kategori | ... | Stok | Status  | |
|   Laporan & Backup | | ...  | ...         | ...      | ... | ...  | ...     | |
|                    | +------------------------------------------------------+ |
| ------------------ |                                                          |
| [Mode: Gelap/Terang| Status bar: "Menampilkan 3 produk (1 perlu restock)"     |
| Peran: OWNER       |                                                          |
| [Ubah PIN]         |                                                          |
| [Ganti Akun]       |                                                          |
+--------------------+----------------------------------------------------------+
```

1. **Sidebar Kiri 1-Klik:** Memisahkan navigasi utama (**Stok Barang**, **Riwayat Mutasi**, **Laporan & Backup** khusus Owner) dari area kerja tabel agar area tabel lebih luas.
2. **Pemisahan Aksi Harian vs Master Data:**
   - **Aksi Harian** (`+ Barang Masuk` warna hijau pine, `- Barang Keluar` warna oranye aksen) diletakkan menonjol di kiri atas tabel karena paling sering dipakai staf.
   - **Master Data Owner** (`Tambah Produk`, `Ubah`, `Hapus`) dikelompokkan rapi di kanan (disembunyikan untuk `Karyawan`).
3. **Filter Cepat Stok Kritis:** Toggle 1-klik (`Semua` | `Stok Kritis Saja`) di sebelah kolom pencarian agar operator langsung melihat barang yang harus segera dipesan ulang.
4. **Kepatuhan States & Keyboard (R-27, R-32):**
   - Semua dialog mendukung `Enter` untuk simpan dan `Escape` untuk batal, dengan tinggi adaptif agar tombol tidak pernah terpotong.
   - *Empty state* selalu menjelaskan penyebab (misal hasil pencarian kosong atau tidak ada barang kritis) dan tindakan lanjutnya.

---

## 5. Arah Redesign Poster A4 (`docs/poster/`)

Poster sebelumnya terlalu padat kotak dan terasa penuh. Redesign poster mengikuti prinsip **satu titik fokus + ruang napas ~55%**:

1. **Struktur 4 Zona Sederhana:**
   - **Atas:** Logo UBSI + logo baru Stokku Desktop + identitas mata kuliah (`Dasar Pemrograman 894 | 15.1C.30`).
   - **Hero:** Judul `Stokku Desktop` + 1 kalimat jelas fungsi aplikasi.
   - **Tengah (Titik Fokus Tunggal):** 1 tangkapan layar besar antarmuka baru (atau perbandingan ringkas Light/Dark) tanpa menumpuk banyak kotak kecil.
   - **Bawah:** Maksimal 3 poin inti (Offline SQLite3, Kontrol Akses PIN Owner/Karyawan, Anti-Stok Minus & Ekspor Pandas) + footer identitas Kelompok 4 (Yuken, Mahardika, Renkyna) & Dosen Pengampu (`Ali Mustopa, M.Kom`).
2. **Palet Poster:** Mengikuti palet Light Mode `#F4F6F8` / `#FFFFFF` / `#14532D` / `#C2410C` agar ramah cetak di kertas A4 tanpa blok warna gelap yang boros tinta.
