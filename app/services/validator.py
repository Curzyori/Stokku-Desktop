"""
Modul Validasi Input dan Penanganan Eksepsi (Pertemuan 9 & 10)
PIC: YUKEN VELINO (15260767) - Kelompok 4 Dasar Pemrograman 15.1C.30
"""

# =====================================================================
# GAMBARAN BESAR FILE INI
# File ini adalah 'satpam input'. Semua yang diketik pengguna (kode barang,
# harga, jumlah, PIN, dll) diperiksa di sini SEBELUM disimpan ke database.
# Kalau input salah, fungsi akan 'raise ValidationError' berisi pesan yang
# ramah, lalu pesan itu ditampilkan ke layar oleh pemanggilnya.
# =====================================================================
#
# re = modul 'regular expression' untuk mencocokkan pola teks (misal: format angka)
import re

# [VALIDASI] Batas maksimal angka supaya tidak ada input ngawur/berlebihan
# MAX_HARGA = Rp1 triliun, MAX_STOK = 1 miliar unit (garis bawah _ cuma pemisah biar mudah dibaca)
MAX_HARGA = 1_000_000_000_000
MAX_STOK = 1_000_000_000

# Pola angka yang diterima:
#   _POLA_ANGKA_POLOS  : angka biasa, contoh 10000 atau -5
#   _POLA_RIBUAN_TITIK : pakai titik ribuan gaya Indonesia, contoh 10.000 / 1.500.000
#   _POLA_RIBUAN_KOMA  : pakai koma ribuan gaya Inggris, contoh 10,000
_POLA_ANGKA_POLOS = re.compile(r"^-?\d+$")
_POLA_RIBUAN_TITIK = re.compile(r"^-?\d{1,3}(\.\d{3})+$")
_POLA_RIBUAN_KOMA = re.compile(r"^-?\d{1,3}(,\d{3})+$")


# [VALIDASI][P10-Eksepsi] Jenis error buatan sendiri khusus kesalahan input
# Turunan dari ValueError, jadi bisa ditangkap dengan 'except ValidationError'.
class ValidationError(ValueError):
    """Eksepsi khusus untuk kesalahan validasi input pengguna."""


# Cek apakah teks mengandung karakter tak terlihat (Enter, Tab, dll).
# Kode ASCII < 32 dan 127 adalah karakter kontrol, bukan huruf/angka.
def _ada_karakter_kontrol(teks: str) -> bool:
    return any(ord(ch) < 32 or ord(ch) == 127 for ch in teks)


# [VALIDASI][P03-String] Validasi KODE BARANG
# Aturan: tidak boleh kosong, hanya huruf & angka, panjang 2-20 karakter.
# Otomatis jadi HURUF BESAR: ' atk01 ' -> 'ATK01'.
def validasi_kode_barang(kode: str) -> str:
    """Menormalkan dan memeriksa format kode barang (alfanumerik, 2-20 karakter)."""
    # strip() = buang spasi di awal/akhir, upper() = jadikan huruf kapital
    kode_bersih = ("" if kode is None else str(kode)).strip().upper()
    if not kode_bersih:
        raise ValidationError("Kode barang tidak boleh kosong.")
    # isalnum() = True kalau isinya hanya huruf/angka (tanpa spasi atau simbol)
    if not kode_bersih.isalnum():
        raise ValidationError("Kode barang hanya boleh berupa huruf dan angka.")
    if not (2 <= len(kode_bersih) <= 20):
        raise ValidationError(
            "Kode barang harus terdiri dari 2 sampai 20 karakter alfanumerik."
        )
    return kode_bersih


