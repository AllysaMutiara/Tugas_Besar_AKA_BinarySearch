# grafik_laporan.py
# Membuat grafik running time kasus rata-rata untuk laporan (matplotlib).
# Isinya 3 garis: iteratif, rekursif, dan teoritis c·log2 n.
#
# Jalankan:  python grafik_laporan.py
# Hasil   :  1 jendela grafik (tidak disimpan ke file) + tabel angka di terminal
import math
import random

import matplotlib.pyplot as plt

import benchmark
import data
import kelola
from config import LOOP, SEED
from search import iteratif, rekursif

# Ukuran input yang diuji. Ubah sesuai kebutuhan laporan.
# Ukuran yang lebih besar dari jumlah data otomatis dilewati.
UKURAN = [10, 25, 50, 100, 200, 300, 400, 500, 600, 700, 800, 900, 1000]

# Banyak target acak per ukuran input. Waktu dan putaran dirata-rata
# dari semua target ini supaya mewakili kasus rata-rata.
JUMLAH_TARGET_ACAK = 100


# Memilih target acak yang ada di data (SEED tetap supaya hasil bisa diulang)
def daftar_target(sub):
    rng = random.Random(SEED + len(sub))
    targets = []
    for _ in range(JUMLAH_TARGET_ACAK):
        targets.append(sub[rng.randrange(len(sub))])
    return targets


# Rata-rata waktu (µs) dan putaran untuk satu ukuran input.
# Waktu diukur dari algoritma.py murni (lewat benchmark.ukur_waktu),
# putaran dihitung terpisah dengan search/ (langkahnya sama persis).
def ukur_satu_n(versi, sub, targets):
    if versi == "iteratif":
        penghitung = iteratif.binary_search
    else:
        penghitung = rekursif.binary_search

    total_waktu = 0.0
    total_putaran = 0
    for t in targets:
        total_waktu += benchmark.ukur_waktu(versi, sub, t)
        total_putaran += penghitung(sub, t)[1]
    return total_waktu / len(targets) * 1e6, total_putaran / len(targets)


def ukur_semua(daftar_n):
    hasil_it = []
    hasil_rek = []
    putaran = []
    for n in daftar_n:
        sub = benchmark.buat_subset(n)
        targets = daftar_target(sub)
        t_it, p_it = ukur_satu_n("iteratif", sub, targets)
        t_rek, _ = ukur_satu_n("rekursif", sub, targets)
        hasil_it.append(t_it)
        hasil_rek.append(t_rek)
        putaran.append(p_it)
    return hasil_it, hasil_rek, putaran

# Garis teoritis c·log2 n. c dicari dengan least squares terhadap
# rata-rata waktu kedua versi, sama seperti di benchmark.py.
def garis_teori(daftar_n, hasil_it, hasil_rek):
    log_n = []
    for n in daftar_n:
        log_n.append(math.log2(n))

    pembilang = 0.0
    pembagi = 0.0
    for i in range(len(daftar_n)):
        rata = (hasil_it[i] + hasil_rek[i]) / 2
        pembilang += rata * log_n[i]
        pembagi += log_n[i] * log_n[i]
    c = pembilang / pembagi

    teori = []
    for x in log_n:
        teori.append(c * x)
    return teori, c


def gambar(daftar_n, hasil_it, hasil_rek, teori, c):
    fig, ax = plt.subplots(figsize=(9, 5.5))

    ax.plot(daftar_n, hasil_it, marker="o", linewidth=2, label="Iteratif")
    ax.plot(daftar_n, hasil_rek, marker="s", linewidth=2, label="Rekursif")
    ax.plot(daftar_n, teori, linestyle="--", color="gray", linewidth=2,
            label=f"Teoritis c·log₂ n: c = {c:.4f} µs")

    ax.set_title("Running Time Binary Search, kasus rata-rata")
    ax.set_xlabel("Ukuran input (n)")
    ax.set_ylabel("Waktu (µs)")
    ax.set_ylim(bottom=0)
    ax.grid(True, which="major", linestyle="-", alpha=0.4)    # kotak-kotak utama
    ax.minorticks_on()
    ax.grid(True, which="minor", linestyle=":", alpha=0.2)    # kotak-kotak kecil
    ax.legend()
    fig.tight_layout()


def cetak_tabel(daftar_n, hasil_it, hasil_rek, teori, putaran):
    print("\nKasus rata-rata")
    print(f"{'n':>8} | {'iteratif (µs)':>14} | {'rekursif (µs)':>14} | {'teoritis (µs)':>14} | {'putaran':>7}")
    print("-" * 70)
    for i in range(len(daftar_n)):
        print(f"{daftar_n[i]:>8} | {hasil_it[i]:>14.3f} | {hasil_rek[i]:>14.3f} | {teori[i]:>14.3f} | {putaran[i]:>7.2f}")


if __name__ == "__main__":
    kelola.muat()
    total = len(data.ambil_data()[1])
    print(f"{total} data dimuat")

    daftar_n = []
    for n in UKURAN:
        if n <= total:
            daftar_n.append(n)

    hasil_it, hasil_rek, putaran = ukur_semua(daftar_n)
    teori, c = garis_teori(daftar_n, hasil_it, hasil_rek)
    cetak_tabel(daftar_n, hasil_it, hasil_rek, teori, putaran)
    gambar(daftar_n, hasil_it, hasil_rek, teori, c)
    plt.show()
