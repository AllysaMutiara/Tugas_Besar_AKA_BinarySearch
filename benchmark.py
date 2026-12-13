# benchmark.py
# Data untuk grafik running time: iteratif vs rekursif vs teori c·log2(n).
import math
import random
import timeit

from algoritma import bs_iteratif, bs_rekursif
from config import N_MIN, STEPS, MAX_STEPS, LOOP, SEED
from data import ambil_data, insertion_sort
from kelola import ambil_versi, ambil_urutan_asli
from search import iteratif, rekursif

MODE = ("terbaik", "rata-rata", "terburuk")

_cache = {}           # n -> subset terurut
_cache_versi = None   # versi data saat cache dibuat
_asli = []            # Amount dalam urutan asli CSV (ikut di-cache)


# Subset berukuran n: n transaksi pertama (urutan asli CSV) lalu diurutkan.
# Pengurutan tidak dihitung. Hasil disimpan di cache dan dibuang
# otomatis bila data berubah (tambah/ubah/hapus).
def buat_subset(n):
    global _cache, _cache_versi, _asli

    if _cache_versi != ambil_versi():
        _cache = {}
        _asli = ambil_urutan_asli()
        _cache_versi = ambil_versi()

    if n not in _cache:
        sub = _asli[:n]
        insertion_sort(sub)
        _cache[n] = sub
    return _cache[n]


# Memilih target sesuai kasus:
#   terbaik   -> elemen tengah (ketemu pada perbandingan pertama)
#   rata-rata -> elemen acak yang ada di subset (SEED tetap)
#   terburuk  -> nilai di luar data (pencarian berjalan sampai habis)
def pilih_target(sub, mode):
    if mode == "terbaik":
        return sub[(len(sub) - 1) // 2]
    if mode == "rata-rata":
        rng = random.Random(SEED + len(sub))
        return sub[rng.randrange(len(sub))]
    if mode == "terburuk":
        return sub[-1] + 1
    raise ValueError(f"mode harus salah satu dari {MODE}")


# Rata-rata waktu (detik) satu pemanggilan, diulang LOOP kali dengan timeit.
# Yang diukur algoritma.py murni (tanpa hitungan putaran).
# Putaran dihitung terpisah dengan search/ (lihat data_grafik).
def ukur_waktu(versi, arr, target):
    if versi == "iteratif":
        total = timeit.timeit(lambda: bs_iteratif(arr, target), number=LOOP)
    else:
        high = len(arr) - 1
        total = timeit.timeit(lambda: bs_rekursif(arr, target, 0, high), number=LOOP)
    return total / LOOP


# Menyusun titik N_MIN, N_MIN+STEPS, ... sampai n_max.
# Jika titik lebih dari MAX_STEPS, langkah diperbesar.
def rentang_slider(total):
    """(n_min, n_max, langkah) untuk slider dan grafik.
    Pengaturan config.py dipakai jika menghasilkan minimal 10 titik.
    Jika data terlalu sedikit (misalnya file contoh 10 atau 1.000 baris),
    grafik dibagi otomatis menjadi sekitar MAX_STEPS titik."""
    if total >= N_MIN and (total - N_MIN) // STEPS + 1 >= 10:
        return N_MIN, total, STEPS
    langkah = max(1, total // MAX_STEPS)
    return langkah, max(1, total), langkah


def daftar_n(n_max, n_min=N_MIN, langkah=STEPS):
    banyak = (n_max - n_min) // langkah + 1
    langkah = langkah * max(1, math.ceil(banyak / MAX_STEPS))
    return list(range(n_min, n_max + 1, langkah))


def data_grafik(n_max, mode):
    if mode not in MODE:
        raise ValueError(f"mode harus salah satu dari {MODE}")

    total = len(ambil_data()[1])
    if total == 0:
        raise ValueError("Data kosong")
    n_min, _, langkah = rentang_slider(total)
    n_max = min(max(int(n_max), n_min), total)

    hasil = {
        "mode": mode,
        "ulangan": LOOP,
        "n": [],
        "iteratif": [],              # mikrodetik
        "rekursif": [],              # mikrodetik
        "perbandingan_iteratif": [],
        "perbandingan_rekursif": [],
        "teori": [],
        "c": 0.0,
    }

    for n in daftar_n(n_max, n_min, langkah):
        sub = buat_subset(n)
        target = pilih_target(sub, mode)

        t_it = ukur_waktu("iteratif", sub, target) * 1e6
        t_rek = ukur_waktu("rekursif", sub, target) * 1e6
        
        hasil["n"].append(n)
        hasil["iteratif"].append(t_it)
        hasil["rekursif"].append(t_rek)
        hasil["perbandingan_iteratif"].append(iteratif.binary_search(sub, target)[1])
        hasil["perbandingan_rekursif"].append(rekursif.binary_search(sub, target)[1])

    # c dicari dengan least squares (garis lewat titik nol) terhadap
    # rata-rata waktu kedua versi: c = Σ t·log2 n / Σ (log2 n)^2
    log_n = []
    for n in hasil["n"]:
        log_n.append(math.log2(n))

    pembilang = 0.0
    pembagi = 0.0
    for i in range(len(log_n)):
        rata = (hasil["iteratif"][i] + hasil["rekursif"][i]) / 2
        pembilang += rata * log_n[i]
        pembagi += log_n[i] * log_n[i]

    if pembagi > 0:
        c = pembilang / pembagi
    else:
        c = 0.0

    hasil["c"] = c
    hasil["teori"] = []
    for x in log_n:
        hasil["teori"].append(c * x)
    return hasil
