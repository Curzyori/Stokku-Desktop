"""
Modul Validasi Input dan Penanganan Eksepsi (Pertemuan 9 & 10)
PIC: YUKEN VELINO (15260767) - Kelompok 4 Dasar Pemrograman 15.1C.30
"""


class ValidationError(ValueError):
    """Eksepsi khusus untuk kesalahan validasi input pengguna."""


def validasi_kode_barang(kode: str) -> str:
    """Menormalkan dan memeriksa format kode barang (alfanumerik, tidak kosong)."""
    kode_bersih = ("" if kode is None else str(kode)).strip().upper()
    if not kode_bersih:
        raise ValidationError("Kode barang tidak boleh kosong.")
    if not kode_bersih.isalnum():
        raise ValidationError("Kode barang hanya boleh berupa huruf dan angka.")
    return kode_bersih


def validasi_teks(teks: str, nama_field: str) -> str:
    """Memastikan input teks tidak kosong setelah spasi tepi dihapus."""
    hasil = ("" if teks is None else str(teks)).strip()
    if not hasil:
        raise ValidationError(f"{nama_field} tidak boleh kosong.")
    return hasil


def validasi_bilangan_bulat(nilai, nama_field: str = "Nilai", min_val: int = 0) -> int:
    """Mengonversi input ke bilangan bulat (mendukung pemisah ribuan) dan cek batas minimum."""
    teks = str(nilai).strip() if nilai is not None else ""
    if not teks:
        raise ValidationError(f"{nama_field} tidak boleh kosong.")

    teks_bersih = teks.replace(".", "").replace(",", "")
    try:
        angka = int(teks_bersih)
    except (ValueError, TypeError) as err:
        raise ValidationError(f"{nama_field} harus berupa bilangan bulat.") from err

    if angka < min_val:
        if min_val == 1:
            raise ValidationError(f"{nama_field} harus bernilai minimal 1.")
        raise ValidationError(f"{nama_field} tidak boleh kurang dari {min_val}.")

    return angka


def validasi_stok_keluar(stok_saat_ini: int, jumlah_keluar: int, satuan: str = "") -> None:
    """Memastikan transaksi barang keluar tidak menyebabkan stok negatif."""
    if jumlah_keluar <= 0:
        raise ValidationError("Jumlah barang keluar harus minimal 1.")
    if jumlah_keluar > stok_saat_ini:
        akhiran = f" {satuan}" if satuan else ""
        raise ValidationError(
            f"Stok tidak mencukupi. Sisa stok fisik saat ini: {stok_saat_ini}{akhiran}."
        )


def validasi_pin(pin: str) -> str:
    """Memastikan PIN terdiri dari 4 hingga 6 digit angka."""
    pin_bersih = str(pin).strip() if pin is not None else ""
    if not pin_bersih.isdigit() or not (4 <= len(pin_bersih) <= 6):
        raise ValidationError("PIN harus berupa 4 sampai 6 digit angka.")
    return pin_bersih


def validasi_role(role: str) -> str:
    """Memastikan peran pengguna valid ('OWNER' atau 'KARYAWAN')."""
    role_bersih = str(role).strip().upper() if role is not None else ""
    if role_bersih not in ("OWNER", "KARYAWAN"):
        raise ValidationError("Peran harus berupa 'OWNER' atau 'KARYAWAN'.")
    return role_bersih


def validasi_data_barang(data: dict, wajib_stok: bool = True) -> dict:
    """Memvalidasi dan menormalkan kamus data barang untuk tambah atau ubah."""
    if not isinstance(data, dict):
        raise ValidationError("Data barang harus berupa dictionary.")

    hasil = {
        "nama_barang": validasi_teks(data.get("nama_barang", ""), "Nama barang"),
        "kategori": validasi_teks(data.get("kategori", ""), "Kategori"),
        "satuan": validasi_teks(data.get("satuan", ""), "Satuan"),
        "harga_beli": validasi_bilangan_bulat(data.get("harga_beli"), "Harga beli", min_val=0),
        "harga_jual": validasi_bilangan_bulat(data.get("harga_jual"), "Harga jual", min_val=0),
        "min_stok": validasi_bilangan_bulat(
            data.get("min_stok", 5) if data.get("min_stok", "") != "" else 5,
            "Batas minimum stok",
            min_val=1,
        ),
    }

    if wajib_stok or "kode_barang" in data:
        hasil["kode_barang"] = validasi_kode_barang(data.get("kode_barang", ""))

    if wajib_stok:
        hasil["stok"] = validasi_bilangan_bulat(data.get("stok", 0), "Stok awal", min_val=0)

    return hasil
