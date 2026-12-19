"""
Modul Laporan Analisis Tabular & Ekspor Data Pandas Fase 2 (Pertemuan 7 & 12)
PIC: RENKYNA AFTANIA NASUTION (15260847) - Kelompok 4 Dasar Pemrograman 15.1C.30
"""

# =====================================================================
# GAMBARAN BESAR FILE INI (LAPORAN KEUANGAN - KHUSUS OWNER)
# Mengolah data barang & riwayat mutasi menjadi tabel laporan memakai pandas
# (pustaka pengolah tabel, mirip Excel versi Python), lalu bisa diekspor ke CSV.
#
# ISTILAH KEUANGAN YANG DIPAKAI (per barang):
#   Nilai Modal    = Stok x Harga Beli   -> uang yang 'tertanam' di gudang
#   Estimasi Omzet = Stok x Harga Jual   -> uang yang didapat jika semua stok terjual
#   Potensi Laba   = (Harga Jual - Harga Beli) x Stok -> untung jika semua terjual
# Contoh: stok 10, beli Rp2.000, jual Rp3.000
#         Modal Rp20.000, Omzet Rp30.000, Laba Rp10.000
# =====================================================================
import csv
from datetime import datetime
import io
from pathlib import Path
from typing import Any

from app.services.stok_service import StokService

# [LAPORAN] Coba impor pandas. Kalau belum terinstal, aplikasi TIDAK crash;
# fitur laporan saja yang dinonaktifkan (PANDAS_TERSEDIA = False).
try:
    import pandas as pd

    PANDAS_TERSEDIA = True
except ImportError:
    pd = None
    PANDAS_TERSEDIA = False


# [LAPORAN] Urutan 12 kolom tabel laporan barang
KOLOM_BARANG = [
    "Kode",
    "Nama Barang",
    "Kategori",
    "Satuan",
    "Harga Beli",
    "Harga Jual",
    "Stok",
    "Min Stok",
    "Nilai Modal",
    "Estimasi Omzet",
    "Potensi Laba",
    "Status",
]

# [LAPORAN] Urutan 13 kolom tabel laporan riwayat mutasi
# Nilai Modal (HPP) = jumlah x harga beli (HPP = Harga Pokok Penjualan)
# Nilai Jual        = jumlah x harga jual
KOLOM_MUTASI = [
    "Tanggal",
    "Kode",
    "Nama Barang",
    "Jenis",
    "Jumlah",
    "Stok Sebelum",
    "Stok Sesudah",
    "Harga Beli",
    "Harga Jual",
    "Nilai Modal (HPP)",
    "Nilai Jual",
    "Pelaku",
    "Keterangan",
]


# [LAPORAN] Cek apakah pandas terpasang
def cek_ketersediaan_pandas() -> bool:
    """Memeriksa apakah pustaka pandas sudah terpasang di lingkungan Python."""
    return PANDAS_TERSEDIA


# [KEUANGAN][P03-Format] Ubah angka jadi format Rupiah: 1500000 -> 'Rp 1.500.000'
# Caranya: format pakai koma ribuan (1,500,000) lalu koma diganti titik.
def format_rupiah(nilai: Any) -> str:
    """Memformat nilai angka menjadi representasi mata uang Rupiah."""
    try:
        angka = int(round(float(nilai)))
        tanda = "-" if angka < 0 else ""
        return f"{tanda}Rp {abs(angka):,}".replace(",", ".")
    except (ValueError, TypeError):
        return "Rp 0"


# [LAPORAN][KEAMANAN] Amankan isi sel CSV dari 'CSV injection'.
# Teks yang diawali = + - @ bisa dianggap RUMUS oleh Excel dan berbahaya,
# jadi diberi tanda kutip ' di depan supaya dibaca sebagai teks biasa.
def _sanitasi_sel_csv(nilai: Any) -> Any:
    if isinstance(nilai, str) and nilai.startswith(("=", "+", "-", "@", "\t", "\r")):
        return f"'{nilai}"
    return nilai


# Terapkan pengaman di atas ke semua kolom teks pada tabel
def _sanitasi_dataframe_csv(df: Any) -> Any:
    salinan = df.copy()
    for kolom in salinan.columns:
        if salinan[kolom].dtype == object or str(salinan[kolom].dtype) == "str":
            salinan[kolom] = salinan[kolom].map(_sanitasi_sel_csv)
    return salinan


