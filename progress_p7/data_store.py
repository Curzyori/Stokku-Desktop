"""
Modul Penyimpanan Data In-Memory (Pertemuan 1, 2, 6)
PIC: YUKEN VELINO (15260767) - Kelompok 4 Dasar Pemrograman 15.1C.30
"""

# =====================================================================
# GAMBARAN BESAR FILE INI (FASE 1 / UTS - versi terminal tanpa database)
# Tempat menyimpan data barang & riwayat mutasi DI MEMORI (RAM).
# Artinya: data hilang saat program ditutup (belum pakai database).
# =====================================================================
from datetime import datetime

# [DATA][P02-Dict][P06-List] DATA AWAL barang contoh
# Bentuknya LIST berisi DICT; 1 dict = 1 barang dengan kunci:
# kode, nama, kategori, satuan, harga_beli, harga_jual, stok, min_stok
# Catatan: ATK02 sengaja dibuat stok 4 (< min 5) supaya tampil KRITIS saat demo.
DATA_AWAL = [
    {
        "kode": "ATK01",
        "nama": "Buku Tulis Kiky 38 Lembar",
        "kategori": "ATK",
        "satuan": "Pcs",
        "harga_beli": 3500,
        "harga_jual": 5000,
        "stok": 15,
        "min_stok": 5,
    },
    {
        "kode": "ATK02",
        "nama": "Pulpen Faster C600 Hitam",
        "kategori": "ATK",
        "satuan": "Pcs",
        "harga_beli": 2500,
        "harga_jual": 3500,
        "stok": 4,
        "min_stok": 5,
    },
    {
        "kode": "KRT01",
        "nama": "Kertas HVS Sinar Dunia A4 75gr",
        "kategori": "Kertas",
        "satuan": "Rim",
        "harga_beli": 42000,
        "harga_jual": 48000,
        "stok": 10,
        "min_stok": 3,
    },
]

# [DATA][P06-List] daftar_barang = salinan DATA_AWAL yang dipakai & diubah program
# (disalin pakai dict(item) supaya DATA_AWAL tetap utuh untuk reset)
daftar_barang = [dict(item) for item in DATA_AWAL]
# [DATA][P06-Tuple] log_mutasi = list riwayat transaksi. Tiap riwayat berupa TUPLE:
# (waktu, kode, nama, jenis MASUK/KELUAR, jumlah, stok_sebelum, stok_sesudah, keterangan)
log_mutasi = []


# [DATA][P05-Perulangan] Catat stok awal setiap barang sebagai transaksi MASUK
# 'Saldo Awal Sistem' (stok sebelum = 0, stok sesudah = stok awal).
def inisialisasi_log_awal():
    waktu_sekarang = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    for item in DATA_AWAL:
        log_mutasi.append((
            waktu_sekarang,
            item["kode"],
            item["nama"],
            "MASUK",
            item["stok"],
            0,
            item["stok"],
            "Saldo Awal Sistem",
        ))


# Langsung dijalankan saat modul ini di-import
inisialisasi_log_awal()


# [DATA] Kembalikan semua data ke kondisi awal (dipakai saat pengujian otomatis)
# clear() + extend() dipakai supaya list yang sama tetap dipakai modul lain.
def reset_data():
    """Mengembalikan data master dan riwayat mutasi ke kondisi awal."""
    global daftar_barang, log_mutasi
    daftar_barang.clear()
    daftar_barang.extend([dict(item) for item in DATA_AWAL])
    log_mutasi.clear()
    inisialisasi_log_awal()
