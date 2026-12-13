# pencarian.py
# Tambahan untuk fitur.py (fitur.py TIDAK diubah).
# Pencarian dan pengukuran waktu tetap dilakukan oleh fitur.py asli
# (memakai algoritma.py asli). Modul ini hanya menambahkan
# jumlah perbandingan, dihitung dengan search/iteratif.py atau search/rekursif.py
# yang langkahnya sama persis dengan algoritma.py.
#
# Setiap fungsi mengembalikan (baris, k, waktu, perbandingan)
# atau PESAN_KOSONG jika data tidak ditemukan.
import fitur
from config import PESAN_KOSONG
from data import ambil_data
from search import VERSI
import math


def _alg(versi):
    if versi not in VERSI:
        raise ValueError('versi harus "iteratif" atau "rekursif"')
    return VERSI[versi]


def cari_satu(target, versi):
    alg = _alg(versi)
    hasil = fitur.cari_satu(target, versi)
    if hasil == PESAN_KOSONG:
        return hasil

    baris, k, waktu = hasil
    _, perbandingan = alg.binary_search(ambil_data()[1], target)
    return baris, k, waktu, perbandingan


def cari_duplikat(target, versi):
    alg = _alg(versi)
    hasil = fitur.cari_duplikat(target, versi)
    if hasil == PESAN_KOSONG:
        return hasil

    baris, k, waktu = hasil
    kunci = ambil_data()[1]
    perbandingan = alg.lower_bound(kunci, target)[1] + alg.upper_bound(kunci, target)[1]
    return baris, k, waktu, perbandingan


def cari_rentang(nilai_min, nilai_max, versi):
    alg = _alg(versi)
    hasil = fitur.cari_rentang(nilai_min, nilai_max, versi)
    if hasil == PESAN_KOSONG:
        return hasil

    baris, k, waktu = hasil
    kunci = ambil_data()[1]
    perbandingan = alg.lower_bound(kunci, nilai_min)[1] + alg.upper_bound(kunci, nilai_max)[1]
    return baris, k, waktu, perbandingan


# Ringkasan dataset untuk kartu dashboard (bukan bagian dari pengukuran).
def ringkasan():
    semua, kunci = ambil_data()
    n = len(kunci)
    if n == 0:
        return {"total": 0}

    batas = [0, 1, 5, 10, 25, 50, 100, 250, 500, 1000, 2500]
    histogram = [0] * len(batas)
    for x in kunci:
        i = len(batas) - 1
        while i > 0 and x < batas[i]:
            i -= 1
        histogram[i] += 1

    # 30 titik contoh dari data terurut (untuk grafik kurva)
    titik = min(n, 30)
    kurva = []
    for i in range(titik):
        if titik > 1:
            kurva.append(kunci[i * (n - 1) // (titik - 1)])
        else:
            kurva.append(kunci[0])

    # jumlah transaksi fraud (Class = 1)
    fraud = 0
    for b in semua:
        kelas = str(b.get("Class", "0")).strip()
        if kelas == "1" or kelas == "1.0":
            fraud += 1

    # total Amount untuk rata-rata
    total_amount = 0
    for x in kunci:
        total_amount += x

    # komposisi: < 10, 10..100, > 100
    kecil = 0
    sedang = 0
    besar = 0
    for x in kunci:
        if x < 10:
            kecil += 1
        elif x <= 100:
            sedang += 1
        else:
            besar += 1

    # banyak putaran maksimum binary search = floor(log2 n) + 1
    kurva_putaran = []
    for i in range(1, 21):
        ukuran = max(1, n * i // 20)
        kurva_putaran.append(math.floor(math.log2(ukuran)) + 1)

    return {
        "total": n,
        "min": kunci[0],
        "max": kunci[-1],
        "rata": total_amount / n,
        "median": kunci[n // 2],
        "fraud": fraud,
        "histogram": histogram,
        "kurva_terurut": kurva,
        "komposisi": [kecil, sedang, besar],
        "putaran_maks": math.floor(math.log2(n)) + 1,   # = floor(log2 n) + 1
        "kurva_putaran": kurva_putaran,
    }
