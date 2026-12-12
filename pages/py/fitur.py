import time

from config import MAKS_HASIL, PESAN_KOSONG
from data import ambil_data
from algoritma import bs_iteratif, bs_rekursif
from algoritma import batas_bawah_iteratif, batas_bawah_rekursif
from algoritma import batas_atas_iteratif, batas_atas_rekursif

# Mengecek versi yang dipilih valid atau tidak
def _cek_versi(versi):
    if versi not in ("iteratif", "rekursif"):
        raise ValueError('versi harus "iteratif" atau "rekursif"')

# Memanggil binary search sesuai versi
def _bs(kunci, target, versi):
    if versi == "iteratif":
        return bs_iteratif(kunci, target)
    return bs_rekursif(kunci, target, 0, len(kunci) - 1)

# Memanggil batas bawah (posisi pertama yang >= target) sesuai versi
def _bawah(kunci, target, versi):
    if versi == "iteratif":
        return batas_bawah_iteratif(kunci, target)
    return batas_bawah_rekursif(kunci, target, 0, len(kunci))

# Memanggil batas atas (posisi pertama yang > target) sesuai versi
def _atas(kunci, target, versi):
    if versi == "iteratif":
        return batas_atas_iteratif(kunci, target)
    return batas_atas_rekursif(kunci, target, 0, len(kunci))

# Mencari satu data dengan Amount == target
# versi: "iteratif" atau "rekursif"
# Return: baris, k (index), waktu, atau PESAN_KOSONG
def cari_satu(target, versi):
    _cek_versi(versi)
    data, kunci = ambil_data()

    # Hanya algoritma pencarian yang diukur waktunya
    mulai = time.perf_counter()
    k = _bs(kunci, target, versi)
    waktu = time.perf_counter() - mulai

    if k == -1:
        return PESAN_KOSONG

    return data[k], k, waktu


# Mencari semua data dengan Amount == target (duplikat)
# Return: daftar baris (maks MAKS_HASIL), k (jumlah data), waktu, atau PESAN_KOSONG
def cari_duplikat(target, versi):
    _cek_versi(versi)
    data, kunci = ambil_data()

    mulai = time.perf_counter()
    awal = _bawah(kunci, target, versi)
    akhir = _atas(kunci, target, versi)
    waktu = time.perf_counter() - mulai

    k = akhir - awal
    if k == 0:
        return PESAN_KOSONG

    # Jumlah yang ditampilkan dibatasi MAKS_HASIL, tapi k tetap jumlah sebenarnya
    baris = data[awal:min(akhir, awal + MAKS_HASIL)]

    return baris, k, waktu


# Mencari semua data dengan nilai_min <= Amount <= nilai_max
# Return: daftar baris (maks MAKS_HASIL), k (jumlah data), waktu, atau PESAN_KOSONG
def cari_rentang(nilai_min, nilai_max, versi):
    _cek_versi(versi)

    if not _validasi_rentang(nilai_min, nilai_max):
        return PESAN_KOSONG

    data, kunci = ambil_data()

    mulai = time.perf_counter()
    awal = _bawah(kunci, nilai_min, versi)
    akhir = _atas(kunci, nilai_max, versi)
    waktu = time.perf_counter() - mulai

    k = akhir - awal
    if k == 0:
        return PESAN_KOSONG

    baris = data[awal:min(akhir, awal + MAKS_HASIL)]

    return baris, k, waktu


# Mengecek apakah rentang valid
# Return: True kalau nilai_min <= nilai_max, False kalau tidak
def _validasi_rentang(nilai_min, nilai_max):
    return nilai_min <= nilai_max