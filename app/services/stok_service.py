"""
Modul Layanan Inventaris, Mutasi Stok, dan Ringkasan Aset (Pertemuan 9 & 10)
PIC: YUKEN VELINO (15260767) - Kelompok 4 Dasar Pemrograman 15.1C.30
"""

# =====================================================================
# GAMBARAN BESAR FILE INI
# File ini adalah 'otak bisnis' aplikasi. Semua tombol di layar (UI) tidak
# langsung mengubah database, tapi lewat fungsi-fungsi di sini dulu.
# Alurnya selalu: cek peran (Owner/Karyawan) -> validasi input -> simpan ke DB.
# Fungsi yang MENGUBAH data mengembalikan (True/False, pesan) supaya layar tahu harus
# menampilkan pesan sukses atau pesan error.
# =====================================================================
#
# csv     : untuk baca/tulis file tabel sederhana (.csv) saat impor barang massal
# Path    : untuk mengolah alamat file/folder
# sqlite3 : database bawaan Python (dipakai di sini hanya untuk menangkap error-nya)
import csv
from pathlib import Path
import sqlite3

# Modul buatan sendiri: DB (penyimpanan), Auth (hak akses), Validator (cek input)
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


# [STATUS][P04-Percabangan] Penentu status stok KRITIS / AMAN
# Aturan bisnis (PRD bagian 5 no. 4):
#   stok <= batas minimum -> 'KRITIS' (barang hampir habis, harus segera belanja)
#   stok >  batas minimum -> 'AMAN'
# Contoh: stok 3, minimum 5 -> KRITIS. Stok 10, minimum 5 -> AMAN.
def cek_status_stok(stok: int, min_stok: int = 5) -> str:
    """Menentukan status stok: KRITIS jika stok <= min_stok, sebaliknya AMAN."""
    if stok <= min_stok:  # <= artinya 'kurang dari atau sama dengan'
        return "KRITIS"
    return "AMAN"


# [KEUANGAN][P05-Perulangan] Hitung ringkasan gudang (kartu angka di dashboard)
# Menghasilkan 4 angka:
#   total_sku    = jumlah JENIS barang (bukan jumlah unit)
#   total_unit   = total seluruh unit stok fisik semua barang
#   total_kritis = berapa jenis barang yang statusnya KRITIS
#   total_aset   = NILAI MODAL GUDANG = jumlah dari (stok x harga beli) tiap barang
#                  Rumus PRD: Total Nilai Modal = SUM(Stok_i x HargaBeli_i)
#                  Contoh: (10 pcs x Rp2.000) + (5 rim x Rp40.000) = Rp220.000
# Kalau tampilkan_modal=False (login sebagai Karyawan), total_aset = None
# karena Karyawan tidak boleh tahu harga modal.
def hitung_ringkasan_inventaris(
    daftar_barang: list[dict], tampilkan_modal: bool = True
) -> dict:
    """Menghitung metrik ringkasan persediaan gudang dari daftar barang."""
    # len() = menghitung banyaknya barang di dalam list
    total_sku = len(daftar_barang)
    # Jumlahkan kolom stok dari setiap barang
    total_unit = sum(int(item["stok"]) for item in daftar_barang)
    # Hitung 1 untuk setiap barang yang stoknya <= batas minimum (status KRITIS)
    total_kritis = sum(
        1 for item in daftar_barang if int(item["stok"]) <= int(item["min_stok"])
    )
    # RUMUS UTAMA KEUANGAN: stok x harga_beli, lalu dijumlah semua (hanya jika boleh lihat modal)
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


