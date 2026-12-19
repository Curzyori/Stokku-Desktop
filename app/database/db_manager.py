"""
Modul Manajemen Basis Data SQLite3 Permanen (Pertemuan 10)
PIC: YUKEN VELINO (15260767) - Kelompok 4 Dasar Pemrograman 15.1C.30
"""

# =====================================================================
# GAMBARAN BESAR FILE INI
# Satu-satunya file yang 'berbicara' langsung dengan database SQLite (file
# stok_gudang.db). Isinya perintah SQL: membuat tabel, menyimpan, membaca,
# mengubah, menghapus data, plus backup/restore dan penyimpanan PIN.
#
# Ada 4 tabel:
#   1) barang              : data master barang (kode, nama, harga, stok, ...)
#   2) riwayat_transaksi   : catatan setiap barang masuk/keluar (buku mutasi)
#   3) pengaturan_akses    : PIN Owner & Karyawan (dalam bentuk hash)
#   4) pengaturan_aplikasi : pengaturan bebas, misal nama gudang & nama pemilik
#
# Semua nilai dari luar (input user) dimasukkan ke SQL lewat tanda tanya (?). Ini mencegah
# 'SQL injection' (input jahat yang bisa merusak database).
# =====================================================================
#
# hashlib/hmac/secrets : untuk mengacak (hash) PIN supaya aman
# datetime             : untuk mencatat tanggal & jam transaksi
# contextmanager       : supaya koneksi DB otomatis ditutup setelah dipakai
from contextlib import contextmanager
from datetime import datetime
import hashlib
import hmac
from pathlib import Path
import secrets
import sqlite3

from app.utils.paths import get_data_dir

# [DATABASE] Lokasi file database & PIN bawaan saat aplikasi pertama kali dipakai
# PIN bawaan: Owner = 1234, Karyawan = 0000 (sebaiknya segera diganti)
DEFAULT_DB_PATH = get_data_dir() / "stok_gudang.db"
DEFAULT_PIN_OWNER = "1234"
DEFAULT_PIN_KARYAWAN = "0000"


# Berapa kali proses pengacakan diulang. Makin banyak = makin sulit ditebak hacker.
PBKDF2_ITERATIONS = 200_000


# [LOGIN/ROLE][KEAMANAN] Ubah PIN menjadi HASH (sandi acak satu arah)
# PIN '1234' tidak disimpan apa adanya, tapi jadi teks acak panjang.
# 'salt' = bumbu acak tambahan, supaya PIN sama tetap menghasilkan hash berbeda.
# Format hasil: pbkdf2_sha256$<iterasi>$<salt>$<hash>
def hash_pin(pin: str, role: str, salt: str | None = None) -> str:
    """Menghasilkan hash PBKDF2-HMAC-SHA256 dengan salt acak per peran."""
    salt_hex = salt or secrets.token_hex(16)
    payload = f"stokku-v2:{role.strip().upper()}:{pin.strip()}".encode("utf-8")
    digest = hashlib.pbkdf2_hmac(
        "sha256", payload, bytes.fromhex(salt_hex), PBKDF2_ITERATIONS
    ).hex()
    return f"pbkdf2_sha256${PBKDF2_ITERATIONS}${salt_hex}${digest}"


# [LOGIN/ROLE][KEAMANAN] Cek apakah PIN yang diketik cocok dengan hash tersimpan
# Caranya: PIN yang diketik di-hash ulang dengan salt yang sama, lalu dibandingkan.
# Juga mendukung format lama (SHA-256 biasa) supaya database versi lama tetap bisa login.
def verifikasi_hash_pin(pin: str, role: str, hash_tersimpan: str) -> bool:
    """Memverifikasi PIN terhadap hash PBKDF2 (atau format SHA-256 lama)."""
    if hash_tersimpan.startswith("pbkdf2_sha256$"):
        # Pecah teks hash berdasarkan tanda $ menjadi 4 bagian
        bagian = hash_tersimpan.split("$")
        if len(bagian) != 4:
            return False
        _, iter_str, salt_hex, digest_tersimpan = bagian
        try:
            iterasi = int(iter_str)
            salt_bytes = bytes.fromhex(salt_hex)
        except ValueError:
            return False
        payload = f"stokku-v2:{role.strip().upper()}:{pin.strip()}".encode("utf-8")
        digest_input = hashlib.pbkdf2_hmac(
            "sha256", payload, salt_bytes, iterasi
        ).hex()
        # compare_digest = perbandingan aman dari serangan tebak-waktu (timing attack)
        return hmac.compare_digest(digest_tersimpan, digest_input)

    # Format lama: hash SHA-256 tanpa salt
    payload_lama = f"stokku-v2:{role.strip().upper()}:{pin.strip()}".encode("utf-8")
    return hmac.compare_digest(hash_tersimpan, hashlib.sha256(payload_lama).hexdigest())