# [VALIDASI] Validasi TEKS umum (nama barang, kategori, satuan, nama gudang, dll)
# Aturan: tidak ada karakter kontrol, panjang antara min_len dan max_len.
def validasi_teks(
    teks: str, nama_field: str, min_len: int = 1, max_len: int = 100
) -> str:
    """Memastikan input teks bersih dari karakter kontrol dan memenuhi batas panjang."""
    mentah = "" if teks is None else str(teks)
    if _ada_karakter_kontrol(mentah):
        raise ValidationError(
            f"{nama_field} tidak boleh mengandung karakter baris baru atau kontrol."
        )
    hasil = mentah.strip()
    if len(hasil) < min_len:
        if min_len <= 1:
            raise ValidationError(f"{nama_field} tidak boleh kosong.")
        raise ValidationError(f"{nama_field} minimal {min_len} karakter.")
    if len(hasil) > max_len:
        raise ValidationError(f"{nama_field} maksimal {max_len} karakter.")
    return hasil


# [VALIDASI] Validasi KETERANGAN transaksi (boleh kosong, maksimal 150 karakter)
def validasi_keterangan(teks: str | None, max_len: int = 150) -> str:
    """Memvalidasi keterangan transaksi opsional agar aman dari karakter kontrol dan panjang berlebih."""
    if teks is None:
        return ""
    mentah = str(teks)
    if _ada_karakter_kontrol(mentah):
        raise ValidationError(
            "Keterangan tidak boleh mengandung karakter baris baru atau kontrol."
        )
    hasil = mentah.strip()
    if len(hasil) > max_len:
        raise ValidationError(f"Keterangan maksimal {max_len} karakter.")
    return hasil


# [VALIDASI][P04-Percabangan] Validasi ANGKA BULAT (harga, stok, jumlah transaksi)
# Menerima: 10000, '10000', '10.000', '10,000'. Menolak: '10.5', 'abc', True, 3.14.
# Lalu cek rentang: tidak boleh < min_val dan tidak boleh > max_val.
def validasi_bilangan_bulat(
    nilai,
    nama_field: str = "Nilai",
    min_val: int = 0,
    max_val: int | None = None,
) -> int:
    """Mengonversi input ke bilangan bulat (mendukung pemisah ribuan) dan cek rentang."""
    # Tolak bool (True/False) dan desimal (float), karena stok/harga harus bilangan bulat
    if isinstance(nilai, bool) or isinstance(nilai, float):
        raise ValidationError(f"{nama_field} harus berupa bilangan bulat.")

    # Kalau sudah int, langsung pakai. Kalau teks, cek polanya dulu.
    if isinstance(nilai, int):
        angka = nilai
    else:
        teks = str(nilai).strip() if nilai is not None else ""
        if not teks:
            raise ValidationError(f"{nama_field} tidak boleh kosong.")
        # Cocokkan dengan salah satu dari 3 pola angka yang diizinkan
        if not (
            _POLA_ANGKA_POLOS.match(teks)
            or _POLA_RIBUAN_TITIK.match(teks)
            or _POLA_RIBUAN_KOMA.match(teks)
        ):
            raise ValidationError(
                f"{nama_field} harus berupa bilangan bulat (contoh: 10000 atau 10.000)."
            )
        # Buang titik/koma pemisah ribuan: '10.000' -> '10000', lalu ubah ke int
        teks_bersih = teks.replace(".", "").replace(",", "")
        try:
            angka = int(teks_bersih)
        except (ValueError, TypeError) as err:
            raise ValidationError(f"{nama_field} harus berupa bilangan bulat.") from err

    # Cek batas bawah (misal jumlah transaksi minimal 1, harga minimal 0)
    if angka < min_val:
        if min_val == 1:
            raise ValidationError(f"{nama_field} harus bernilai minimal 1.")
        raise ValidationError(f"{nama_field} tidak boleh kurang dari {min_val}.")

    # Cek batas atas (misal stok maksimal 1 miliar)
    if max_val is not None and angka > max_val:
        raise ValidationError(
            f"{nama_field} melebihi batas maksimal ({max_val:,})."
        )

    return angka


