"""
Modul Autentikasi PIN dan Kontrol Hak Akses Peran (Pertemuan 9 & 10)
PIC: YUKEN VELINO (15260767) - Kelompok 4 Dasar Pemrograman 15.1C.30
"""

import math
import time

from app.database.db_manager import (
    DEFAULT_PIN_KARYAWAN,
    DEFAULT_PIN_OWNER,
    DatabaseManager,
    hash_pin,
    verifikasi_hash_pin,
)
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
        "backup_restore": True,
        "kelola_profil": True,
    },
    ROLE_KARYAWAN: {
        "lihat_harga_beli": False,
        "lihat_nilai_modal": False,
        "kelola_barang": False,
        "transaksi_mutasi": True,
        "lihat_riwayat": True,
        "akses_laporan_pandas": False,
        "ubah_pin": False,
        "backup_restore": False,
        "kelola_profil": False,
    },
}


class AuthService:
    """Layanan verifikasi PIN dan pemeriksaan izin fitur berdasarkan peran."""

    def __init__(
        self,
        db: DatabaseManager,
        maks_percobaan: int = 5,
        durasi_kunci_detik: int = 30,
    ) -> None:
        self.db = db
        self.maks_percobaan = maks_percobaan
        self.durasi_kunci_detik = durasi_kunci_detik
        self._gagal_beruntun: dict[str, int] = {}
        self._terkunci_hingga: dict[str, float] = {}

    def _sisa_kunci(self, role: str) -> int:
        batas = self._terkunci_hingga.get(role, 0.0)
        selisih = batas - time.monotonic()
        if selisih > 0:
            return int(math.ceil(selisih))
        if batas > 0.0:
            self._terkunci_hingga.pop(role, None)
            self._gagal_beruntun[role] = 0
        return 0

    def verifikasi_login(self, role: str, pin: str) -> tuple[bool, str]:
        """Memverifikasi kombinasi peran dan PIN terhadap hash di basis data."""
        try:
            role_bersih = validasi_role(role)
            sisa_detik = self._sisa_kunci(role_bersih)
            if sisa_detik > 0:
                return (
                    False,
                    f"Terlalu banyak percobaan PIN salah. Tunggu {sisa_detik} detik.",
                )
            pin_bersih = validasi_pin(pin)
        except ValidationError as err:
            return False, str(err)

        hash_tersimpan = self.db.get_pin_hash(role_bersih)
        if not hash_tersimpan:
            return False, f"Pengaturan PIN untuk peran {role_bersih} belum tersedia."

        if not verifikasi_hash_pin(pin_bersih, role_bersih, hash_tersimpan):
            hitungan = self._gagal_beruntun.get(role_bersih, 0) + 1
            self._gagal_beruntun[role_bersih] = hitungan
            if hitungan >= self.maks_percobaan:
                self._terkunci_hingga[role_bersih] = (
                    time.monotonic() + self.durasi_kunci_detik
                )
                return (
                    False,
                    f"PIN salah {self.maks_percobaan} kali. "
                    f"Coba lagi dalam {self.durasi_kunci_detik} detik.",
                )
            sisa_coba = self.maks_percobaan - hitungan
            return False, f"PIN tidak sesuai. Sisa percobaan: {sisa_coba}."

        self._gagal_beruntun[role_bersih] = 0
        self._terkunci_hingga.pop(role_bersih, None)
        return True, f"Berhasil masuk sebagai {role_bersih}."

    def masih_pakai_pin_bawaan(self) -> bool:
        """Mengembalikan True bila salah satu peran masih memakai PIN bawaan awal."""
        hash_owner = self.db.get_pin_hash(ROLE_OWNER)
        hash_karyawan = self.db.get_pin_hash(ROLE_KARYAWAN)
        owner_default = bool(
            hash_owner and verifikasi_hash_pin(DEFAULT_PIN_OWNER, ROLE_OWNER, hash_owner)
        )
        karyawan_default = bool(
            hash_karyawan
            and verifikasi_hash_pin(DEFAULT_PIN_KARYAWAN, ROLE_KARYAWAN, hash_karyawan)
        )
        return owner_default or karyawan_default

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
        if not hash_owner or not verifikasi_hash_pin(
            pin_lama_bersih, ROLE_OWNER, hash_owner
        ):
            return False, "PIN Owner saat ini tidak sesuai."

        hash_target = self.db.get_pin_hash(role_target_bersih)
        if (role_target_bersih == ROLE_OWNER and pin_baru_bersih == pin_lama_bersih) or (
            hash_target and verifikasi_hash_pin(pin_baru_bersih, role_target_bersih, hash_target)
        ):
            return False, "PIN baru tidak boleh sama dengan PIN saat ini."

        hash_baru = hash_pin(pin_baru_bersih, role_target_bersih)
        self.db.update_pin_hash(role_target_bersih, hash_baru)
        return True, f"PIN untuk peran {role_target_bersih} berhasil diperbarui."