# [DATABASE] Tanggal & jam sekarang, format 2026-12-19 14:30:00
def _waktu_sekarang() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


# [DATABASE] Kelas pengelola database
class DatabaseManager:
    """Pengelola koneksi dan kueri SQLite3 untuk Stokku Desktop."""

    def __init__(self, db_path: str | Path = DEFAULT_DB_PATH) -> None:
        self.db_path = Path(db_path)

    # [DATABASE] Buka koneksi ke file database
    # row_factory = Row -> hasil query bisa diakses pakai nama kolom: row['stok']
    # busy_timeout -> tunggu sampai 5 detik kalau database sedang dipakai proses lain
    # foreign_keys -> aktifkan aturan relasi antar tabel
    def get_connection(self) -> sqlite3.Connection:
        """Membuka koneksi SQLite dengan Row factory, timeout sibuk, dan foreign key aktif."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA busy_timeout = 5000")
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    # Pembuka koneksi yang otomatis menutup koneksi setelah blok 'with' selesai
    @contextmanager
    def _buka_koneksi(self):
        conn = self.get_connection()
        try:
            yield conn
        finally:
            conn.close()

    # [DATABASE] Membuat tabel-tabel saat aplikasi pertama kali dijalankan
    # 'CREATE TABLE IF NOT EXISTS' = buat tabel hanya jika belum ada,
    # jadi aman dipanggil setiap kali aplikasi dibuka.
    def init_db(self) -> None:
        """Membuat skema tabel basis data serta pengaturan bawaan aplikasi."""
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        sekarang = _waktu_sekarang()

        with self._buka_koneksi() as conn:
            # WAL = mode penulisan yang lebih tahan crash & lebih cepat
            conn.execute("PRAGMA journal_mode = WAL")
            # TABEL barang: kode_barang UNIQUE (tidak boleh kembar),
            # harga & stok berupa INTEGER (angka bulat, Rupiah tanpa desimal)
            conn.execute(
                """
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
                )
                """
            )
            # TABEL riwayat_transaksi (buku mutasi):
            #   jenis_transaksi hanya boleh 'MASUK'/'KELUAR', jumlah harus > 0 (CHECK).
            #   stok_sebelum & stok_sesudah dicatat supaya jejaknya jelas.
            #   harga_beli & harga_jual disimpan sebagai 'foto' harga SAAT transaksi terjadi.
            #   ON DELETE SET NULL: kalau barang dihapus, riwayatnya TETAP ADA (untuk audit).
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS riwayat_transaksi (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    barang_id INTEGER,
                    kode_barang TEXT NOT NULL,
                    nama_barang TEXT NOT NULL,
                    jenis_transaksi TEXT NOT NULL CHECK(jenis_transaksi IN ('MASUK', 'KELUAR')),
                    jumlah INTEGER NOT NULL CHECK(jumlah > 0),
                    stok_sebelum INTEGER NOT NULL,
                    stok_sesudah INTEGER NOT NULL,
                    pelaku TEXT NOT NULL CHECK(pelaku IN ('OWNER', 'KARYAWAN')),
                    keterangan TEXT,
                    tanggal TEXT NOT NULL,
                    harga_beli INTEGER NOT NULL DEFAULT 0,
                    harga_jual INTEGER NOT NULL DEFAULT 0,
                    FOREIGN KEY (barang_id) REFERENCES barang (id) ON DELETE SET NULL
                )
                """
            )
            # MIGRASI (penyesuaian database versi lama):
            # kalau tabel riwayat lama belum punya kolom harga_beli/harga_jual, tambahkan.
            kolom_riwayat = {
                r["name"]
                for r in conn.execute("PRAGMA table_info(riwayat_transaksi)").fetchall()
            }
            if "harga_beli" not in kolom_riwayat:
                conn.execute(
                    "ALTER TABLE riwayat_transaksi ADD COLUMN harga_beli INTEGER NOT NULL DEFAULT 0"
                )
            if "harga_jual" not in kolom_riwayat:
                conn.execute(
                    "ALTER TABLE riwayat_transaksi ADD COLUMN harga_jual INTEGER NOT NULL DEFAULT 0"
                )
            # MIGRASI: database versi lama memakai 'ON DELETE CASCADE' (riwayat ikut terhapus
            # saat barang dihapus). Di sini tabel dibuat ulang dengan 'ON DELETE SET NULL'
            # lalu semua data lama disalin, supaya riwayat tidak hilang.
            ddl_riwayat = conn.execute(
                "SELECT sql FROM sqlite_master WHERE type='table' AND name='riwayat_transaksi'"
            ).fetchone()
            if ddl_riwayat and "ON DELETE CASCADE" in str(ddl_riwayat["sql"]).upper():
                conn.execute("PRAGMA foreign_keys = OFF")
                conn.execute(
                    """
                    CREATE TABLE riwayat_transaksi_baru (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        barang_id INTEGER,
                        kode_barang TEXT NOT NULL,
                        nama_barang TEXT NOT NULL,
                        jenis_transaksi TEXT NOT NULL CHECK(jenis_transaksi IN ('MASUK', 'KELUAR')),
                        jumlah INTEGER NOT NULL CHECK(jumlah > 0),
                        stok_sebelum INTEGER NOT NULL,
                        stok_sesudah INTEGER NOT NULL,
                        pelaku TEXT NOT NULL CHECK(pelaku IN ('OWNER', 'KARYAWAN')),
                        keterangan TEXT,
                        tanggal TEXT NOT NULL,
                        harga_beli INTEGER NOT NULL DEFAULT 0,
                        harga_jual INTEGER NOT NULL DEFAULT 0,
                        FOREIGN KEY (barang_id) REFERENCES barang (id) ON DELETE SET NULL
                    )
                    """
                )
                conn.execute(
                    """
                    INSERT INTO riwayat_transaksi_baru (
                        id, barang_id, kode_barang, nama_barang, jenis_transaksi,
                        jumlah, stok_sebelum, stok_sesudah, pelaku, keterangan,
                        tanggal, harga_beli, harga_jual
                    )
                    SELECT
                        id, barang_id, kode_barang, nama_barang, jenis_transaksi,
                        jumlah, stok_sebelum, stok_sesudah, pelaku, keterangan,
                        tanggal, harga_beli, harga_jual
                    FROM riwayat_transaksi
                    """
                )
                conn.execute("DROP TABLE riwayat_transaksi")
                conn.execute("ALTER TABLE riwayat_transaksi_baru RENAME TO riwayat_transaksi")
                conn.execute("PRAGMA foreign_keys = ON")
            # TABEL pengaturan_akses: menyimpan hash PIN per peran
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS pengaturan_akses (
                    role TEXT PRIMARY KEY CHECK(role IN ('OWNER', 'KARYAWAN')),
                    pin_hash TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )
            # TABEL pengaturan_aplikasi: pasangan kunci-nilai (nama_gudang, nama_owner, ...)
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS pengaturan_aplikasi (
                    kunci TEXT PRIMARY KEY,
                    nilai TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )

            # Isi data awal. 'INSERT OR IGNORE' = masukkan hanya kalau belum ada,
            # jadi PIN/profil yang sudah diubah user tidak tertimpa kembali.
            conn.execute(
                "INSERT OR IGNORE INTO pengaturan_akses (role, pin_hash, updated_at) VALUES (?, ?, ?)",
                ("OWNER", hash_pin(DEFAULT_PIN_OWNER, "OWNER"), sekarang),
            )
            conn.execute(
                "INSERT OR IGNORE INTO pengaturan_akses (role, pin_hash, updated_at) VALUES (?, ?, ?)",
                ("KARYAWAN", hash_pin(DEFAULT_PIN_KARYAWAN, "KARYAWAN"), sekarang),
            )
            conn.execute(
                "INSERT OR IGNORE INTO pengaturan_aplikasi (kunci, nilai, updated_at) VALUES (?, ?, ?)",
                ("nama_gudang", "Gudang UMKM", sekarang),
            )
            conn.execute(
                "INSERT OR IGNORE INTO pengaturan_aplikasi (kunci, nilai, updated_at) VALUES (?, ?, ?)",
                ("nama_owner", "Pemilik Usaha", sekarang),
            )
            conn.execute(
                "INSERT OR IGNORE INTO pengaturan_aplikasi (kunci, nilai, updated_at) VALUES (?, ?, ?)",
                ("db_initialized", "1", sekarang),
            )
            # commit = simpan permanen semua perubahan di atas
            conn.commit()

    # [DATABASE] Ambil semua barang (dipakai tabel utama & fitur pencarian)
    # Kalau ada kata kunci, cari yang kode ATAU namanya mengandung kata itu (LIKE %kata%).
    def get_semua_barang(self, kata_kunci: str = "") -> list[dict]:
        """Mengambil daftar barang, opsional disaring berdasarkan kode atau nama."""
        kunci = kata_kunci.strip()
        with self._buka_koneksi() as conn:
            if kunci:
                pola = f"%{kunci}%"
                rows = conn.execute(
                    """
                    SELECT * FROM barang
                    WHERE kode_barang LIKE ? OR nama_barang LIKE ?
                    ORDER BY id ASC
                    """,
                    (pola, pola),
                ).fetchall()
            else:
                rows = conn.execute("SELECT * FROM barang ORDER BY id ASC").fetchall()
            return [dict(row) for row in rows]

    # [DATABASE] Ambil 1 barang berdasarkan ID; None kalau tidak ada
    def get_barang_by_id(self, barang_id: int) -> dict | None:
        """Mengambil satu data barang berdasarkan ID."""
        with self._buka_koneksi() as conn:
            row = conn.execute("SELECT * FROM barang WHERE id = ?", (barang_id,)).fetchone()
            return dict(row) if row else None

    # [DATABASE] Ambil 1 barang berdasarkan kode (huruf besar/kecil dianggap sama)
    def get_barang_by_kode(self, kode_barang: str) -> dict | None:
        """Mengambil satu data barang berdasarkan kode (case-insensitive)."""
        kode = kode_barang.strip().upper()
        with self._buka_koneksi() as conn:
            row = conn.execute(
                "SELECT * FROM barang WHERE UPPER(kode_barang) = ?", (kode,)
            ).fetchone()
            return dict(row) if row else None

    # [DATABASE][BARANG] Simpan barang baru
    # Kalau stok awal > 0, otomatis dicatat juga sebagai transaksi MASUK
    # berketerangan 'Pendaftaran Produk Baru' (supaya stok awal punya jejak).
    def tambah_barang(self, data: dict, pelaku: str = "OWNER") -> int:
        """Menambahkan barang baru dan mencatat saldo awal bila stok > 0."""
        sekarang = _waktu_sekarang()
        kode = str(data["kode_barang"]).strip().upper()
        stok_awal = int(data.get("stok", 0))
        pelaku_bersih = pelaku.strip().upper()

        conn = self.get_connection()
        try:
            cur = conn.execute(
                """
                INSERT INTO barang (
                    kode_barang, nama_barang, kategori, satuan,
                    harga_beli, harga_jual, stok, min_stok, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    kode,
                    data["nama_barang"],
                    data["kategori"],
                    data["satuan"],
                    int(data["harga_beli"]),
                    int(data["harga_jual"]),
                    stok_awal,
                    int(data.get("min_stok", 5)),
                    sekarang,
                ),
            )
            # lastrowid = ID otomatis yang baru saja diberikan database ke barang ini
            barang_id = cur.lastrowid

            if stok_awal > 0:
                conn.execute(
                    """
                    INSERT INTO riwayat_transaksi (
                        barang_id, kode_barang, nama_barang, jenis_transaksi,
                        jumlah, stok_sebelum, stok_sesudah, pelaku, keterangan,
                        tanggal, harga_beli, harga_jual
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        barang_id,
                        kode,
                        data["nama_barang"],
                        "MASUK",
                        stok_awal,
                        0,
                        stok_awal,
                        pelaku_bersih,
                        "Pendaftaran Produk Baru",
                        sekarang,
                        int(data["harga_beli"]),
                        int(data["harga_jual"]),
                    ),
                )

            # Simpan permanen. Kalau gagal di tengah jalan, rollback = batalkan semua
            conn.commit()
            return int(barang_id)
        # IntegrityError muncul kalau kode_barang sudah ada (melanggar UNIQUE)
        except sqlite3.IntegrityError as err:
            conn.rollback()
            raise ValueError(f"Kode barang '{kode}' sudah terdaftar.") from err
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    # [DATABASE][BARANG] Ubah data barang. Kolom STOK sengaja TIDAK ikut diubah,
    # karena perubahan stok wajib lewat transaksi mutasi.
    def update_barang(self, barang_id: int, data: dict) -> bool:
        """Memperbarui atribut master barang tanpa mengubah stok fisik secara langsung."""
        sekarang = _waktu_sekarang()
        conn = self.get_connection()
        try:
            cur = conn.execute(
                """
                UPDATE barang
                SET nama_barang = ?,
                    kategori = ?,
                    satuan = ?,
                    harga_beli = ?,
                    harga_jual = ?,
                    min_stok = ?,
                    updated_at = ?
                WHERE id = ?
                """,
                (
                    data["nama_barang"],
                    data["kategori"],
                    data["satuan"],
                    int(data["harga_beli"]),
                    int(data["harga_jual"]),
                    int(data.get("min_stok", 5)),
                    sekarang,
                    barang_id,
                ),
            )
            conn.commit()
            # rowcount > 0 artinya ada baris yang benar-benar terubah (ID ditemukan)
            return cur.rowcount > 0
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    # [DATABASE][BARANG] Hapus barang. Riwayat mutasinya tetap disimpan (audit).
    def hapus_barang(self, barang_id: int) -> bool:
        """Menghapus barang berdasarkan ID sambil mempertahankan jejak riwayat mutasi untuk audit."""
        conn = self.get_connection()
        try:
            cur = conn.execute("DELETE FROM barang WHERE id = ?", (barang_id,))
            conn.commit()
            return cur.rowcount > 0
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    # [DATABASE][MUTASI][KEUANGAN] INTI TRANSAKSI MUTASI STOK
    # Dalam SATU transaksi database (atomik = semua berhasil atau semua batal):
    #   1) baca stok sekarang (stok_sebelum)
    #   2) hitung stok baru:
    #        KELUAR -> stok_sesudah = stok_sebelum - jumlah  (ditolak jika jadi minus)
    #        MASUK  -> stok_sesudah = stok_sebelum + jumlah
    #   3) update stok di tabel barang
    #   4) tulis catatan ke tabel riwayat_transaksi (termasuk harga saat itu)
    def catat_mutasi(
        self,
        barang_id: int,
        jenis: str,
        kuantitas: int,
        pelaku: str,
        keterangan: str = "",
    ) -> dict:
        """Mencatat mutasi MASUK atau KELUAR dalam satu transaksi atomik."""
        jenis_bersih = jenis.strip().upper()
        pelaku_bersih = pelaku.strip().upper()
        # Pemeriksaan lapis kedua (cadangan) meski sudah divalidasi di service
        if jenis_bersih not in ("MASUK", "KELUAR"):
            raise ValueError("Jenis transaksi harus 'MASUK' atau 'KELUAR'.")
        if kuantitas <= 0:
            raise ValueError("Kuantitas mutasi harus lebih dari 0.")

        sekarang = _waktu_sekarang()
        conn = self.get_connection()
        try:
            row = conn.execute("SELECT * FROM barang WHERE id = ?", (barang_id,)).fetchone()
            if row is None:
                raise ValueError("Barang tidak ditemukan di basis data.")

            # [P04-Percabangan] Tentukan stok baru berdasarkan jenis transaksi
            stok_sebelum = int(row["stok"])
            if jenis_bersih == "KELUAR":
                # ANTI-MINUS lapis terakhir di database
                if kuantitas > stok_sebelum:
                    raise ValueError(
                        f"Stok tidak mencukupi. Sisa stok fisik saat ini: "
                        f"{stok_sebelum} {row['satuan']}."
                    )
                # P03 operator: pengurangan stok
                stok_sesudah = stok_sebelum - kuantitas
                ket_default = "Penjualan Toko"
            else:
                # P03 operator: penambahan stok
                stok_sesudah = stok_sebelum + kuantitas
                ket_default = "Pasokan Pemasok"

            # Kalau keterangan dikosongkan, pakai keterangan default (Penjualan Toko / Pasokan Pemasok)
            ket_bersih = keterangan.strip() if keterangan and keterangan.strip() else ket_default

            # [KEUANGAN] 'Snapshot' harga: simpan harga beli & jual saat transaksi terjadi.
            # Jadi kalau harga barang naik besok, laporan transaksi lama tetap pakai harga lama.
            harga_beli_snap = int(row["harga_beli"])
            harga_jual_snap = int(row["harga_jual"])

            conn.execute(
                "UPDATE barang SET stok = ?, updated_at = ? WHERE id = ?",
                (stok_sesudah, sekarang, barang_id),
            )
            conn.execute(
                """
                INSERT INTO riwayat_transaksi (
                    barang_id, kode_barang, nama_barang, jenis_transaksi,
                    jumlah, stok_sebelum, stok_sesudah, pelaku, keterangan,
                    tanggal, harga_beli, harga_jual
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    barang_id,
                    row["kode_barang"],
                    row["nama_barang"],
                    jenis_bersih,
                    kuantitas,
                    stok_sebelum,
                    stok_sesudah,
                    pelaku_bersih,
                    ket_bersih,
                    sekarang,
                    harga_beli_snap,
                    harga_jual_snap,
                ),
            )
            conn.commit()
            # Kembalikan ringkasan transaksi untuk ditampilkan sebagai pesan sukses
            return {
                "barang_id": barang_id,
                "kode_barang": row["kode_barang"],
                "nama_barang": row["nama_barang"],
                "satuan": row["satuan"],
                "jenis_transaksi": jenis_bersih,
                "jumlah": kuantitas,
                "stok_sebelum": stok_sebelum,
                "stok_sesudah": stok_sesudah,
                "pelaku": pelaku_bersih,
                "keterangan": ket_bersih,
                "tanggal": sekarang,
                "harga_beli": harga_beli_snap,
                "harga_jual": harga_jual_snap,
            }
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    # [DATABASE][MUTASI] Ambil riwayat mutasi, terbaru di atas (ORDER BY id DESC)
    def get_riwayat_mutasi(self, filter_jenis: str = "SEMUA") -> list[dict]:
        """Mengambil riwayat transaksi mutasi dengan filter jenis opsional."""
        jenis = filter_jenis.strip().upper()
        with self._buka_koneksi() as conn:
            if jenis in ("MASUK", "KELUAR"):
                rows = conn.execute(
                    """
                    SELECT * FROM riwayat_transaksi
                    WHERE jenis_transaksi = ?
                    ORDER BY id DESC
                    """,
                    (jenis,),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM riwayat_transaksi ORDER BY id DESC"
                ).fetchall()
            return [dict(row) for row in rows]

    # [DATABASE][LOGIN/ROLE] Ambil hash PIN suatu peran
    def get_pin_hash(self, role: str) -> str | None:
        """Mengambil hash PIN tersimpan untuk peran tertentu."""
        role_bersih = role.strip().upper()
        with self._buka_koneksi() as conn:
            row = conn.execute(
                "SELECT pin_hash FROM pengaturan_akses WHERE role = ?",
                (role_bersih,),
            ).fetchone()
            return str(row["pin_hash"]) if row else None

    # [DATABASE][LOGIN/ROLE] Simpan hash PIN baru
    def update_pin_hash(self, role: str, pin_hash: str) -> bool:
        """Memperbarui hash PIN untuk peran tertentu."""
        role_bersih = role.strip().upper()
        sekarang = _waktu_sekarang()
        conn = self.get_connection()
        try:
            cur = conn.execute(
                "UPDATE pengaturan_akses SET pin_hash = ?, updated_at = ? WHERE role = ?",
                (pin_hash, sekarang, role_bersih),
            )
            conn.commit()
            return cur.rowcount > 0
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    # [DATABASE] Baca satu pengaturan berdasarkan kunci, kalau tidak ada pakai default
    def get_pengaturan(self, kunci: str, default: str = "") -> str:
        """Mengambil nilai pengaturan aplikasi berdasarkan kunci."""
        kunci_bersih = kunci.strip()
        with self._buka_koneksi() as conn:
            row = conn.execute(
                "SELECT nilai FROM pengaturan_aplikasi WHERE kunci = ?",
                (kunci_bersih,),
            ).fetchone()
            return str(row["nilai"]) if row else default

    # [DATABASE] Simpan/timpa satu pengaturan (INSERT OR REPLACE)
    def set_pengaturan(self, kunci: str, nilai: str) -> None:
        """Menyimpan atau memperbarui nilai pengaturan aplikasi."""
        kunci_bersih = kunci.strip()
        nilai_bersih = nilai.strip()
        sekarang = _waktu_sekarang()
        with self._buka_koneksi() as conn:
            conn.execute(
                "INSERT OR REPLACE INTO pengaturan_aplikasi (kunci, nilai, updated_at) VALUES (?, ?, ?)",
                (kunci_bersih, nilai_bersih, sekarang),
            )
            conn.commit()

    # [DATABASE][PROFIL] Ambil nama gudang & pemilik
    def get_profil_gudang(self) -> dict[str, str]:
        """Mengambil profil gudang (nama gudang dan nama owner)."""
        return {
            "nama_gudang": self.get_pengaturan("nama_gudang", "Gudang UMKM"),
            "nama_owner": self.get_pengaturan("nama_owner", "Pemilik Usaha"),
        }

    # [DATABASE][PROFIL] Simpan nama gudang & pemilik
    def update_profil_gudang(self, nama_gudang: str, nama_owner: str) -> None:
        """Memperbarui profil gudang (nama gudang dan nama owner)."""
        sekarang = _waktu_sekarang()
        with self._buka_koneksi() as conn:
            conn.execute(
                "INSERT OR REPLACE INTO pengaturan_aplikasi (kunci, nilai, updated_at) VALUES (?, ?, ?)",
                ("nama_gudang", nama_gudang.strip(), sekarang),
            )
            conn.execute(
                "INSERT OR REPLACE INTO pengaturan_aplikasi (kunci, nilai, updated_at) VALUES (?, ?, ?)",
                ("nama_owner", nama_owner.strip(), sekarang),
            )
            conn.commit()

    # [DATABASE][BACKUP] Salin seluruh database ke file cadangan
    # Memakai fitur backup bawaan SQLite agar salinannya utuh walau DB sedang dipakai.
    def backup_database(self, path_tujuan: str | Path) -> Path:
        """Membuat salinan cadangan basis data secara konsisten memakai API backup SQLite."""
        tujuan = Path(path_tujuan)
        tujuan.parent.mkdir(parents=True, exist_ok=True)
        src = self.get_connection()
        dst = sqlite3.connect(tujuan)
        try:
            src.backup(dst)
            return tujuan
        finally:
            dst.close()
            src.close()

    # [DATABASE][BACKUP] Pulihkan database dari file cadangan
    # Pengaman: file harus SQLite valid dan memiliki tabel inti Stokku
    # (barang, riwayat_transaksi, pengaturan_akses). Kalau tidak, ditolak.
    # Setelah dipulihkan, init_db() dijalankan untuk melengkapi tabel/migrasi.
    def restore_database(self, path_sumber: str | Path) -> None:
        """Memulihkan basis data dari berkas cadangan SQLite yang valid."""
        sumber = Path(path_sumber)
        if not sumber.is_file():
            raise ValueError("Berkas cadangan tidak ditemukan.")

        src = sqlite3.connect(sumber)
        try:
            # Kumpulkan nama-nama tabel yang ada di file cadangan
            tabel = {
                row[0]
                for row in src.execute(
                    "SELECT name FROM sqlite_master WHERE type='table'"
                ).fetchall()
            }
            wajib = {"barang", "riwayat_transaksi", "pengaturan_akses"}
            # issubset = apakah semua tabel wajib ada di file cadangan?
            if not wajib.issubset(tabel):
                raise ValueError(
                    "Berkas bukan cadangan Stokku Desktop yang valid."
                )

            dst = self.get_connection()
            try:
                src.backup(dst)
                dst.commit()
            finally:
                dst.close()
        except sqlite3.DatabaseError as err:
            raise ValueError(
                "Berkas cadangan rusak atau bukan basis data SQLite yang valid."
            ) from err
        finally:
            src.close()
        self.init_db()
