"""
Unit Test Modul Laporan & Ekspor Pandas Fase 2
PIC: RENKYNA AFTANIA NASUTION (15260847) - Kelompok 4 Dasar Pemrograman 15.1C.30
"""

from pathlib import Path
import tempfile
import unittest

from app.database.db_manager import DatabaseManager
from app.reports.pandas_reporter import (
    KOLOM_BARANG,
    KOLOM_MUTASI,
    PandasReporter,
    cek_ketersediaan_pandas,
)
from app.services.auth_service import ROLE_KARYAWAN, ROLE_OWNER, AuthService
from app.services.stok_service import StokService
from tests.test_suite import seed_produk_uji


@unittest.skipUnless(cek_ketersediaan_pandas(), "Pustaka pandas belum terpasang")
class TestPandasReporterFase2(unittest.TestCase):
    def setUp(self):
        self._tmp_dir = tempfile.TemporaryDirectory()
        self.db = DatabaseManager(Path(self._tmp_dir.name) / "test_laporan.db")
        self.db.init_db()
        seed_produk_uji(self.db)
        self.auth = AuthService(self.db)
        self.service = StokService(self.db, self.auth)
        self.reporter = PandasReporter(self.service)

    def tearDown(self):
        self._tmp_dir.cleanup()

    def test_01_dataframe_barang_owner(self):
        df = self.reporter.buat_dataframe_barang(ROLE_OWNER)
        self.assertEqual(list(df.columns), KOLOM_BARANG)
        self.assertEqual(len(df), 3)
        # ATK01: stok 15 * harga_beli 3500 = 52500, omzet 15 * 5000 = 75000, laba = 22500
        atk01 = df[df["Kode"] == "ATK01"].iloc[0]
        self.assertEqual(int(atk01["Nilai Modal"]), 52500)
        self.assertEqual(int(atk01["Estimasi Omzet"]), 75000)
        self.assertEqual(int(atk01["Potensi Laba"]), 22500)
        self.assertEqual(atk01["Status"], "AMAN")

    def test_02_dataframe_mutasi_dan_filter(self):
        krt01 = self.db.get_barang_by_kode("KRT01")
        self.service.transaksi_keluar(ROLE_KARYAWAN, krt01["id"], 2, "Penjualan")

        df_semua = self.reporter.buat_dataframe_mutasi(ROLE_OWNER, "SEMUA")
        df_masuk = self.reporter.buat_dataframe_mutasi(ROLE_OWNER, "MASUK")
        df_keluar = self.reporter.buat_dataframe_mutasi(ROLE_OWNER, "KELUAR")

        self.assertEqual(list(df_semua.columns), KOLOM_MUTASI)
        self.assertEqual(len(df_semua), 4)
        self.assertEqual(len(df_masuk), 3)
        self.assertEqual(len(df_keluar), 1)
        self.assertEqual(df_keluar.iloc[0]["Pelaku"], ROLE_KARYAWAN)

    def test_03_rekapitulasi_kategori_dan_statistik(self):
        rekap = self.reporter.rekapitulasi_kategori(ROLE_OWNER)
        self.assertEqual(len(rekap), 2)
        atk = rekap[rekap["Kategori"] == "ATK"].iloc[0]
        self.assertEqual(int(atk["Jumlah SKU"]), 2)
        self.assertEqual(int(atk["Total Unit"]), 19)
        self.assertEqual(int(atk["Total Nilai Modal"]), 62500)
        # Estimasi Omzet: (15*5000) + (4*3500) = 75000 + 14000 = 89000
        self.assertEqual(int(atk["Estimasi Omzet"]), 89000)
        # Potensi Laba: 89000 - 62500 = 26500
        self.assertEqual(int(atk["Potensi Laba"]), 26500)
        # Rata-rata tertimbang per unit: round(62500 / 19) = 3289
        self.assertEqual(int(atk["Rata-rata Harga Beli"]), 3289)

        stat = self.reporter.statistik_deskriptif(ROLE_OWNER)
        self.assertEqual(stat["total_sku"], 3)
        self.assertEqual(stat["total_unit"], 29)
        self.assertEqual(stat["total_modal"], 482500)
        self.assertEqual(stat["jumlah_kritis"], 1)
        self.assertIn("Buku Tulis Kiky 38 Lembar", stat["produk_stok_terbanyak"])
        self.assertIn("Pulpen Faster C600 Hitam", stat["produk_stok_tersedikit"])

    def test_04_ekspor_csv_barang_dan_mutasi(self):
        csv_barang = Path(self._tmp_dir.name) / "stok.csv"
        csv_mutasi = Path(self._tmp_dir.name) / "mutasi.csv"

        ok_b, _ = self.reporter.ekspor_csv_barang(ROLE_OWNER, csv_barang)
        ok_m, _ = self.reporter.ekspor_csv_mutasi(ROLE_OWNER, csv_mutasi, "MASUK")

        self.assertTrue(ok_b)
        self.assertTrue(ok_m)
        self.assertTrue(csv_barang.exists())
        self.assertTrue(csv_mutasi.exists())
        self.assertIn("ATK01", csv_barang.read_text(encoding="utf-8-sig"))
        self.assertIn("Pendaftaran Produk Baru", csv_mutasi.read_text(encoding="utf-8-sig"))

    def test_05_karyawan_ditolak_akses_dan_ekspor(self):
        with self.assertRaises(PermissionError):
            self.reporter.buat_dataframe_barang(ROLE_KARYAWAN)

        ok_b, msg_b = self.reporter.ekspor_csv_barang(
            ROLE_KARYAWAN, Path(self._tmp_dir.name) / "tolak_b.csv"
        )
        ok_m, msg_m = self.reporter.ekspor_csv_mutasi(
            ROLE_KARYAWAN, Path(self._tmp_dir.name) / "tolak_m.csv"
        )
        self.assertFalse(ok_b)
        self.assertFalse(ok_m)
        self.assertIn("Akses ditolak", msg_b)
        self.assertIn("Akses ditolak", msg_m)

    def test_06_sanitasi_csv_formula_injection(self):
        krt01 = self.db.get_barang_by_kode("KRT01")
        self.service.transaksi_masuk(ROLE_KARYAWAN, krt01["id"], 1, "=SUM(A1:A2)")

        csv_mutasi = Path(self._tmp_dir.name) / "mutasi_aman.csv"
        ok, _ = self.reporter.ekspor_csv_mutasi(ROLE_OWNER, csv_mutasi)
        self.assertTrue(ok)
        isi = csv_mutasi.read_text(encoding="utf-8-sig")
        self.assertIn("'=SUM(A1:A2)", isi)

    def test_07_ekspor_csv_memuat_nama_gudang_dan_owner(self):
        ok_profil, _ = self.service.ubah_profil_gudang(
            ROLE_OWNER, "Gudang Maju", "Siti Aminah"
        )
        self.assertTrue(ok_profil)

        csv_barang = Path(self._tmp_dir.name) / "stok_profil.csv"
        ok_b, _ = self.reporter.ekspor_csv_barang(ROLE_OWNER, csv_barang)
        self.assertTrue(ok_b)
        isi_b = csv_barang.read_text(encoding="utf-8-sig")
        self.assertIn("Nama Gudang,Gudang Maju", isi_b)
        self.assertIn("Pemilik (Owner),Siti Aminah", isi_b)

        csv_mutasi = Path(self._tmp_dir.name) / "mutasi_profil.csv"
        ok_m, _ = self.reporter.ekspor_csv_mutasi(ROLE_OWNER, csv_mutasi)
        self.assertTrue(ok_m)
        isi_m = csv_mutasi.read_text(encoding="utf-8-sig")
        self.assertIn("Nama Gudang,Gudang Maju", isi_m)
        self.assertIn("Pemilik (Owner),Siti Aminah", isi_m)

    def test_08_snapshot_nilai_mutasi_keluar_tidak_berubah_saat_harga_diubah(self):
        atk01 = self.db.get_barang_by_kode("ATK01")
        # Harga awal ATK01: beli 3500, jual 5000. Keluar 2 unit -> jual 10000, beli 7000, laba 3000
        ok_out, _ = self.service.transaksi_keluar(ROLE_OWNER, atk01["id"], 2, "Keluar uji")
        self.assertTrue(ok_out)

        # Owner menaikkan harga jual jadi 9000 setelah transaksi terjadi
        ok_upd, _ = self.service.ubah_barang(
            ROLE_OWNER,
            atk01["id"],
            {
                "kode_barang": "ATK01",
                "nama_barang": atk01["nama_barang"],
                "kategori": atk01["kategori"],
                "satuan": atk01["satuan"],
                "harga_beli": 3500,
                "harga_jual": 9000,
                "min_stok": atk01["min_stok"],
            },
        )
        self.assertTrue(ok_upd)

        stat = self.reporter.statistik_deskriptif(ROLE_OWNER)
        self.assertEqual(stat["unit_keluar"], 2)
        self.assertEqual(stat["nilai_keluar_modal"], 7000)
        self.assertEqual(stat["nilai_keluar_jual"], 10000)
        self.assertEqual(stat["laba_keluar_tercatat"], 3000)

    def test_09_kolom_nilai_snapshot_mutasi_dan_rekap_stok_nol(self):
        krt01 = self.db.get_barang_by_kode("KRT01")
        ok_out, _ = self.service.transaksi_keluar(ROLE_OWNER, krt01["id"], 3, "Penjualan")
        self.assertTrue(ok_out)

        df_keluar = self.reporter.buat_dataframe_mutasi(ROLE_OWNER, "KELUAR")
        self.assertEqual(len(df_keluar), 1)
        row = df_keluar.iloc[0]
        self.assertEqual(int(row["Harga Beli"]), 42000)
        self.assertEqual(int(row["Harga Jual"]), 48000)
        self.assertEqual(int(row["Nilai Modal (HPP)"]), 126000)
        self.assertEqual(int(row["Nilai Jual"]), 144000)

        # Pastikan fallback rata-rata harga beli aman saat Total Unit kategori = 0
        ok_add, _ = self.service.tambah_barang_baru(
            ROLE_OWNER,
            {
                "kode_barang": "ELK01",
                "nama_barang": "Kabel Data",
                "kategori": "Elektronik",
                "satuan": "Pcs",
                "harga_beli": 15000,
                "harga_jual": 25000,
                "stok": 0,
                "min_stok": 2,
            },
        )
        self.assertTrue(ok_add)
        rekap = self.reporter.rekapitulasi_kategori(ROLE_OWNER)
        elk = rekap[rekap["Kategori"] == "Elektronik"].iloc[0]
        self.assertEqual(int(elk["Total Unit"]), 0)
        self.assertEqual(int(elk["Rata-rata Harga Beli"]), 15000)


if __name__ == "__main__":
    unittest.main()
