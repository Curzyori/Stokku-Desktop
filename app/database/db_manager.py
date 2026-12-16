"""
Modul Manajemen Basis Data SQLite3 Permanen (Pertemuan 10)
PIC: YUKEN VELINO (15260767) - Kelompok 4 Dasar Pemrograman 15.1C.30
"""

from contextlib import contextmanager
from datetime import datetime
import hashlib
import hmac
from pathlib import Path
import secrets
import sqlite3

DEFAULT_DB_PATH = Path(__file__).resolve().parents[2] / "stok_gudang.db"
DEFAULT_PIN_OWNER = "1234"
DEFAULT_PIN_KARYAWAN = "0000"

DATA_AWAL = [
    {
        "kode_barang": "ATK01",
        "nama_barang": "Buku Tulis Kiky 38 Lembar",
        "kategori": "ATK",
        "satuan": "Pcs",
        "harga_beli": 3500,
        "harga_jual": 5000,
        "stok": 15,
        "min_stok": 5,
    },
    {
        "kode_barang": "ATK02",
        "nama_barang": "Pulpen Faster C600 Hitam",
        "kategori": "ATK",
        "satuan": "Pcs",
        "harga_beli": 2500,
        "harga_jual": 3500,
        "stok": 4,
        "min_stok": 5,
    },
    {
        "kode_barang": "KRT01",
        "nama_barang": "Kertas HVS Sinar Dunia A4 75gr",
        "kategori": "Kertas",
        "satuan": "Rim",
        "harga_beli": 42000,
        "harga_jual": 48000,
        "stok": 10,
        "min_stok": 3,
    },
]


PBKDF2_ITERATIONS = 200_000


def hash_pin(pin: str, role: str, salt: str | None = None) -> str:
    """Menghasilkan hash PBKDF2-HMAC-SHA256 dengan salt acak per peran."""
    salt_hex = salt or secrets.token_hex(16)
    payload = f"stokku-v2:{role.strip().upper()}:{pin.strip()}".encode("utf-8")
    digest = hashlib.pbkdf2_hmac(
        "sha256", payload, bytes.fromhex(salt_hex), PBKDF2_ITERATIONS
    ).hex()
    return f"pbkdf2_sha256${PBKDF2_ITERATIONS}${salt_hex}${digest}"


def verifikasi_hash_pin(pin: str, role: str, hash_tersimpan: str) -> bool:
    """Memverifikasi PIN terhadap hash PBKDF2 (atau format SHA-256 lama)."""
    if hash_tersimpan.startswith("pbkdf2_sha256$"):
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
        return hmac.compare_digest(digest_tersimpan, digest_input)

    payload_lama = f"stokku-v2:{role.strip().upper()}:{pin.strip()}".encode("utf-8")
    return hmac.compare_digest(hash_tersimpan, hashlib.sha256(payload_lama).hexdigest())


def _waktu_sekarang() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


