"""
Modul Autentikasi PIN dan Kontrol Hak Akses Peran (Pertemuan 9 & 10)
PIC: YUKEN VELINO (15260767) - Kelompok 4 Dasar Pemrograman 15.1C.30
"""

import hmac

from app.database.db_manager import DatabaseManager, hash_pin
from app.services.validator import ValidationError, validasi_pin, validasi_role

ROLE_OWNER = "OWNER"
ROLE_KARYAWAN = "KARYAWAN"

HAK_AKSES = {
    ROLE_OWNER: {
        "lihat_harga_beli": True,
        "lihat_nilai_modal": True,
        "kelola_barang": True,
        "transaksi_mutasi": True,
        "lihat_riwayat": True,
        "akses_laporan_pandas": True,
        "ubah_pin": True,
    },
    ROLE_KARYAWAN: {
        "lihat_harga_beli": False,
        "lihat_nilai_modal": False,
        "kelola_barang": False,
        "transaksi_mutasi": True,
        "lihat_riwayat": True,
        "akses_laporan_pandas": False,
        "ubah_pin": False,
    },
}


class AuthService:
    """Layanan verifikasi PIN dan pemeriksaan izin fitur berdasarkan peran."""

    def __init__(self, db: DatabaseManager) -> None:
        self.db = db

    def verifikasi_login(self, role: str, pin: str) -> tuple[bool, str]:
        """Memverifikasi kombinasi peran dan PIN terhadap hash di basis data."""
        try:
            role_bersih = validasi_role(role)
            pin_bersih = validasi_pin(pin)
        except ValidationError as err:
            return False, str(err)

        hash_tersimpan = self.db.get_pin_hash(role_bersih)
        if not hash_tersimpan:
            return False, f"Pengaturan PIN untuk peran {role_bersih} belum tersedia."

        hash_input = hash_pin(pin_bersih, role_bersih)
        if not hmac.compare_digest(hash_tersimpan, hash_input):
            return False, "PIN tidak sesuai. Silakan periksa kembali."

        return True, f"Berhasil masuk sebagai {role_bersih}."

    def punya_izin(self, role: str, fitur: str) -> bool:
        """Mengembalikan True jika peran memiliki hak akses atas fitur tertentu."""
        try:
            role_bersih = validasi_role(role)
        except ValidationError:
            return False
        return bool(HAK_AKSES.get(role_bersih, {}).get(fitur, False))

    def pastikan_izin(self, role: str, fitur: str) -> None:
        """Melempar PermissionError apabila peran tidak diizinkan mengakses fitur."""
        if not self.punya_izin(role, fitur):
            raise PermissionError(
                f"Akses ditolak: peran '{role}' tidak memiliki izin untuk '{fitur}'."
            )

    def ubah_pin(
        self,
        role_aktif: str,
        role_target: str,
        pin_owner_saat_ini: str,
        pin_baru: str,
    ) -> tuple[bool, str]:
        """Mengubah PIN peran target (hanya diizinkan bagi Owner setelah konfirmasi PIN)."""
        try:
            role_aktif_bersih = validasi_role(role_aktif)
            self.pastikan_izin(role_aktif_bersih, "ubah_pin")
            role_target_bersih = validasi_role(role_target)
            pin_lama_bersih = validasi_pin(pin_owner_saat_ini)
            pin_baru_bersih = validasi_pin(pin_baru)
        except (ValidationError, PermissionError) as err:
            return False, str(err)

        hash_owner = self.db.get_pin_hash(ROLE_OWNER)
        if not hash_owner or not hmac.compare_digest(
            hash_owner, hash_pin(pin_lama_bersih, ROLE_OWNER)
        ):
            return False, "PIN Owner saat ini tidak sesuai."

        hash_baru = hash_pin(pin_baru_bersih, role_target_bersih)
        self.db.update_pin_hash(role_target_bersih, hash_baru)
        return True, f"PIN untuk peran {role_target_bersih} berhasil diperbarui."