# [VALIDASI][MUTASI][P04-Percabangan] ANTI STOK MINUS (aturan bisnis paling penting)
# Barang keluar ditolak jika:
#   - jumlah keluar <= 0, atau
#   - jumlah keluar > stok yang tersedia (stok akan jadi minus).
# Contoh: stok 3 pcs, mau keluar 5 -> error 'Stok tidak mencukupi. Sisa stok fisik saat ini: 3 pcs.'
def validasi_stok_keluar(stok_saat_ini: int, jumlah_keluar: int, satuan: str = "") -> None:
    """Memastikan transaksi barang keluar tidak menyebabkan stok negatif."""
    if jumlah_keluar <= 0:
        raise ValidationError("Jumlah barang keluar harus minimal 1.")
    # PENJAGA ANTI-MINUS: jumlah keluar lebih besar dari stok -> TOLAK
    if jumlah_keluar > stok_saat_ini:
        akhiran = f" {satuan}" if satuan else ""
        raise ValidationError(
            f"Stok tidak mencukupi. Sisa stok fisik saat ini: {stok_saat_ini}{akhiran}."
        )


# [VALIDASI][LOGIN/ROLE] Validasi PIN login: harus 4 sampai 6 digit angka
def validasi_pin(pin: str) -> str:
    """Memastikan PIN terdiri dari 4 hingga 6 digit angka."""
    pin_bersih = str(pin).strip() if pin is not None else ""
    if not pin_bersih.isdigit() or not (4 <= len(pin_bersih) <= 6):
        raise ValidationError("PIN harus berupa 4 sampai 6 digit angka.")
    return pin_bersih


# [VALIDASI][LOGIN/ROLE] Validasi PERAN: hanya 'OWNER' atau 'KARYAWAN'
def validasi_role(role: str) -> str:
    """Memastikan peran pengguna valid ('OWNER' atau 'KARYAWAN')."""
    role_bersih = str(role).strip().upper() if role is not None else ""
    if role_bersih not in ("OWNER", "KARYAWAN"):
        raise ValidationError("Peran harus berupa 'OWNER' atau 'KARYAWAN'.")
    return role_bersih


# [VALIDASI][BARANG] Validasi SELURUH isian form barang sekaligus
# Setiap kolom diperiksa dengan fungsi validasi di atas, hasilnya dict bersih.
# wajib_stok=True  -> dipakai saat TAMBAH barang (kode & stok awal wajib diisi)
# wajib_stok=False -> dipakai saat EDIT barang (stok tidak ikut diubah)
def validasi_data_barang(data: dict, wajib_stok: bool = True) -> dict:
    """Memvalidasi dan menormalkan kamus data barang untuk tambah atau ubah."""
    if not isinstance(data, dict):
        raise ValidationError("Data barang harus berupa dictionary.")

    hasil = {
        "nama_barang": validasi_teks(
            data.get("nama_barang", ""), "Nama barang", max_len=80
        ),
        "kategori": validasi_teks(data.get("kategori", ""), "Kategori", max_len=40),
        "satuan": validasi_teks(data.get("satuan", ""), "Satuan", max_len=40),
        "harga_beli": validasi_bilangan_bulat(
            data.get("harga_beli"), "Harga beli", min_val=0, max_val=MAX_HARGA
        ),
        "harga_jual": validasi_bilangan_bulat(
            data.get("harga_jual"), "Harga jual", min_val=0, max_val=MAX_HARGA
        ),
        # Batas minimum stok: kalau dikosongkan, otomatis 5
        "min_stok": validasi_bilangan_bulat(
            data.get("min_stok", 5) if data.get("min_stok", "") != "" else 5,
            "Batas minimum stok",
            min_val=1,
            max_val=MAX_STOK,
        ),
    }

    if wajib_stok or "kode_barang" in data:
        hasil["kode_barang"] = validasi_kode_barang(data.get("kode_barang", ""))

    if wajib_stok:
        hasil["stok"] = validasi_bilangan_bulat(
            data.get("stok", 0), "Stok awal", min_val=0, max_val=MAX_STOK
        )

    return hasil