class DatabaseManager:
    """Pengelola koneksi dan kueri SQLite3 untuk Stokku Desktop."""

    def __init__(self, db_path: str | Path = DEFAULT_DB_PATH) -> None:
        self.db_path = Path(db_path)

    def get_connection(self) -> sqlite3.Connection:
        """Membuka koneksi SQLite dengan Row factory, timeout sibuk, dan foreign key aktif."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA busy_timeout = 5000")
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    @contextmanager
    def _buka_koneksi(self):
        conn = self.get_connection()
        try:
            yield conn
        finally:
            conn.close()

    def init_db(self, seed_awal: bool = True) -> None:
        """Membuat skema tabel dan mengisi data awal bila basis data masih kosong."""
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        sekarang = _waktu_sekarang()

        with self._buka_koneksi() as conn:
            conn.execute("PRAGMA journal_mode = WAL")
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
            conn.execute(
                """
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
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS pengaturan_akses (
                    role TEXT PRIMARY KEY CHECK(role IN ('OWNER', 'KARYAWAN')),
                    pin_hash TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS pengaturan_aplikasi (
                    kunci TEXT PRIMARY KEY,
                    nilai TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )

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

            if seed_awal:
                sudah_inisialisasi = conn.execute(
                    "SELECT nilai FROM pengaturan_aplikasi WHERE kunci = 'db_initialized'"
                ).fetchone()
                jumlah_barang = conn.execute("SELECT COUNT(*) FROM barang").fetchone()[0]
                if sudah_inisialisasi is None and jumlah_barang == 0:
                    for item in DATA_AWAL:
                        cur = conn.execute(
                            """
                            INSERT INTO barang (
                                kode_barang, nama_barang, kategori, satuan,
                                harga_beli, harga_jual, stok, min_stok, updated_at
                            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                            """,
                            (
                                item["kode_barang"],
                                item["nama_barang"],
                                item["kategori"],
                                item["satuan"],
                                item["harga_beli"],
                                item["harga_jual"],
                                item["stok"],
                                item["min_stok"],
                                sekarang,
                            ),
                        )
                        conn.execute(
                            """
                            INSERT INTO riwayat_transaksi (
                                barang_id, kode_barang, nama_barang, jenis_transaksi,
                                jumlah, stok_sebelum, stok_sesudah, pelaku, keterangan, tanggal
                            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                            """,
                            (
                                cur.lastrowid,
                                item["kode_barang"],
                                item["nama_barang"],
                                "MASUK",
                                item["stok"],
                                0,
                                item["stok"],
                                "OWNER",
                                "Saldo Awal Sistem",
                                sekarang,
                            ),
                        )
                if sudah_inisialisasi is None:
                    conn.execute(
                        "INSERT OR REPLACE INTO pengaturan_aplikasi (kunci, nilai, updated_at) VALUES (?, ?, ?)",
                        ("db_initialized", "1", sekarang),
                    )
            conn.commit()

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

    def get_barang_by_id(self, barang_id: int) -> dict | None:
        """Mengambil satu data barang berdasarkan ID."""
        with self._buka_koneksi() as conn:
            row = conn.execute("SELECT * FROM barang WHERE id = ?", (barang_id,)).fetchone()
            return dict(row) if row else None

    def get_barang_by_kode(self, kode_barang: str) -> dict | None:
        """Mengambil satu data barang berdasarkan kode (case-insensitive)."""
        kode = kode_barang.strip().upper()
        with self._buka_koneksi() as conn:
            row = conn.execute(
                "SELECT * FROM barang WHERE UPPER(kode_barang) = ?", (kode,)
            ).fetchone()
            return dict(row) if row else None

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
            barang_id = cur.lastrowid

            if stok_awal > 0:
                conn.execute(
                    """
                    INSERT INTO riwayat_transaksi (
                        barang_id, kode_barang, nama_barang, jenis_transaksi,
                        jumlah, stok_sebelum, stok_sesudah, pelaku, keterangan, tanggal
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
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
                    ),
                )

            conn.commit()
            return int(barang_id)
        except sqlite3.IntegrityError as err:
            conn.rollback()
            raise ValueError(f"Kode barang '{kode}' sudah terdaftar.") from err
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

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
            return cur.rowcount > 0
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def get_pengaturan(self, kunci: str, default: str = "") -> str:
        """Mengambil nilai pengaturan aplikasi berdasarkan kunci."""
        kunci_bersih = kunci.strip()
        with self._buka_koneksi() as conn:
            row = conn.execute(
                "SELECT nilai FROM pengaturan_aplikasi WHERE kunci = ?",
                (kunci_bersih,),
            ).fetchone()
            return str(row["nilai"]) if row else default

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

    def get_profil_gudang(self) -> dict[str, str]:
        """Mengambil profil gudang (nama gudang dan nama owner)."""
        return {
            "nama_gudang": self.get_pengaturan("nama_gudang", "Gudang UMKM"),
            "nama_owner": self.get_pengaturan("nama_owner", "Pemilik Usaha"),
        }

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

    def restore_database(self, path_sumber: str | Path) -> None:
        """Memulihkan basis data dari berkas cadangan SQLite yang valid."""
        sumber = Path(path_sumber)
        if not sumber.is_file():
            raise ValueError("Berkas cadangan tidak ditemukan.")

        src = sqlite3.connect(sumber)
        try:
            tabel = {
                row[0]
                for row in src.execute(
                    "SELECT name FROM sqlite_master WHERE type='table'"
                ).fetchall()
            }
            wajib = {"barang", "riwayat_transaksi", "pengaturan_akses"}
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
        self.init_db(seed_awal=False)

    def hapus_barang(self, barang_id: int) -> bool:
        """Menghapus barang berdasarkan ID beserta riwayat terkait (cascade)."""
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

    def get_pengaturan(self, kunci: str, default: str = "") -> str:
        """Mengambil nilai pengaturan aplikasi berdasarkan kunci."""
        kunci_bersih = kunci.strip()
        with self._buka_koneksi() as conn:
            row = conn.execute(
                "SELECT nilai FROM pengaturan_aplikasi WHERE kunci = ?",
                (kunci_bersih,),
            ).fetchone()
            return str(row["nilai"]) if row else default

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

    def get_profil_gudang(self) -> dict[str, str]:
        """Mengambil profil gudang (nama gudang dan nama owner)."""
        return {
            "nama_gudang": self.get_pengaturan("nama_gudang", "Gudang UMKM"),
            "nama_owner": self.get_pengaturan("nama_owner", "Pemilik Usaha"),
        }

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

    def restore_database(self, path_sumber: str | Path) -> None:
        """Memulihkan basis data dari berkas cadangan SQLite yang valid."""
        sumber = Path(path_sumber)
        if not sumber.is_file():
            raise ValueError("Berkas cadangan tidak ditemukan.")

        src = sqlite3.connect(sumber)
        try:
            tabel = {
                row[0]
                for row in src.execute(
                    "SELECT name FROM sqlite_master WHERE type='table'"
                ).fetchall()
            }
            wajib = {"barang", "riwayat_transaksi", "pengaturan_akses"}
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
        self.init_db(seed_awal=False)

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

            ket_bersih = keterangan.strip() if keterangan and keterangan.strip() else ket_default

            conn.execute(
                "UPDATE barang SET stok = ?, updated_at = ? WHERE id = ?",
                (stok_sesudah, sekarang, barang_id),
            )
            conn.execute(
                """
                INSERT INTO riwayat_transaksi (
                    barang_id, kode_barang, nama_barang, jenis_transaksi,
                    jumlah, stok_sebelum, stok_sesudah, pelaku, keterangan, tanggal
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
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
                ),
            )
            conn.commit()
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
            }
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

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

    def get_pin_hash(self, role: str) -> str | None:
        """Mengambil hash PIN tersimpan untuk peran tertentu."""
        role_bersih = role.strip().upper()
        with self._buka_koneksi() as conn:
            row = conn.execute(
                "SELECT pin_hash FROM pengaturan_akses WHERE role = ?",
                (role_bersih,),
            ).fetchone()
            return str(row["pin_hash"]) if row else None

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

    def get_pengaturan(self, kunci: str, default: str = "") -> str:
        """Mengambil nilai pengaturan aplikasi berdasarkan kunci."""
        kunci_bersih = kunci.strip()
        with self._buka_koneksi() as conn:
            row = conn.execute(
                "SELECT nilai FROM pengaturan_aplikasi WHERE kunci = ?",
                (kunci_bersih,),
            ).fetchone()
            return str(row["nilai"]) if row else default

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

    def get_profil_gudang(self) -> dict[str, str]:
        """Mengambil profil gudang (nama gudang dan nama owner)."""
        return {
            "nama_gudang": self.get_pengaturan("nama_gudang", "Gudang UMKM"),
            "nama_owner": self.get_pengaturan("nama_owner", "Pemilik Usaha"),
        }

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

    def restore_database(self, path_sumber: str | Path) -> None:
        """Memulihkan basis data dari berkas cadangan SQLite yang valid."""
        sumber = Path(path_sumber)
        if not sumber.is_file():
            raise ValueError("Berkas cadangan tidak ditemukan.")

        src = sqlite3.connect(sumber)
        try:
            tabel = {
                row[0]
                for row in src.execute(
                    "SELECT name FROM sqlite_master WHERE type='table'"
                ).fetchall()
            }
            wajib = {"barang", "riwayat_transaksi", "pengaturan_akses"}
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
        self.init_db(seed_awal=False)
