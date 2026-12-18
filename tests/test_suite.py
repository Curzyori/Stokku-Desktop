"""
Suite Pengujian Menyeluruh Backend Fase 2 (SQLite3, Validasi, Auth PIN, dan StokService)
PIC: YUKEN VELINO (15260767) - Kelompok 4 Dasar Pemrograman 15.1C.30
"""

from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from app.database.db_manager import (
    DEFAULT_PIN_KARYAWAN,
    DEFAULT_PIN_OWNER,
    DatabaseManager,
)
from app.services.auth_service import ROLE_KARYAWAN, ROLE_OWNER, AuthService
from app.services.stok_service import StokService
from app.services.validator import (
    MAX_HARGA,
    ValidationError,
    validasi_bilangan_bulat,
    validasi_keterangan,
    validasi_kode_barang,
    validasi_pin,
    validasi_teks,
)
from app.utils.logger import get_logger
from app.utils.paths import get_asset_path, get_data_dir


PRODUK_UJI = [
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


def seed_produk_uji(db: DatabaseManager) -> None:
    """Mengisi data contoh lokal khusus untuk pengujian unit."""
    for item in PRODUK_UJI:
        db.tambah_barang(item, pelaku=ROLE_OWNER)


class TestFase2BackendSuite(unittest.TestCase):
    def setUp(self):
        self._tmp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self._tmp_dir.name) / "test_stok.db"
        self.db = DatabaseManager(self.db_path)
        self.db.init_db()
        seed_produk_uji(self.db)
        self.auth = AuthService(self.db)
        self.service = StokService(self.db, self.auth)

    def tearDown(self):
        self._tmp_dir.cleanup()

    def test_01_inisialisasi_db_kosong_dan_idempoten(self):
        db_kosong = DatabaseManager(Path(self._tmp_dir.name) / "kosong.db")
        db_kosong.init_db()
        with db_kosong._buka_koneksi() as conn:
            tabel = {
                row["name"]
                for row in conn.execute(
                    "SELECT name FROM sqlite_master WHERE type='table'"
                ).fetchall()
            }
        self.assertTrue({"barang", "riwayat_transaksi", "pengaturan_akses"}.issubset(tabel))
        self.assertEqual(len(db_kosong.get_semua_barang()), 0)
        self.assertEqual(len(db_kosong.get_riwayat_mutasi()), 0)

        # Pemanggilan ulang init_db tidak menimbulkan error atau data dummy
        db_kosong.init_db()
        self.assertEqual(len(db_kosong.get_semua_barang()), 0)
        self.assertEqual(len(db_kosong.get_riwayat_mutasi()), 0)

    def test_02_validasi_input(self):
        with self.assertRaises(ValidationError):
            validasi_kode_barang("")
        with self.assertRaises(ValidationError):
            validasi_kode_barang("ATK-01!")
        self.assertEqual(validasi_kode_barang(" atk99 "), "ATK99")

        with self.assertRaises(ValidationError):
            validasi_bilangan_bulat("abc", "Harga")
        with self.assertRaises(ValidationError):
            validasi_bilangan_bulat("-5", "Harga", min_val=0)
        with self.assertRaises(ValidationError):
            validasi_bilangan_bulat("0", "Jumlah", min_val=1)
        self.assertEqual(validasi_bilangan_bulat("15", "Jumlah", min_val=1), 15)

        with self.assertRaises(ValidationError):
            validasi_pin("123")
        with self.assertRaises(ValidationError):
            validasi_pin("12ab")
        self.assertEqual(validasi_pin("123456"), "123456")

    def test_03_autentikasi_pin_dan_hak_akses(self):
        ok_owner, _ = self.auth.verifikasi_login(ROLE_OWNER, DEFAULT_PIN_OWNER)
        ok_karyawan, _ = self.auth.verifikasi_login(ROLE_KARYAWAN, DEFAULT_PIN_KARYAWAN)
        gagal_pin, _ = self.auth.verifikasi_login(ROLE_OWNER, "9999")
        self.assertTrue(ok_owner)
        self.assertTrue(ok_karyawan)
        self.assertFalse(gagal_pin)

        self.assertTrue(self.auth.punya_izin(ROLE_OWNER, "lihat_harga_beli"))
        self.assertTrue(self.auth.punya_izin(ROLE_OWNER, "akses_laporan_pandas"))
        self.assertFalse(self.auth.punya_izin(ROLE_KARYAWAN, "lihat_harga_beli"))
        self.assertFalse(self.auth.punya_izin(ROLE_KARYAWAN, "kelola_barang"))
        self.assertTrue(self.auth.punya_izin(ROLE_KARYAWAN, "transaksi_mutasi"))

        tolak_karyawan, _ = self.auth.ubah_pin(
            ROLE_KARYAWAN, ROLE_KARYAWAN, DEFAULT_PIN_OWNER, "5678"
        )
        self.assertFalse(tolak_karyawan)

        sukses_ubah, _ = self.auth.ubah_pin(
            ROLE_OWNER, ROLE_KARYAWAN, DEFAULT_PIN_OWNER, "5678"
        )
        self.assertTrue(sukses_ubah)
        self.assertFalse(self.auth.verifikasi_login(ROLE_KARYAWAN, DEFAULT_PIN_KARYAWAN)[0])
        self.assertTrue(self.auth.verifikasi_login(ROLE_KARYAWAN, "5678")[0])

    def test_04_crud_dan_isolasi_peran(self):
        # Karyawan ditolak menambah, mengubah, atau menghapus barang
        tolak_tambah, _ = self.service.tambah_barang_baru(
            ROLE_KARYAWAN,
            {
                "kode_barang": "BRG01",
                "nama_barang": "Spidol",
                "kategori": "ATK",
                "satuan": "Pcs",
                "harga_beli": 4000,
                "harga_jual": 6000,
                "stok": 10,
                "min_stok": 3,
            },
        )
        self.assertFalse(tolak_tambah)

        # Owner berhasil menambah barang
        ok_tambah, _ = self.service.tambah_barang_baru(
            ROLE_OWNER,
            {
                "kode_barang": "brg01",
                "nama_barang": "Spidol Snowman",
                "kategori": "ATK",
                "satuan": "Pcs",
                "harga_beli": 4000,
                "harga_jual": 6000,
                "stok": 10,
                "min_stok": 3,
            },
        )
        self.assertTrue(ok_tambah)

        # Kode duplikat ditolak
        dup_tambah, pesan_dup = self.service.tambah_barang_baru(
            ROLE_OWNER,
            {
                "kode_barang": "BRG01",
                "nama_barang": "Duplikat",
                "kategori": "ATK",
                "satuan": "Pcs",
                "harga_beli": 1000,
                "harga_jual": 2000,
                "stok": 1,
                "min_stok": 1,
            },
        )
        self.assertFalse(dup_tambah)
        self.assertIn("sudah terdaftar", pesan_dup)

        # Isolasi tampilan data untuk Karyawan
        daftar_karyawan = self.service.daftar_barang(ROLE_KARYAWAN)
        self.assertTrue(all(item["harga_beli"] is None for item in daftar_karyawan))
        ringkas_karyawan = self.service.ringkasan(ROLE_KARYAWAN)
        self.assertIsNone(ringkas_karyawan["total_aset"])

        # Owner melihat harga beli & total modal
        daftar_owner = self.service.daftar_barang(ROLE_OWNER, kata_kunci="BRG01")
        self.assertEqual(len(daftar_owner), 1)
        self.assertEqual(daftar_owner[0]["harga_beli"], 4000)

        barang_id = daftar_owner[0]["id"]
        self.assertFalse(
            self.service.ubah_barang(
                ROLE_KARYAWAN,
                barang_id,
                {
                    "nama_barang": "Ubah Paksa",
                    "kategori": "ATK",
                    "satuan": "Pcs",
                    "harga_beli": 100,
                    "harga_jual": 200,
                    "min_stok": 1,
                },
            )[0]
        )
        self.assertTrue(
            self.service.ubah_barang(
                ROLE_OWNER,
                barang_id,
                {
                    "nama_barang": "Spidol Permanen",
                    "kategori": "ATK",
                    "satuan": "Pcs",
                    "harga_beli": 4500,
                    "harga_jual": 7000,
                    "min_stok": 4,
                },
            )[0]
        )
        self.assertEqual(self.db.get_barang_by_id(barang_id)["nama_barang"], "Spidol Permanen")

        self.assertFalse(self.service.hapus_barang(ROLE_KARYAWAN, barang_id)[0])
        self.assertTrue(self.service.hapus_barang(ROLE_OWNER, barang_id)[0])
        self.assertIsNone(self.db.get_barang_by_id(barang_id))

    def test_05_mutasi_anti_stok_minus_pelaku_dan_status_kritis(self):
        krt01 = self.db.get_barang_by_kode("KRT01")
        self.assertIsNotNone(krt01)
        barang_id = krt01["id"]

        # Barang masuk oleh Karyawan
        ok_masuk, _ = self.service.transaksi_masuk(
            ROLE_KARYAWAN, barang_id, "5", "Restock Pagi"
        )
        self.assertTrue(ok_masuk)
        self.assertEqual(self.db.get_barang_by_id(barang_id)["stok"], 15)

        # Anti-stok minus: jumlah keluar melebihi stok 15 harus ditolak
        jumlah_log_sebelum = len(self.service.riwayat_mutasi(ROLE_OWNER))
        ok_minus, pesan_minus = self.service.transaksi_keluar(
            ROLE_KARYAWAN, barang_id, 50, "Pembelian Besar"
        )
        self.assertFalse(ok_minus)
        self.assertIn("Stok tidak mencukupi", pesan_minus)
        self.assertEqual(self.db.get_barang_by_id(barang_id)["stok"], 15)
        self.assertEqual(len(self.service.riwayat_mutasi(ROLE_OWNER)), jumlah_log_sebelum)

        # Barang keluar valid hingga menyentuh batas min_stok (3) -> status KRITIS
        ok_keluar, _ = self.service.transaksi_keluar(
            ROLE_KARYAWAN, barang_id, 12, "Penjualan Toko"
        )
        self.assertTrue(ok_keluar)
        krt_baru = self.service.daftar_barang(ROLE_OWNER, kata_kunci="KRT01")[0]
        self.assertEqual(krt_baru["stok"], 3)
        self.assertEqual(krt_baru["status"], "KRITIS")

        # Cek jejak pelaku & filter riwayat
        log_keluar = self.service.riwayat_mutasi(ROLE_OWNER, filter_jenis="KELUAR")
        self.assertEqual(len(log_keluar), 1)
        self.assertEqual(log_keluar[0]["pelaku"], ROLE_KARYAWAN)
        log_masuk = self.service.riwayat_mutasi(ROLE_OWNER, filter_jenis="MASUK")
        self.assertEqual(len(log_masuk), 4)

    def test_06_akurasi_total_aset_modal(self):
        # Data awal: (15*3500) + (4*2500) + (10*42000) = 52500 + 10000 + 420000 = 482500
        ringkas = self.service.ringkasan(ROLE_OWNER)
        self.assertEqual(ringkas["total_sku"], 3)
        self.assertEqual(ringkas["total_unit"], 29)
        self.assertEqual(ringkas["total_kritis"], 1)
        self.assertEqual(ringkas["total_aset"], 482500)

    def test_07_hash_pbkdf2_dan_rate_limit_pin(self):
        hash_owner = self.db.get_pin_hash(ROLE_OWNER)
        hash_karyawan = self.db.get_pin_hash(ROLE_KARYAWAN)
        self.assertTrue(hash_owner.startswith("pbkdf2_sha256$200000$"))
        self.assertNotEqual(hash_owner.split("$")[2], hash_karyawan.split("$")[2])
        self.assertTrue(self.auth.masih_pakai_pin_bawaan())

        # Ubah kedua PIN agar tidak memakai bawaan awal
        self.assertTrue(
            self.auth.ubah_pin(ROLE_OWNER, ROLE_OWNER, DEFAULT_PIN_OWNER, "5566")[0]
        )
        self.assertTrue(
            self.auth.ubah_pin(ROLE_OWNER, ROLE_KARYAWAN, "5566", "7788")[0]
        )
        self.assertFalse(self.auth.masih_pakai_pin_bawaan())

        # 5x salah memicu lockout sementara
        for _ in range(5):
            ok, _ = self.auth.verifikasi_login(ROLE_OWNER, "0000")
            self.assertFalse(ok)
        ok_terkunci, pesan_kunci = self.auth.verifikasi_login(ROLE_OWNER, "5566")
        self.assertFalse(ok_terkunci)
        self.assertIn("Tunggu", pesan_kunci)

    def test_08_wal_mode_dan_backup_restore_db(self):
        with self.db._buka_koneksi() as conn:
            mode = conn.execute("PRAGMA journal_mode").fetchone()[0]
        self.assertEqual(str(mode).lower(), "wal")

        backup_path = Path(self._tmp_dir.name) / "cadangan.db"
        self.assertFalse(self.service.backup_database(ROLE_KARYAWAN, backup_path)[0])
        ok_bak, _ = self.service.backup_database(ROLE_OWNER, backup_path)
        self.assertTrue(ok_bak)
        self.assertTrue(backup_path.exists())

        # Hapus salah satu barang lalu pulihkan dari cadangan
        atk01 = self.db.get_barang_by_kode("ATK01")
        self.assertTrue(self.service.hapus_barang(ROLE_OWNER, atk01["id"])[0])
        self.assertIsNone(self.db.get_barang_by_kode("ATK01"))

        # Berkas korup ditolak tanpa merusak database aktif
        korup_path = Path(self._tmp_dir.name) / "korup.db"
        korup_path.write_text("bukan database sqlite", encoding="utf-8")
        self.assertFalse(self.service.restore_database(ROLE_OWNER, korup_path)[0])
        self.assertIsNone(self.db.get_barang_by_kode("ATK01"))

        # Restore valid memulihkan ATK01
        self.assertFalse(self.service.restore_database(ROLE_KARYAWAN, backup_path)[0])
        ok_res, _ = self.service.restore_database(ROLE_OWNER, backup_path)
        self.assertTrue(ok_res)
        self.assertIsNotNone(self.db.get_barang_by_kode("ATK01"))

    def test_09_rotating_logger(self):
        log_path = Path(self._tmp_dir.name) / "stokku_test.log"
        logger = get_logger("stokku_test_suite", log_path=log_path)
        logger.info("Uji pencatatan log produksi")
        for h in list(logger.handlers):
            h.flush()
            h.close()
            logger.removeHandler(h)
        self.assertTrue(log_path.exists())
        self.assertIn("Uji pencatatan log produksi", log_path.read_text(encoding="utf-8"))

    def test_10_filter_hanya_kritis(self):
        kritis = self.service.daftar_barang(ROLE_OWNER, hanya_kritis=True)
        self.assertEqual(len(kritis), 1)
        self.assertEqual(kritis[0]["kode_barang"], "ATK02")
        self.assertEqual(kritis[0]["status"], "KRITIS")

    def test_11_validasi_angka_format_ribuan(self):
        self.assertEqual(validasi_bilangan_bulat("10.000", "Harga"), 10000)
        self.assertEqual(validasi_bilangan_bulat("10,000", "Harga"), 10000)
        with self.assertRaises(ValidationError):
            validasi_bilangan_bulat("10000abc", "Harga")

    def test_12_hapus_semua_barang_tidak_memunculkan_dummy_lagi(self):
        db_baru_path = Path(self._tmp_dir.name) / "persist.db"
        db1 = DatabaseManager(db_baru_path)
        db1.init_db()
        seed_produk_uji(db1)
        svc1 = StokService(db1)

        awal = svc1.daftar_barang(ROLE_OWNER)
        self.assertGreater(len(awal), 0)
        for item in awal:
            ok, _ = svc1.hapus_barang(ROLE_OWNER, item["id"])
            self.assertTrue(ok)
        self.assertEqual(len(svc1.daftar_barang(ROLE_OWNER)), 0)

        # Buka ulang DB yang sama: data dummy tidak boleh muncul lagi
        db2 = DatabaseManager(db_baru_path)
        db2.init_db()
        svc2 = StokService(db2)
        self.assertEqual(len(svc2.daftar_barang(ROLE_OWNER)), 0)

    def test_13_profil_gudang_owner_dan_blokir_karyawan(self):
        profil_awal = self.service.get_profil_gudang()
        self.assertEqual(profil_awal["nama_gudang"], "Gudang UMKM")
        self.assertEqual(profil_awal["nama_owner"], "Pemilik Usaha")

        ok_karyawan, msg_k = self.service.ubah_profil_gudang(
            ROLE_KARYAWAN, "Gudang Gelap", "Orang Lain"
        )
        self.assertFalse(ok_karyawan)
        self.assertIn("Akses ditolak", msg_k)

        ok_owner, _ = self.service.ubah_profil_gudang(
            ROLE_OWNER, "Toko Berkah Jaya", "Budi Santoso"
        )
        self.assertTrue(ok_owner)

        profil_baru = self.service.get_profil_gudang()
        self.assertEqual(profil_baru["nama_gudang"], "Toko Berkah Jaya")
        self.assertEqual(profil_baru["nama_owner"], "Budi Santoso")

    def test_14_validasi_format_angka_dan_batas_ketat(self):
        self.assertEqual(validasi_bilangan_bulat("10.000", "Harga"), 10000)
        self.assertEqual(validasi_bilangan_bulat("10,000", "Harga"), 10000)
        for tidak_valid in (True, False, 10.5, "10.5", "10..000", "10,0.0", "10000abc"):
            with self.assertRaises(ValidationError):
                validasi_bilangan_bulat(tidak_valid, "Harga")

        with self.assertRaises(ValidationError):
            validasi_bilangan_bulat(MAX_HARGA + 1, "Harga", max_val=MAX_HARGA)

        with self.assertRaises(ValidationError):
            validasi_teks("Barang\nBaru", "Nama barang")

        with self.assertRaises(ValidationError):
            validasi_kode_barang("A")
        with self.assertRaises(ValidationError):
            validasi_kode_barang("A" * 25)

        with self.assertRaises(ValidationError):
            validasi_keterangan("x" * 151)

        ok_sama, msg_sama = self.auth.ubah_pin(
            ROLE_OWNER, ROLE_OWNER, DEFAULT_PIN_OWNER, DEFAULT_PIN_OWNER
        )
        self.assertFalse(ok_sama)
        self.assertIn("tidak boleh sama", msg_sama)

    def test_15_resolver_path_normal_dan_frozen(self):
        # Mode sumber normal
        aset = get_asset_path("docs", "assets", "logo_stokku_icon.png")
        self.assertTrue(aset.exists())
        self.assertTrue((get_data_dir() / "main.py").exists())

        # Simulasi mode frozen PyInstaller (Linux/Windows & macOS)
        fake_exe = Path("/tmp/stokku_dist/Stokku-Desktop")
        fake_meipass = Path("/tmp/stokku_meipass")
        with (
            patch.object(sys, "frozen", True, create=True),
            patch.object(sys, "_MEIPASS", str(fake_meipass), create=True),
            patch.object(sys, "executable", str(fake_exe)),
            patch.object(sys, "platform", "linux"),
        ):
            self.assertEqual(get_data_dir(), fake_exe.resolve().parent)
            self.assertEqual(
                get_asset_path("docs", "assets", "logo_stokku_icon.png"),
                fake_meipass / "docs" / "assets" / "logo_stokku_icon.png",
            )

        with (
            patch.object(sys, "frozen", True, create=True),
            patch.object(sys, "platform", "darwin"),
        ):
            self.assertEqual(
                get_data_dir(),
                Path.home() / "Library" / "Application Support" / "StokkuDesktop",
            )

    def test_16_impor_csv_massal_dan_template(self):
        tpl_path = Path(self._tmp_dir.name) / "template_barang.csv"
        ok_k, msg_k = self.service.buat_template_csv(ROLE_KARYAWAN, tpl_path)
        self.assertFalse(ok_k)
        self.assertIn("Akses ditolak", msg_k)

        ok_tpl, _ = self.service.buat_template_csv(ROLE_OWNER, tpl_path)
        self.assertTrue(ok_tpl)
        self.assertTrue(tpl_path.exists())

        csv_path = Path(self._tmp_dir.name) / "impor_campuran.csv"
        csv_path.write_text(
            "kode_barang,nama_barang,kategori,satuan,harga_beli,harga_jual,stok,min_stok\n"
            "BRG01,Penghapus Joyko,ATK,Pcs,1500,2500,30,5\n"
            "ATK01,Duplikat Kode,ATK,Pcs,1000,2000,5,2\n"
            "BRG02,Penggaris Besi,ATK,Pcs,4000,6000,12,3\n",
            encoding="utf-8-sig",
        )
        ok_imp, msg_imp = self.service.impor_csv_barang(ROLE_OWNER, csv_path)
        self.assertTrue(ok_imp)
        self.assertIn("2 produk ditambahkan", msg_imp)
        self.assertIn("1 baris dilewati", msg_imp)
        self.assertIsNotNone(self.db.get_barang_by_kode("BRG01"))
        self.assertIsNotNone(self.db.get_barang_by_kode("BRG02"))

    def test_17_init_db_bawaan_kosong_tanpa_data_dummy(self):
        db_kosong = DatabaseManager(Path(self._tmp_dir.name) / "kosong.db")
        db_kosong.init_db()
        self.assertEqual(db_kosong.get_semua_barang(), [])
        self.assertEqual(db_kosong.get_riwayat_mutasi(), [])

    def test_18_hapus_barang_pertahankan_riwayat_audit(self):
        atk01 = self.db.get_barang_by_kode("ATK01")
        ok_out, _ = self.service.transaksi_keluar(ROLE_OWNER, atk01["id"], 2, "Audit keluar")
        self.assertTrue(ok_out)

        ok_del, _ = self.service.hapus_barang(ROLE_OWNER, atk01["id"])
        self.assertTrue(ok_del)
        self.assertIsNone(self.db.get_barang_by_kode("ATK01"))

        keluar = self.db.get_riwayat_mutasi(filter_jenis="KELUAR")
        self.assertEqual(len(keluar), 1)
        self.assertIsNone(keluar[0]["barang_id"])
        self.assertEqual(keluar[0]["harga_beli"], 3500)
        self.assertEqual(keluar[0]["harga_jual"], 5000)

        csv_rugi = Path(self._tmp_dir.name) / "impor_rugi.csv"
        csv_rugi.write_text(
            "kode_barang,nama_barang,kategori,satuan,harga_beli,harga_jual,stok,min_stok\n"
            "PROMO01,Barang Promo,ATK,Pcs,10000,7000,5,1\n",
            encoding="utf-8-sig",
        )
        ok_imp, msg_imp = self.service.impor_csv_barang(ROLE_OWNER, csv_rugi)
        self.assertTrue(ok_imp)
        self.assertIn("harga jual di bawah harga beli", msg_imp)

    def test_19_transaksi_mutasi_massal_all_or_nothing(self):
        atk01 = self.db.get_barang_by_kode("ATK01")
        atk02 = self.db.get_barang_by_kode("ATK02")

        ok_in, msg_in = self.service.transaksi_mutasi_massal(
            ROLE_KARYAWAN,
            "MASUK",
            [
                {"barang_id": atk01["id"], "jumlah": 5},
                {"barang_id": atk02["id"], "jumlah": 3},
            ],
            "Restock massal",
        )
        self.assertTrue(ok_in)
        self.assertIn("2 produk", msg_in)
        self.assertEqual(self.db.get_barang_by_kode("ATK01")["stok"], 20)
        self.assertEqual(self.db.get_barang_by_kode("ATK02")["stok"], 7)

        # Jika salah satu melebihi stok, seluruh batch KELUAR ditolak (all-or-nothing)
        ok_bad, msg_bad = self.service.transaksi_mutasi_massal(
            ROLE_KARYAWAN,
            "KELUAR",
            [
                {"barang_id": atk01["id"], "jumlah": 2},
                {"barang_id": atk02["id"], "jumlah": 999},
            ],
            "Keluar gagal",
        )
        self.assertFalse(ok_bad)
        self.assertIn("ATK02", msg_bad)
        self.assertEqual(self.db.get_barang_by_kode("ATK01")["stok"], 20)
        self.assertEqual(self.db.get_barang_by_kode("ATK02")["stok"], 7)

        # Batch KELUAR valid memotong kedua produk sekaligus
        ok_out, msg_out = self.service.transaksi_mutasi_massal(
            ROLE_OWNER,
            "KELUAR",
            [
                {"barang_id": atk01["id"], "jumlah": 4},
                {"barang_id": atk02["id"], "jumlah": 2},
            ],
        )
        self.assertTrue(ok_out)
        self.assertIn("total 6 unit", msg_out)
        self.assertEqual(self.db.get_barang_by_kode("ATK01")["stok"], 16)
        self.assertEqual(self.db.get_barang_by_kode("ATK02")["stok"], 5)


if __name__ == "__main__":
    unittest.main()
