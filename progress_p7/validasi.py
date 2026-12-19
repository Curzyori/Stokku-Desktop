"""
Modul Validasi Input & Integritas Data (Pertemuan 3 & 4)
PIC: YUKEN VELINO (15260767) - Kelompok 4 Dasar Pemrograman 15.1C.30
"""
# =====================================================================
# GAMBARAN BESAR FILE INI (FASE 1 / UTS)
# Pemeriksa input dari keyboard. Semua fungsi TIDAK memakai try-except,
# tapi mengembalikan TUPLE (berhasil?, nilai/pesan) supaya mudah dicek dengan if.
# =====================================================================


# [VALIDASI][P03-String][P05-Perulangan] Cek KODE BARANG: tidak kosong, hanya huruf/angka,
# dan BELUM TERDAFTAR. 'atk01' dan 'ATK01' dianggap sama (dibandingkan setelah upper()).
# Hasil: (True, 'KODE_RAPI') atau (False, 'pesan error')
def validasi_kode_unik(kode: str, daftar: list) -> tuple[bool, str]:
    kode_bersih = kode.strip().upper()
    if not kode_bersih:
        return False, "Kode barang tidak boleh kosong."

    if not kode_bersih.isalnum():
        return False, "Kode barang hanya boleh berupa kombinasi huruf dan angka."

    # Bandingkan dengan semua kode yang sudah ada satu per satu
    for item in daftar:
        if item["kode"].upper() == kode_bersih:
            return False, f"Kode barang '{kode_bersih}' sudah terdaftar."

    return True, kode_bersih


# [VALIDASI][P03-String][P04-Percabangan] Cek ANGKA: harus bilangan bulat & >= min_val
# Hasil: (True, angka, '') atau (False, 0, 'pesan error')
# min_val=1 untuk jumlah transaksi, min_val=0 untuk harga/stok awal.
def validasi_angka_positif(nilai_input: str, nama_field: str = "Nilai", min_val: int = 1) -> tuple[bool, int, str]:
    teks = str(nilai_input).strip()
    if not teks:
        return False, 0, f"{nama_field} tidak boleh kosong."

    # isdigit() = True kalau semua karakter angka. Tanda minus dicek terpisah.
    if not (teks.isdigit() or (teks.startswith("-") and teks[1:].isdigit())):
        return False, 0, f"{nama_field} harus berupa bilangan bulat."

    # Aman diubah ke int karena formatnya sudah dipastikan angka
    nilai_int = int(teks)
    if nilai_int < min_val:
        if min_val == 1:
            return False, 0, f"{nama_field} harus berupa bilangan bulat positif (minimal 1)."
        return False, 0, f"{nama_field} tidak boleh kurang dari {min_val}."

    return True, nilai_int, ""


# [VALIDASI][MUTASI][P04-Percabangan] ANTI STOK MINUS (Fase 1)
# Ditolak jika jumlah keluar <= 0 atau jumlah keluar > stok sekarang.
# Contoh: stok 4, mau keluar 10 -> 'Stok tidak mencukupi. Sisa stok fisik saat ini: 4 Pcs.'
def validasi_stok_keluar(stok_saat_ini: int, jumlah_keluar: int,
                         satuan: str = "") -> tuple[bool, str]:
    if jumlah_keluar <= 0:
        return False, "Jumlah barang keluar harus lebih dari 0."

    # PENJAGA ANTI-MINUS: jumlah keluar lebih besar dari stok -> TOLAK
    if jumlah_keluar > stok_saat_ini:
        akhiran = f" {satuan}" if satuan else ""
        return False, (
            "Stok tidak mencukupi. Sisa stok fisik saat ini: "
            f"{stok_saat_ini}{akhiran}."
        )

    return True, ""


# [VALIDASI] Cek teks wajib diisi (nama, kategori, satuan)
def validasi_string_tidak_kosong(teks: str, nama_field: str) -> tuple[bool, str]:
    hasil = str(teks).strip()
    if not hasil:
        return False, f"{nama_field} tidak boleh kosong."
    return True, hasil


# [DATA][P05-Perulangan] Cari barang berdasarkan kode (huruf besar/kecil sama saja)
# Kembalikan dict barangnya, atau None kalau tidak ketemu.
def cari_barang_by_kode(kode: str, daftar: list):
    kode_cari = kode.strip().upper()
    for item in daftar:
        if item["kode"].upper() == kode_cari:
            return item
    return None
