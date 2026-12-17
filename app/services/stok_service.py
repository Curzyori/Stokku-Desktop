"""
Modul Layanan Inventaris, Mutasi Stok, dan Ringkasan Aset (Pertemuan 9 & 10)
PIC: YUKEN VELINO (15260767) - Kelompok 4 Dasar Pemrograman 15.1C.30
"""

import csv
from pathlib import Path
import sqlite3

from app.database.db_manager import DatabaseManager
from app.services.auth_service import AuthService
from app.services.validator import (
    MAX_STOK,
    ValidationError,
    validasi_bilangan_bulat,
    validasi_data_barang,
    validasi_keterangan,
    validasi_role,
    validasi_stok_keluar,
    validasi_teks,
)


def cek_status_stok(stok: int, min_stok: int = 5) -> str:
    """Menentukan status stok: KRITIS jika stok <= min_stok, sebaliknya AMAN."""
    if stok <= min_stok:
        return "KRITIS"
    return "AMAN"


def hitung_ringkasan_inventaris(
    daftar_barang: list[dict], tampilkan_modal: bool = True
) -> dict:
    """Menghitung metrik ringkasan persediaan gudang dari daftar barang."""
    total_sku = len(daftar_barang)
    total_unit = sum(int(item["stok"]) for item in daftar_barang)
    total_kritis = sum(
        1 for item in daftar_barang if int(item["stok"]) <= int(item["min_stok"])
    )
    total_aset = (
        sum(int(item["stok"]) * int(item["harga_beli"]) for item in daftar_barang)
        if tampilkan_modal
        else None
    )
    return {
        "total_sku": total_sku,
        "total_unit": total_unit,
        "total_kritis": total_kritis,
        "total_aset": total_aset,
    }


