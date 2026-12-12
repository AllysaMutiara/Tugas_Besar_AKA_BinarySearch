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

    titik = min(n, 30)
    kurva = [kunci[i * (n - 1) // (titik - 1)] if titik > 1 else kunci[0] for i in range(titik)]
    fraud = sum(1 for b in semua if str(b.get("Class", "0")).strip() in ("1", "1.0"))

    return {
        "total": n,
        "min": kunci[0],
        "max": kunci[-1],
        "rata": sum(kunci) / n,
        "median": kunci[n // 2],
        "fraud": fraud,
        "histogram": histogram,
        "kurva_terurut": kurva,
        "komposisi": [
            sum(1 for x in kunci if x < 10),
            sum(1 for x in kunci if 10 <= x <= 100),
            sum(1 for x in kunci if x > 100),
        ],
        "putaran_maks": n.bit_length(),          # = floor(log2 n) + 1
        "kurva_putaran": [max(1, n * i // 20).bit_length() for i in range(1, 21)],
    }
