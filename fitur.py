import time

from config import MAKS_HASIL, PESAN_KOSONG
from data import ambil_data
from algoritma import bs_iteratif, bs_rekursif
from algoritma import batas_bawah_iteratif, batas_bawah_rekursif
from algoritma import batas_atas_iteratif, batas_atas_rekursif


# Mencari satu data dengan Amount == target
# versi: "iteratif" atau "rekursif"
# Return: baris, k (index), waktu, atau PESAN_KOSONG
def cari_satu(target, versi):
    pass


# Mencari semua data dengan Amount == target (duplikat)
# Return: daftar baris (maks MAKS_HASIL), k (jumlah data), waktu, atau PESAN_KOSONG
def cari_duplikat(target, versi):
    pass


# Mencari semua data dengan nilai_min <= Amount <= nilai_max
# Return: daftar baris (maks MAKS_HASIL), k (jumlah data), waktu, atau PESAN_KOSONG
def cari_rentang(nilai_min, nilai_max, versi):
    pass


# Mengecek apakah rentang valid
# Return: True kalau nilai_min <= nilai_max, False kalau tidak
def _validasi_rentang(nilai_min, nilai_max):
    pass