class StokService:
    """Layanan operasional persediaan yang menghubungkan UI, validasi, auth, dan DB."""

    def __init__(self, db: DatabaseManager, auth: AuthService | None = None) -> None:
        self.db = db
        self.auth = auth or AuthService(db)

    def daftar_barang(
        self,
        role: str = "OWNER",
        kata_kunci: str = "",
        hanya_kritis: bool = False,
    ) -> list[dict]:
        """Mengambil daftar barang dengan status stok dan penyaringan peran/kritis."""
        boleh_lihat_beli = self.auth.punya_izin(role, "lihat_harga_beli")
        hasil = []
        for item in self.db.get_semua_barang(kata_kunci=kata_kunci):
            baris = dict(item)
            status = cek_status_stok(int(baris["stok"]), int(baris["min_stok"]))
            if hanya_kritis and status != "KRITIS":
                continue
            baris["status"] = status
            if not boleh_lihat_beli:
                baris["harga_beli"] = None
            hasil.append(baris)
        return hasil

    def ringkasan(self, role: str = "OWNER") -> dict:
        """Mengembalikan ringkasan inventaris; total_aset bernilai None untuk Karyawan."""
        boleh_modal = self.auth.punya_izin(role, "lihat_nilai_modal")
        semua = self.db.get_semua_barang()
        return hitung_ringkasan_inventaris(semua, tampilkan_modal=boleh_modal)

    def tambah_barang_baru(self, role: str, data: dict) -> tuple[bool, str]:
        """Menambahkan barang baru (khusus Owner)."""
        try:
            role_bersih = validasi_role(role)
            self.auth.pastikan_izin(role_bersih, "kelola_barang")
            data_valid = validasi_data_barang(data, wajib_stok=True)
            self.db.tambah_barang(data_valid, pelaku=role_bersih)
            return True, (
                f"Barang '{data_valid['nama_barang']}' ({data_valid['kode_barang']}) "
                "berhasil ditambahkan."
            )
        except (ValidationError, PermissionError, ValueError, OverflowError) as err:
            return False, str(err)

    def ubah_barang(self, role: str, barang_id: int, data: dict) -> tuple[bool, str]:
        """Memperbarui data master barang (khusus Owner)."""
        try:
            role_bersih = validasi_role(role)
            self.auth.pastikan_izin(role_bersih, "kelola_barang")
            data_valid = validasi_data_barang(data, wajib_stok=False)
            berhasil = self.db.update_barang(barang_id, data_valid)
            if not berhasil:
                return False, "Barang tidak ditemukan di basis data."
            return True, f"Data barang '{data_valid['nama_barang']}' berhasil diperbarui."
        except (ValidationError, PermissionError, ValueError, OverflowError) as err:
            return False, str(err)

    def hapus_barang(self, role: str, barang_id: int) -> tuple[bool, str]:
        """Menghapus barang dari basis data (khusus Owner)."""
        try:
            role_bersih = validasi_role(role)
            self.auth.pastikan_izin(role_bersih, "kelola_barang")
            barang = self.db.get_barang_by_id(barang_id)
            if barang is None:
                return False, "Barang tidak ditemukan di basis data."
            self.db.hapus_barang(barang_id)
            return True, f"Barang '{barang['nama_barang']}' berhasil dihapus."
        except (ValidationError, PermissionError, ValueError) as err:
            return False, str(err)

    def transaksi_masuk(
        self,
        role: str,
        barang_id: int,
        jumlah,
        keterangan: str = "Pasokan Pemasok",
    ) -> tuple[bool, str]:
        """Mencatat penambahan stok barang masuk."""
        try:
            role_bersih = validasi_role(role)
            self.auth.pastikan_izin(role_bersih, "transaksi_mutasi")
            kuantitas = validasi_bilangan_bulat(
                jumlah, "Jumlah barang masuk", min_val=1, max_val=MAX_STOK
            )
            ket_valid = validasi_keterangan(keterangan)
            hasil = self.db.catat_mutasi(
                barang_id=barang_id,
                jenis="MASUK",
                kuantitas=kuantitas,
                pelaku=role_bersih,
                keterangan=ket_valid,
            )
            return True, (
                f"Stok {hasil['nama_barang']} bertambah {kuantitas} {hasil['satuan']}. "
                f"Sisa stok saat ini: {hasil['stok_sesudah']} {hasil['satuan']}."
            )
        except (ValidationError, PermissionError, ValueError, OverflowError) as err:
            return False, str(err)

    def transaksi_keluar(
        self,
        role: str,
        barang_id: int,
        jumlah,
        keterangan: str = "Penjualan Toko",
    ) -> tuple[bool, str]:
        """Mencatat pengurangan stok barang keluar dengan proteksi anti-stok minus."""
        try:
            role_bersih = validasi_role(role)
            self.auth.pastikan_izin(role_bersih, "transaksi_mutasi")
            kuantitas = validasi_bilangan_bulat(
                jumlah, "Jumlah barang keluar", min_val=1, max_val=MAX_STOK
            )
            ket_valid = validasi_keterangan(keterangan)
            barang = self.db.get_barang_by_id(barang_id)
            if barang is None:
                return False, "Barang tidak ditemukan di basis data."

            validasi_stok_keluar(
                int(barang["stok"]), kuantitas, str(barang["satuan"])
            )
            hasil = self.db.catat_mutasi(
                barang_id=barang_id,
                jenis="KELUAR",
                kuantitas=kuantitas,
                pelaku=role_bersih,
                keterangan=ket_valid,
            )
            return True, (
                f"Stok {hasil['nama_barang']} berkurang {kuantitas} {hasil['satuan']}. "
                f"Sisa stok saat ini: {hasil['stok_sesudah']} {hasil['satuan']}."
            )
        except (ValidationError, PermissionError, ValueError, OverflowError) as err:
            return False, str(err)

    def transaksi_mutasi_massal(
        self,
        role: str,
        jenis: str,
        daftar_item: list[dict],
        keterangan: str = "",
    ) -> tuple[bool, str]:
        """Mencatat mutasi MASUK/KELUAR untuk banyak barang sekaligus (all-or-nothing)."""
        try:
            role_bersih = validasi_role(role)
            self.auth.pastikan_izin(role_bersih, "transaksi_mutasi")
            jenis_bersih = str(jenis or "").strip().upper()
            if jenis_bersih not in ("MASUK", "KELUAR"):
                raise ValidationError("Jenis transaksi harus 'MASUK' atau 'KELUAR'.")
            ket_valid = validasi_keterangan(keterangan)
            if not daftar_item:
                raise ValidationError("Isi minimal satu kuantitas barang terlebih dahulu.")

            item_valid: list[tuple[int, int]] = []
            akumulasi_keluar: dict[int, int] = {}
            barang_cache: dict[int, dict] = {}

            for entri in daftar_item:
                barang_id = int(entri["barang_id"])
                barang = barang_cache.get(barang_id)
                if barang is None:
                    barang = self.db.get_barang_by_id(barang_id)
                    if barang is None:
                        raise ValidationError("Salah satu barang tidak ditemukan di basis data.")
                    barang_cache[barang_id] = barang

                kuantitas = validasi_bilangan_bulat(
                    entri["jumlah"],
                    f"Jumlah {barang['kode_barang']}",
                    min_val=1,
                    max_val=MAX_STOK,
                )
                if jenis_bersih == "KELUAR":
                    total_diminta = akumulasi_keluar.get(barang_id, 0) + kuantitas
                    try:
                        validasi_stok_keluar(
                            int(barang["stok"]), total_diminta, str(barang["satuan"])
                        )
                    except ValidationError as err:
                        raise ValidationError(
                            f"{barang['kode_barang']} ({barang['nama_barang']}): {err}"
                        ) from err
                    akumulasi_keluar[barang_id] = total_diminta
                item_valid.append((barang_id, kuantitas))

            total_unit = 0
            for barang_id, kuantitas in item_valid:
                self.db.catat_mutasi(
                    barang_id=barang_id,
                    jenis=jenis_bersih,
                    kuantitas=kuantitas,
                    pelaku=role_bersih,
                    keterangan=ket_valid,
                )
                total_unit += kuantitas

            return True, (
                f"Berhasil mencatat mutasi {jenis_bersih} untuk {len(item_valid)} produk "
                f"(total {total_unit} unit)."
            )
        except (ValidationError, PermissionError, ValueError, OverflowError) as err:
            return False, str(err)

    def riwayat_mutasi(
        self, role: str = "OWNER", filter_jenis: str = "SEMUA"
    ) -> list[dict]:
        """Mengambil daftar riwayat transaksi mutasi dengan filter opsional."""
        self.auth.pastikan_izin(role, "lihat_riwayat")
        return self.db.get_riwayat_mutasi(filter_jenis=filter_jenis)

    def backup_database(self, role: str, path_tujuan: str | Path) -> tuple[bool, str]:
        """Mencadangkan basis data ke berkas tujuan (khusus Owner)."""
        try:
            role_bersih = validasi_role(role)
            self.auth.pastikan_izin(role_bersih, "backup_restore")
            tujuan = self.db.backup_database(path_tujuan)
            return True, f"Cadangan basis data berhasil disimpan ke {tujuan.name}."
        except (ValidationError, PermissionError, ValueError, sqlite3.Error, OSError) as err:
            return False, str(err)

    def get_profil_gudang(self) -> dict[str, str]:
        """Mengambil profil gudang (nama gudang dan nama owner)."""
        return self.db.get_profil_gudang()

    def ubah_profil_gudang(
        self, role: str, nama_gudang: str, nama_owner: str
    ) -> tuple[bool, str]:
        """Memperbarui nama gudang dan nama pemilik (khusus Owner)."""
        try:
            role_bersih = validasi_role(role)
            self.auth.pastikan_izin(role_bersih, "kelola_profil")
            gudang_bersih = validasi_teks(nama_gudang, "Nama gudang", max_len=80)
            owner_bersih = validasi_teks(nama_owner, "Nama pemilik", max_len=80)
            self.db.update_profil_gudang(gudang_bersih, owner_bersih)
            return True, "Profil gudang berhasil diperbarui."
        except (ValidationError, PermissionError, ValueError, sqlite3.Error) as err:
            return False, str(err)

    def buat_template_csv(
        self, role: str, path_tujuan: str | Path
    ) -> tuple[bool, str]:
        """Membuat berkas template CSV impor barang massal (khusus Owner)."""
        try:
            role_bersih = validasi_role(role)
            self.auth.pastikan_izin(role_bersih, "kelola_barang")
            tujuan = Path(path_tujuan)
            tujuan.parent.mkdir(parents=True, exist_ok=True)
            with tujuan.open("w", newline="", encoding="utf-8-sig") as f:
                writer = csv.writer(f, lineterminator="\n")
                writer.writerow(
                    [
                        "kode_barang",
                        "nama_barang",
                        "kategori",
                        "satuan",
                        "harga_beli",
                        "harga_jual",
                        "stok",
                        "min_stok",
                    ]
                )
                writer.writerow(
                    ["ATK99", "Spidol Snowman Hitam", "ATK", "Pcs", 6000, 8500, 20, 5]
                )
            return True, f"Template CSV berhasil disimpan ke {tujuan.name}."
        except (ValidationError, PermissionError, OSError) as err:
            return False, str(err)

    def impor_csv_barang(
        self, role: str, path_sumber: str | Path
    ) -> tuple[bool, str]:
        """Mengimpor banyak produk sekaligus dari berkas CSV (khusus Owner)."""
        try:
            role_bersih = validasi_role(role)
            self.auth.pastikan_izin(role_bersih, "kelola_barang")
            sumber = Path(path_sumber)
            if not sumber.is_file():
                return False, "Berkas CSV sumber tidak ditemukan."

            kolom_wajib = {
                "kode_barang",
                "nama_barang",
                "kategori",
                "satuan",
                "harga_beli",
                "harga_jual",
                "stok",
            }
            berhasil = 0
            gagal: list[str] = []
            peringatan_rugi: list[str] = []

            with sumber.open("r", newline="", encoding="utf-8-sig") as f:
                reader = csv.DictReader(f)
                if not reader.fieldnames:
                    return False, "Berkas CSV kosong atau tidak memiliki header kolom."
                header_bersih = {
                    (h or "").strip().lower() for h in reader.fieldnames
                }
                kurang = sorted(kolom_wajib - header_bersih)
                if kurang:
                    return (
                        False,
                        f"Kolom wajib CSV tidak lengkap: {', '.join(kurang)}.",
                    )

                for nomor_baris, raw in enumerate(reader, start=2):
                    baris = {
                        (k or "").strip().lower(): ("" if v is None else str(v).strip())
                        for k, v in raw.items()
                        if k is not None
                    }
                    if not any(baris.values()):
                        continue
                    try:
                        data_valid = validasi_data_barang(baris, wajib_stok=True)
                        self.db.tambah_barang(data_valid, pelaku=role_bersih)
                        berhasil += 1
                        if data_valid["harga_jual"] < data_valid["harga_beli"]:
                            peringatan_rugi.append(data_valid["kode_barang"])
                    except (ValidationError, ValueError, OverflowError) as err:
                        gagal.append(f"Baris {nomor_baris}: {err}")

            if berhasil == 0 and not gagal:
                return False, "Tidak ada baris data produk yang ditemukan di berkas CSV."

            ringkasan = f"Impor selesai: {berhasil} produk ditambahkan"
            if gagal:
                contoh = "; ".join(gagal[:5])
                sisa = f" (+{len(gagal) - 5} lainnya)" if len(gagal) > 5 else ""
                ringkasan += f", {len(gagal)} baris dilewati ({contoh}{sisa})."
            else:
                ringkasan += "."
            if peringatan_rugi:
                ringkasan += (
                    f" Peringatan: {len(peringatan_rugi)} produk memiliki harga jual di bawah "
                    f"harga beli ({', '.join(peringatan_rugi[:5])})."
                )
            return berhasil > 0, ringkasan
        except (ValidationError, PermissionError, UnicodeDecodeError, csv.Error, OSError) as err:
            return False, str(err)

    def restore_database(self, role: str, path_sumber: str | Path) -> tuple[bool, str]:
        """Memulihkan basis data dari berkas cadangan (khusus Owner)."""
        try:
            role_bersih = validasi_role(role)
            self.auth.pastikan_izin(role_bersih, "backup_restore")
            self.db.restore_database(path_sumber)
            return True, "Basis data berhasil dipulihkan dari berkas cadangan."
        except (ValidationError, PermissionError, ValueError, sqlite3.Error, OSError) as err:
            return False, str(err)

    def get_profil_gudang(self) -> dict[str, str]:
        """Mengambil profil gudang (nama gudang dan nama owner)."""
        return self.db.get_profil_gudang()

    def ubah_profil_gudang(
        self, role: str, nama_gudang: str, nama_owner: str
    ) -> tuple[bool, str]:
        """Memperbarui nama gudang dan nama pemilik (khusus Owner)."""
        try:
            role_bersih = validasi_role(role)
            self.auth.pastikan_izin(role_bersih, "kelola_profil")
            gudang_bersih = validasi_teks(nama_gudang, "Nama gudang", max_len=80)
            owner_bersih = validasi_teks(nama_owner, "Nama pemilik", max_len=80)
            self.db.update_profil_gudang(gudang_bersih, owner_bersih)
            return True, "Profil gudang berhasil diperbarui."
        except (ValidationError, PermissionError, ValueError, sqlite3.Error) as err:
            return False, str(err)

    def buat_template_csv(
        self, role: str, path_tujuan: str | Path
    ) -> tuple[bool, str]:
        """Membuat berkas template CSV impor barang massal (khusus Owner)."""
        try:
            role_bersih = validasi_role(role)
            self.auth.pastikan_izin(role_bersih, "kelola_barang")
            tujuan = Path(path_tujuan)
            tujuan.parent.mkdir(parents=True, exist_ok=True)
            with tujuan.open("w", newline="", encoding="utf-8-sig") as f:
                writer = csv.writer(f, lineterminator="\n")
                writer.writerow(
                    [
                        "kode_barang",
                        "nama_barang",
                        "kategori",
                        "satuan",
                        "harga_beli",
                        "harga_jual",
                        "stok",
                        "min_stok",
                    ]
                )
                writer.writerow(
                    ["ATK99", "Spidol Snowman Hitam", "ATK", "Pcs", 6000, 8500, 20, 5]
                )
            return True, f"Template CSV berhasil disimpan ke {tujuan.name}."
        except (ValidationError, PermissionError, OSError) as err:
            return False, str(err)

    def impor_csv_barang(
        self, role: str, path_sumber: str | Path
    ) -> tuple[bool, str]:
        """Mengimpor banyak produk sekaligus dari berkas CSV (khusus Owner)."""
        try:
            role_bersih = validasi_role(role)
            self.auth.pastikan_izin(role_bersih, "kelola_barang")
            sumber = Path(path_sumber)
            if not sumber.is_file():
                return False, "Berkas CSV sumber tidak ditemukan."

            kolom_wajib = {
                "kode_barang",
                "nama_barang",
                "kategori",
                "satuan",
                "harga_beli",
                "harga_jual",
                "stok",
            }
            berhasil = 0
            gagal: list[str] = []
            peringatan_rugi: list[str] = []

            with sumber.open("r", newline="", encoding="utf-8-sig") as f:
                reader = csv.DictReader(f)
                if not reader.fieldnames:
                    return False, "Berkas CSV kosong atau tidak memiliki header kolom."
                header_bersih = {
                    (h or "").strip().lower() for h in reader.fieldnames
                }
                kurang = sorted(kolom_wajib - header_bersih)
                if kurang:
                    return (
                        False,
                        f"Kolom wajib CSV tidak lengkap: {', '.join(kurang)}.",
                    )

                for nomor_baris, raw in enumerate(reader, start=2):
                    baris = {
                        (k or "").strip().lower(): ("" if v is None else str(v).strip())
                        for k, v in raw.items()
                        if k is not None
                    }
                    if not any(baris.values()):
                        continue
                    try:
                        data_valid = validasi_data_barang(baris, wajib_stok=True)
                        self.db.tambah_barang(data_valid, pelaku=role_bersih)
                        berhasil += 1
                        if data_valid["harga_jual"] < data_valid["harga_beli"]:
                            peringatan_rugi.append(data_valid["kode_barang"])
                    except (ValidationError, ValueError, OverflowError) as err:
                        gagal.append(f"Baris {nomor_baris}: {err}")

            if berhasil == 0 and not gagal:
                return False, "Tidak ada baris data produk yang ditemukan di berkas CSV."

            ringkasan = f"Impor selesai: {berhasil} produk ditambahkan"
            if gagal:
                contoh = "; ".join(gagal[:5])
                sisa = f" (+{len(gagal) - 5} lainnya)" if len(gagal) > 5 else ""
                ringkasan += f", {len(gagal)} baris dilewati ({contoh}{sisa})."
            else:
                ringkasan += "."
            if peringatan_rugi:
                ringkasan += (
                    f" Peringatan: {len(peringatan_rugi)} produk memiliki harga jual di bawah "
                    f"harga beli ({', '.join(peringatan_rugi[:5])})."
                )
            return berhasil > 0, ringkasan
        except (ValidationError, PermissionError, UnicodeDecodeError, csv.Error, OSError) as err:
            return False, str(err)