# [LAYANAN] Kelas StokService = pusat semua operasi persediaan
# Diibaratkan 'admin gudang': menerima permintaan dari layar, memeriksa
# izin & input, lalu menyuruh DatabaseManager menyimpan datanya.
class StokService:
    """Layanan operasional persediaan yang menghubungkan UI, validasi, auth, dan DB."""

    # Saat dibuat, layanan ini memegang koneksi database (db) dan pemeriksa hak akses (auth)
    def __init__(self, db: DatabaseManager, auth: AuthService | None = None) -> None:
        self.db = db
        self.auth = auth or AuthService(db)

    # [LOGIN/ROLE][P05-Perulangan] Ambil daftar barang untuk ditampilkan di tabel
    # - kata_kunci   : untuk fitur pencarian (nama/kode barang)
    # - hanya_kritis : jika True, hanya tampilkan barang berstatus KRITIS
    # - Jika yang login Karyawan, kolom harga_beli dikosongkan (None) supaya
    #   harga modal tidak terlihat di layar.
    def daftar_barang(
        self,
        role: str = "OWNER",
        kata_kunci: str = "",
        hanya_kritis: bool = False,
    ) -> list[dict]:
        """Mengambil daftar barang dengan status stok dan penyaringan peran/kritis."""
        # Cek: apakah peran ini boleh melihat harga beli? (Owner = ya, Karyawan = tidak)
        boleh_lihat_beli = self.auth.punya_izin(role, "lihat_harga_beli")
        hasil = []
        # Ulangi untuk setiap barang dari database
        for item in self.db.get_semua_barang(kata_kunci=kata_kunci):
            # Salin data barang ke dict baru supaya data asli tidak ikut berubah
            baris = dict(item)
            status = cek_status_stok(int(baris["stok"]), int(baris["min_stok"]))
            # Filter: kalau user minta 'hanya kritis' dan barang ini AMAN, lewati (continue)
            if hanya_kritis and status != "KRITIS":
                continue
            baris["status"] = status
            # Sembunyikan harga beli untuk Karyawan
            if not boleh_lihat_beli:
                baris["harga_beli"] = None
            hasil.append(baris)
        return hasil

    # [KEUANGAN][LOGIN/ROLE] Ringkasan dashboard sesuai peran
    # Owner melihat Total Nilai Modal, Karyawan tidak (total_aset = None).
    def ringkasan(self, role: str = "OWNER") -> dict:
        """Mengembalikan ringkasan inventaris; total_aset bernilai None untuk Karyawan."""
        boleh_modal = self.auth.punya_izin(role, "lihat_nilai_modal")
        semua = self.db.get_semua_barang()
        return hitung_ringkasan_inventaris(semua, tampilkan_modal=boleh_modal)

    # [BARANG] Tambah barang baru (KHUSUS OWNER)
    # Langkah: 1) cek peran valid  2) cek izin 'kelola_barang'
    #          3) validasi semua isian form  4) simpan ke database.
    # Jika ada yang gagal, error ditangkap di 'except' dan dikembalikan sebagai pesan.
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
        # [P10-Eksepsi] Tangkap semua jenis error yang mungkin, ubah jadi pesan untuk layar
        except (ValidationError, PermissionError, ValueError, OverflowError) as err:
            return False, str(err)

    # [BARANG] Ubah/edit data barang (KHUSUS OWNER)
    # Stok tidak ikut diubah di sini (wajib_stok=False). Stok hanya boleh berubah
    # lewat transaksi masuk/keluar supaya riwayatnya tercatat rapi.
    def ubah_barang(self, role: str, barang_id: int, data: dict) -> tuple[bool, str]:
        """Memperbarui data master barang (khusus Owner)."""
        try:
            role_bersih = validasi_role(role)
            self.auth.pastikan_izin(role_bersih, "kelola_barang")
            data_valid = validasi_data_barang(data, wajib_stok=False)
            berhasil = self.db.update_barang(barang_id, data_valid)
            # update_barang mengembalikan False jika ID barang tidak ada di database
            if not berhasil:
                return False, "Barang tidak ditemukan di basis data."
            return True, f"Data barang '{data_valid['nama_barang']}' berhasil diperbarui."
        except (ValidationError, PermissionError, ValueError, OverflowError) as err:
            return False, str(err)

    # [BARANG] Hapus barang (KHUSUS OWNER)
    # Barang dicari dulu; kalau tidak ada, beri pesan 'tidak ditemukan'.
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

    # [MUTASI] Transaksi BARANG MASUK (stok bertambah)
    # Contoh: datang kiriman 20 pcs dari pemasok -> stok lama 10 jadi 30.
    # Boleh dilakukan Owner maupun Karyawan (izin 'transaksi_mutasi').
    # Jumlah wajib bilangan bulat minimal 1 dan tidak melebihi MAX_STOK.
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
            # Simpan ke DB: stok ditambah + dicatat ke tabel riwayat mutasi (siapa, kapan, berapa)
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

    # [MUTASI][VALIDASI][P04-Percabangan] Transaksi BARANG KELUAR + ANTI STOK MINUS
    # Contoh: terjual 5 pcs -> stok 30 jadi 25.
    # ATURAN PENTING: barang keluar TIDAK BOLEH lebih banyak dari stok yang ada.
    # Kalau stok 3 tapi diminta keluar 5 -> ditolak dengan pesan 'Stok tidak mencukupi'.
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
            # Ambil data barang terbaru dari DB untuk tahu stok saat ini
            barang = self.db.get_barang_by_id(barang_id)
            if barang is None:
                return False, "Barang tidak ditemukan di basis data."

            # PENJAGA ANTI-MINUS: akan memunculkan error jika jumlah keluar > stok sekarang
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

    # [MUTASI][VALIDASI] Transaksi MASSAL (banyak barang sekaligus)
    # Prinsip ALL-OR-NOTHING (semua atau tidak sama sekali):
    #   TAHAP 1 = periksa SEMUA barang dulu (ada? jumlah valid? stok cukup?).
    #   TAHAP 2 = baru simpan ke DB setelah semuanya lolos.
    # Jadi kalau 1 barang saja gagal, tidak ada satu pun yang disimpan.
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
            # Rapikan teks jenis: hapus spasi & jadikan huruf besar ('masuk' -> 'MASUK')
            jenis_bersih = str(jenis or "").strip().upper()
            if jenis_bersih not in ("MASUK", "KELUAR"):
                raise ValidationError("Jenis transaksi harus 'MASUK' atau 'KELUAR'.")
            ket_valid = validasi_keterangan(keterangan)
            if not daftar_item:
                raise ValidationError("Isi minimal satu kuantitas barang terlebih dahulu.")

            # item_valid       : daftar (id_barang, jumlah) yang sudah lolos pemeriksaan
            # akumulasi_keluar : total yang diminta keluar per barang (kalau barang sama muncul 2x)
            # barang_cache     : simpanan sementara data barang agar tidak bolak-balik ke DB
            item_valid: list[tuple[int, int]] = []
            akumulasi_keluar: dict[int, int] = {}
            barang_cache: dict[int, dict] = {}

            # TAHAP 1: pemeriksaan setiap baris permintaan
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
                # Khusus KELUAR: jumlahkan dengan permintaan sebelumnya untuk barang yang sama,
                # lalu cek apakah totalnya masih <= stok (anti-minus versi massal).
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

            # TAHAP 2: semua lolos -> simpan satu per satu ke database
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

    # [MUTASI][LOGIN/ROLE] Ambil riwayat transaksi masuk/keluar
    # filter_jenis: 'SEMUA', 'MASUK', atau 'KELUAR'.
    def riwayat_mutasi(
        self, role: str = "OWNER", filter_jenis: str = "SEMUA"
    ) -> list[dict]:
        """Mengambil daftar riwayat transaksi mutasi dengan filter opsional."""
        self.auth.pastikan_izin(role, "lihat_riwayat")
        return self.db.get_riwayat_mutasi(filter_jenis=filter_jenis)

    # [BACKUP] Cadangkan (backup) database ke file lain (KHUSUS OWNER)
    # Gunanya: kalau komputer rusak / data terhapus, data bisa dipulihkan.
    def backup_database(self, role: str, path_tujuan: str | Path) -> tuple[bool, str]:
        """Mencadangkan basis data ke berkas tujuan (khusus Owner)."""
        try:
            role_bersih = validasi_role(role)
            self.auth.pastikan_izin(role_bersih, "backup_restore")
            tujuan = self.db.backup_database(path_tujuan)
            return True, f"Cadangan basis data berhasil disimpan ke {tujuan.name}."
        except (ValidationError, PermissionError, ValueError, sqlite3.Error, OSError) as err:
            return False, str(err)

    # [PROFIL] Ambil nama gudang & nama pemilik
    # CATATAN: fungsi ini dan 3 fungsi setelahnya (ubah_profil_gudang, buat_template_csv,
    # impor_csv_barang) DITULIS DUA KALI di file ini. Python memakai versi yang
    # paling bawah (yang kedua), versi pertama ini otomatis tertimpa. Isinya identik.
    def get_profil_gudang(self) -> dict[str, str]:
        """Mengambil profil gudang (nama gudang dan nama owner)."""
        return self.db.get_profil_gudang()

    # [PROFIL] Ubah nama gudang & pemilik (KHUSUS OWNER), maksimal 80 karakter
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

    # [CSV] Buat file contoh (template) CSV untuk impor barang massal (KHUSUS OWNER)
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

    # [CSV] Impor banyak barang dari file CSV (lihat penjelasan lengkap di versi kedua di bawah)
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

    # [BACKUP] Pulihkan (restore) database dari file cadangan (KHUSUS OWNER)
    # Data sekarang akan diganti dengan isi file cadangan.
    def restore_database(self, role: str, path_sumber: str | Path) -> tuple[bool, str]:
        """Memulihkan basis data dari berkas cadangan (khusus Owner)."""
        try:
            role_bersih = validasi_role(role)
            self.auth.pastikan_izin(role_bersih, "backup_restore")
            self.db.restore_database(path_sumber)
            return True, "Basis data berhasil dipulihkan dari berkas cadangan."
        except (ValidationError, PermissionError, ValueError, sqlite3.Error, OSError) as err:
            return False, str(err)

    # [PROFIL] Ambil nama gudang & nama pemilik (versi yang AKTIF dipakai)
    def get_profil_gudang(self) -> dict[str, str]:
        """Mengambil profil gudang (nama gudang dan nama owner)."""
        return self.db.get_profil_gudang()

    # [PROFIL] Ubah nama gudang & nama pemilik (KHUSUS OWNER) - versi AKTIF
    # Keduanya divalidasi: tidak boleh kosong, maksimal 80 karakter.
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

    # [CSV] Buat file template CSV (KHUSUS OWNER) - versi AKTIF
    # Isi file: 1 baris judul kolom + 1 baris contoh barang (Spidol Snowman).
    # encoding 'utf-8-sig' supaya file bisa langsung dibuka rapi di Microsoft Excel.
    def buat_template_csv(
        self, role: str, path_tujuan: str | Path
    ) -> tuple[bool, str]:
        """Membuat berkas template CSV impor barang massal (khusus Owner)."""
        try:
            role_bersih = validasi_role(role)
            self.auth.pastikan_izin(role_bersih, "kelola_barang")
            tujuan = Path(path_tujuan)
            # Buat foldernya dulu kalau belum ada
            tujuan.parent.mkdir(parents=True, exist_ok=True)
            with tujuan.open("w", newline="", encoding="utf-8-sig") as f:
                writer = csv.writer(f, lineterminator="\n")
                # Baris 1 CSV: nama-nama kolom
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
                # Baris 2 CSV: contoh pengisian (harga beli 6000, harga jual 8500, stok 20, minimum 5)
                writer.writerow(
                    ["ATK99", "Spidol Snowman Hitam", "ATK", "Pcs", 6000, 8500, 20, 5]
                )
            return True, f"Template CSV berhasil disimpan ke {tujuan.name}."
        except (ValidationError, PermissionError, OSError) as err:
            return False, str(err)

    # [CSV][VALIDASI] Impor barang massal dari file CSV (KHUSUS OWNER) - versi AKTIF
    # Alur:
    #   1) Pastikan file ada.
    #   2) Pastikan semua kolom wajib ada di baris judul.
    #   3) Baca baris demi baris: validasi lalu simpan. Baris yang salah DILEWATI
    #      (tidak menggagalkan baris lain) dan dicatat nomornya.
    #   4) Beri ringkasan: berapa berhasil, berapa gagal, dan peringatan RUGI
    #      (barang yang harga jualnya lebih kecil dari harga beli).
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

            # Kolom yang WAJIB ada di file CSV (min_stok boleh tidak ada, default 5)
            kolom_wajib = {
                "kode_barang",
                "nama_barang",
                "kategori",
                "satuan",
                "harga_beli",
                "harga_jual",
                "stok",
            }
            # berhasil        : penghitung barang yang sukses masuk
            # gagal           : daftar pesan error per baris
            # peringatan_rugi : daftar kode barang yang harga jual < harga beli
            berhasil = 0
            gagal: list[str] = []
            peringatan_rugi: list[str] = []

            with sumber.open("r", newline="", encoding="utf-8-sig") as f:
                # DictReader membaca CSV menjadi dict per baris: {'kode_barang': 'ATK01', ...}
                reader = csv.DictReader(f)
                if not reader.fieldnames:
                    return False, "Berkas CSV kosong atau tidak memiliki header kolom."
                # Rapikan nama kolom (hapus spasi, huruf kecil) supaya 'Kode_Barang ' tetap dikenali
                header_bersih = {
                    (h or "").strip().lower() for h in reader.fieldnames
                }
                # Operasi himpunan (set): kolom wajib dikurangi kolom yang ada = kolom yang KURANG
                kurang = sorted(kolom_wajib - header_bersih)
                if kurang:
                    return (
                        False,
                        f"Kolom wajib CSV tidak lengkap: {', '.join(kurang)}.",
                    )

                # Mulai dari 2 karena baris 1 adalah judul kolom (supaya nomor baris sama dengan di Excel)
                for nomor_baris, raw in enumerate(reader, start=2):
                    baris = {
                        (k or "").strip().lower(): ("" if v is None else str(v).strip())
                        for k, v in raw.items()
                        if k is not None
                    }
                    # Lewati baris yang benar-benar kosong
                    if not any(baris.values()):
                        continue
                    try:
                        data_valid = validasi_data_barang(baris, wajib_stok=True)
                        self.db.tambah_barang(data_valid, pelaku=role_bersih)
                        berhasil += 1
                        # [KEUANGAN] Deteksi potensi rugi: harga jual lebih murah dari harga beli
                        if data_valid["harga_jual"] < data_valid["harga_beli"]:
                            peringatan_rugi.append(data_valid["kode_barang"])
                    # Baris ini salah -> catat pesannya, lanjut ke baris berikutnya
                    except (ValidationError, ValueError, OverflowError) as err:
                        gagal.append(f"Baris {nomor_baris}: {err}")

            if berhasil == 0 and not gagal:
                return False, "Tidak ada baris data produk yang ditemukan di berkas CSV."

            # Susun pesan ringkasan; maksimal 5 contoh error ditampilkan supaya pesan tidak kepanjangan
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
            # Dianggap sukses (True) jika minimal 1 barang berhasil masuk
            return berhasil > 0, ringkasan
        except (ValidationError, PermissionError, UnicodeDecodeError, csv.Error, OSError) as err:
            return False, str(err)