# [LAPORAN] Kelas penyusun laporan (KHUSUS OWNER)
class PandasReporter:
    """Penyusun laporan DataFrame Pandas dan ekspor CSV khusus peran Owner."""

    def __init__(self, stok_service: StokService) -> None:
        self.stok_service = stok_service

    # Penjaga: hanya peran berizin 'akses_laporan_pandas' (Owner) & pandas harus terpasang
    def _pastikan_siap(self, role: str) -> None:
        self.stok_service.auth.pastikan_izin(role, "akses_laporan_pandas")
        if not PANDAS_TERSEDIA:
            raise RuntimeError(
                "Pustaka 'pandas' belum terpasang. Jalankan: pip install pandas"
            )

    # [LAPORAN][KEUANGAN][P07-Pandas] Tabel laporan BARANG (12 kolom)
    # Untuk setiap barang dihitung Nilai Modal, Estimasi Omzet, dan Potensi Laba.
    def buat_dataframe_barang(self, role: str) -> Any:
        """Menghasilkan DataFrame 12 kolom beserta perhitungan modal, omzet, dan laba."""
        self._pastikan_siap(role)
        daftar = self.stok_service.daftar_barang(role=role)
        # Belum ada barang -> kembalikan tabel kosong (kolomnya tetap ada)
        if not daftar:
            return pd.DataFrame(columns=KOLOM_BARANG)

        baris = []
        # [P05-Perulangan] Susun 1 baris laporan untuk setiap barang
        for item in daftar:
            harga_beli = int(item["harga_beli"])
            harga_jual = int(item["harga_jual"])
            stok = int(item["stok"])
            min_stok = int(item["min_stok"])
            baris.append(
                {
                    "Kode": item["kode_barang"],
                    "Nama Barang": item["nama_barang"],
                    "Kategori": item["kategori"],
                    "Satuan": item["satuan"],
                    "Harga Beli": harga_beli,
                    "Harga Jual": harga_jual,
                    "Stok": stok,
                    "Min Stok": min_stok,
                    # RUMUS: Nilai Modal = stok x harga beli
                    "Nilai Modal": stok * harga_beli,
                    # RUMUS: Estimasi Omzet = stok x harga jual
                    "Estimasi Omzet": stok * harga_jual,
                    # RUMUS: Potensi Laba = (harga jual - harga beli) x stok
                    "Potensi Laba": (harga_jual - harga_beli) * stok,
                    "Status": item["status"],
                }
            )
        # Ubah list of dict menjadi DataFrame (tabel pandas)
        return pd.DataFrame(baris, columns=KOLOM_BARANG)

    # [LAPORAN][KEUANGAN][P07-Pandas] Tabel laporan RIWAYAT MUTASI
    # Memakai harga 'snapshot' yang tersimpan saat transaksi, bukan harga hari ini.
    def buat_dataframe_mutasi(self, role: str, filter_jenis: str = "SEMUA") -> Any:
        """Menghasilkan DataFrame 9 kolom riwayat mutasi beserta pelaku."""
        self._pastikan_siap(role)
        riwayat = self.stok_service.riwayat_mutasi(role=role, filter_jenis=filter_jenis)
        if not riwayat:
            return pd.DataFrame(columns=KOLOM_MUTASI)

        baris = []
        for row in riwayat:
            jumlah = int(row["jumlah"])
            harga_beli = int(row.get("harga_beli", 0))
            harga_jual = int(row.get("harga_jual", 0))
            baris.append(
                {
                    "Tanggal": row["tanggal"],
                    "Kode": row["kode_barang"],
                    "Nama Barang": row["nama_barang"],
                    "Jenis": row["jenis_transaksi"],
                    "Jumlah": jumlah,
                    "Stok Sebelum": int(row["stok_sebelum"]),
                    "Stok Sesudah": int(row["stok_sesudah"]),
                    "Harga Beli": harga_beli,
                    "Harga Jual": harga_jual,
                    # RUMUS: Nilai Modal (HPP) transaksi = jumlah x harga beli saat transaksi
                    "Nilai Modal (HPP)": jumlah * harga_beli,
                    # RUMUS: Nilai Jual transaksi = jumlah x harga jual saat transaksi
                    "Nilai Jual": jumlah * harga_jual,
                    "Pelaku": row["pelaku"],
                    "Keterangan": row["keterangan"] or "",
                }
            )
        return pd.DataFrame(baris, columns=KOLOM_MUTASI)

    # [LAPORAN][KEUANGAN][P07-Pandas] REKAP PER KATEGORI (groupby)
    # Barang dikelompokkan per kategori (misal ATK, Minuman), lalu dijumlahkan:
    # jumlah jenis barang, total unit, total modal, total omzet, total laba.
    def rekapitulasi_kategori(self, role: str) -> Any:
        """Mengagregasi jumlah SKU, unit, modal, omzet, laba, dan rata-rata harga beli per kategori."""
        df = self.buat_dataframe_barang(role)
        kolom_rekap = [
            "Kategori",
            "Jumlah SKU",
            "Total Unit",
            "Total Nilai Modal",
            "Estimasi Omzet",
            "Potensi Laba",
            "Rata-rata Harga Beli",
        ]
        if df.empty:
            return pd.DataFrame(columns=kolom_rekap)

        # groupby = kelompokkan per Kategori, agg = hitung ringkasan tiap kelompok
        rekap = (
            df.groupby("Kategori", as_index=False)
            .agg(
                **{
                    "Jumlah SKU": ("Kode", "count"),
                    "Total Unit": ("Stok", "sum"),
                    "Total Nilai Modal": ("Nilai Modal", "sum"),
                    "Estimasi Omzet": ("Estimasi Omzet", "sum"),
                    "Potensi Laba": ("Potensi Laba", "sum"),
                    "_Mean SKU": ("Harga Beli", "mean"),
                }
            )
        )
        # Rata-rata harga beli TERTIMBANG = total modal / total unit.
        # Kalau total unit 0 (stok habis semua), pakai rata-rata biasa harga beli.
        rekap["Rata-rata Harga Beli"] = rekap.apply(
            lambda r: round(r["Total Nilai Modal"] / r["Total Unit"])
            if r["Total Unit"] > 0
            else round(r["_Mean SKU"]),
            axis=1,
        ).astype(int)
        return rekap[kolom_rekap]

    # [LAPORAN][KEUANGAN][P07-Pandas] STATISTIK RINGKAS (kartu di halaman laporan)
    # Bagian 1 - dari riwayat BARANG KELUAR (yang sudah terjadi):
    #   unit_keluar          = total unit yang sudah keluar
    #   nilai_keluar_modal   = SUM(jumlah x harga beli)
    #   nilai_keluar_jual    = SUM(jumlah x harga jual)
    #   laba_keluar_tercatat = nilai_keluar_jual - nilai_keluar_modal
    # Bagian 2 - dari SISA STOK sekarang: total modal, omzet, laba, jumlah kritis,
    #   serta barang dengan stok terbanyak (idxmax) & tersedikit (idxmin).
    def statistik_deskriptif(self, role: str) -> dict:
        """Menghitung ringkasan valuasi sisa stok dan realisasi mutasi keluar."""
        df = self.buat_dataframe_barang(role)
        keluar = self.stok_service.riwayat_mutasi(role=role, filter_jenis="KELUAR")
        unit_keluar = sum(int(r["jumlah"]) for r in keluar)
        nilai_keluar_modal = sum(
            int(r["jumlah"]) * int(r.get("harga_beli", 0)) for r in keluar
        )
        nilai_keluar_jual = sum(
            int(r["jumlah"]) * int(r.get("harga_jual", 0)) for r in keluar
        )
        # RUMUS: Laba tercatat = nilai jual - nilai modal dari semua barang keluar
        laba_keluar_tercatat = nilai_keluar_jual - nilai_keluar_modal

        if df.empty:
            return {
                "total_sku": 0,
                "total_unit": 0,
                "total_modal": 0,
                "total_omzet": 0,
                "potensi_laba": 0,
                "jumlah_kritis": 0,
                "produk_stok_terbanyak": "-",
                "produk_stok_tersedikit": "-",
                "unit_keluar": unit_keluar,
                "nilai_keluar_modal": nilai_keluar_modal,
                "nilai_keluar_jual": nilai_keluar_jual,
                "laba_keluar_tercatat": laba_keluar_tercatat,
            }

        # idxmax/idxmin = posisi baris dengan stok paling banyak / paling sedikit
        idx_max = df["Stok"].idxmax()
        idx_min = df["Stok"].idxmin()
        return {
            "total_sku": int(len(df)),
            "total_unit": int(df["Stok"].sum()),
            "total_modal": int(df["Nilai Modal"].sum()),
            "total_omzet": int(df["Estimasi Omzet"].sum()),
            "potensi_laba": int(df["Potensi Laba"].sum()),
            # Filter boolean: hitung baris yang Status-nya KRITIS
            "jumlah_kritis": int((df["Status"] == "KRITIS").sum()),
            "produk_stok_terbanyak": (
                f"{df.loc[idx_max, 'Nama Barang']} ({int(df.loc[idx_max, 'Stok'])} {df.loc[idx_max, 'Satuan']})"
            ),
            "produk_stok_tersedikit": (
                f"{df.loc[idx_min, 'Nama Barang']} ({int(df.loc[idx_min, 'Stok'])} {df.loc[idx_min, 'Satuan']})"
            ),
            "unit_keluar": unit_keluar,
            "nilai_keluar_modal": nilai_keluar_modal,
            "nilai_keluar_jual": nilai_keluar_jual,
            "laba_keluar_tercatat": laba_keluar_tercatat,
        }

    # [LAPORAN][CSV] Tulis file CSV: 3 baris info (nama gudang, pemilik, tanggal ekspor),
    # 1 baris kosong, lalu tabel laporan. 'utf-8-sig' supaya rapi dibuka di Excel.
    def _tulis_csv_dengan_profil(self, df: Any, tujuan: Path) -> None:
        """Menulis DataFrame ke CSV UTF-8 BOM dengan baris metadata profil gudang."""
        profil = self.stok_service.get_profil_gudang()
        buffer = io.StringIO()
        writer = csv.writer(buffer, lineterminator="\n")
        writer.writerow(["Nama Gudang", _sanitasi_sel_csv(profil["nama_gudang"])])
        writer.writerow(["Pemilik (Owner)", _sanitasi_sel_csv(profil["nama_owner"])])
        writer.writerow(["Tanggal Ekspor", datetime.now().strftime("%Y-%m-%d %H:%M:%S")])
        writer.writerow([])
        df.to_csv(buffer, index=False, lineterminator="\n")

        tujuan.parent.mkdir(parents=True, exist_ok=True)
        tujuan.write_text(buffer.getvalue(), encoding="utf-8-sig")

    # [LAPORAN][CSV] Ekspor laporan barang ke file CSV
    def ekspor_csv_barang(
        self, role: str, path_tujuan: str | Path
    ) -> tuple[bool, str]:
        """Mengekspor laporan DataFrame barang ke berkas CSV UTF-8 BOM."""
        try:
            df = _sanitasi_dataframe_csv(self.buat_dataframe_barang(role))
            tujuan = Path(path_tujuan)
            self._tulis_csv_dengan_profil(df, tujuan)
            return True, f"Laporan stok berhasil diekspor ke {tujuan.name}."
        except (PermissionError, RuntimeError, OSError) as err:
            return False, str(err)

    # [LAPORAN][CSV] Ekspor laporan riwayat mutasi ke file CSV (bisa difilter MASUK/KELUAR)
    def ekspor_csv_mutasi(
        self,
        role: str,
        path_tujuan: str | Path,
        filter_jenis: str = "SEMUA",
    ) -> tuple[bool, str]:
        """Mengekspor laporan DataFrame riwayat mutasi ke berkas CSV UTF-8 BOM."""
        try:
            df = _sanitasi_dataframe_csv(
                self.buat_dataframe_mutasi(role, filter_jenis=filter_jenis)
            )
            tujuan = Path(path_tujuan)
            self._tulis_csv_dengan_profil(df, tujuan)
            return True, f"Laporan mutasi ({filter_jenis.upper()}) berhasil diekspor ke {tujuan.name}."
        except (PermissionError, RuntimeError, OSError) as err:
            return False, str(err)
