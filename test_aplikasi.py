# test_aplikasi.py
# Uji otomatis:  python -m unittest test_aplikasi -v
# Tidak butuh dataset asli: CSV kecil dibuat sementara.
import bisect
import csv
import os
import random
import tempfile
import unittest

import algoritma
import config
import data
import fitur
import kelola
import pencarian
from search import iteratif, rekursif


class UjiAlgoritma(unittest.TestCase):
    def test_sama_dengan_bisect(self):
        rng = random.Random(1)
        for _ in range(300):
            arr = sorted(rng.choice([0, 1, 2.5, 3, 7, 7, 9]) for _ in range(rng.randrange(0, 40)))
            for t in [-1, 0, 1, 2.5, 3, 5, 7, 9, 10]:
                lb, ub = bisect.bisect_left(arr, t), bisect.bisect_right(arr, t)
                for alg in (iteratif, rekursif):
                    self.assertEqual(alg.lower_bound(arr, t)[0], lb)
                    self.assertEqual(alg.upper_bound(arr, t)[0], ub)
                    k, _ = alg.binary_search(arr, t)
                    if lb == ub:
                        self.assertEqual(k, -1)
                    else:
                        self.assertEqual(arr[k], t)

    def test_sama_dengan_algoritma_asli(self):
        """search/ harus memberi hasil identik dengan algoritma.py asli."""
        rng = random.Random(3)
        for _ in range(300):
            arr = sorted(rng.choice([0, 1, 2.5, 3, 7, 7, 9]) for _ in range(rng.randrange(0, 40)))
            n = len(arr)
            for t in [-1, 0, 1, 2.5, 3, 5, 7, 9, 10]:
                self.assertEqual(iteratif.binary_search(arr, t)[0], algoritma.bs_iteratif(arr, t))
                self.assertEqual(rekursif.binary_search(arr, t)[0], algoritma.bs_rekursif(arr, t, 0, n - 1))
                self.assertEqual(iteratif.lower_bound(arr, t)[0], algoritma.batas_bawah_iteratif(arr, t))
                self.assertEqual(rekursif.lower_bound(arr, t)[0], algoritma.batas_bawah_rekursif(arr, t, 0, n))
                self.assertEqual(iteratif.upper_bound(arr, t)[0], algoritma.batas_atas_iteratif(arr, t))
                self.assertEqual(rekursif.upper_bound(arr, t)[0], algoritma.batas_atas_rekursif(arr, t, 0, n))

    def test_perbandingan_sama_dan_logaritmik(self):
        arr = list(range(100_000))
        for t in [0, 50_000, 99_999, -5, 200_000]:
            for nama in ("binary_search", "lower_bound", "upper_bound"):
                a = getattr(iteratif, nama)(arr, t)
                b = getattr(rekursif, nama)(arr, t)
                self.assertEqual(a, b)
                self.assertLessEqual(a[1], 2 * 17 + 2)   # ~2·log2(100000)


class UjiDataDanFitur(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.folder.name, "uji.csv")
        kolom = ["Time"] + [f"V{i}" for i in range(1, 29)] + ["Amount", "Class"]
        rng = random.Random(2)
        with open(self.path, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(kolom)
            for i in range(1500):
                w.writerow([i] + ["0"] * 28 + [rng.choice([1.0, 5.5, 10, 99.99, 250]), 0])
        self.lama = (data.PATH, data.N)
        data.N = 1200                    # sisanya (300 baris) harus tetap utuh saat simpan
        kelola.muat(self.path)

    def tearDown(self):
        data.PATH, data.N = self.lama
        self.folder.cleanup()

    def test_terurut(self):
        _, kunci = data.ambil_data()
        self.assertEqual(len(kunci), 1200)
        self.assertEqual(kunci, sorted(kunci))

    def test_crud_tetap_terurut_dan_tersimpan(self):
        b = kelola.tambah({"Amount": "42.5", "Time": "9"})
        self.assertEqual(pencarian.cari_satu(42.5, "rekursif")[0]["id"], b["id"])
        kelola.ubah(b["id"], {"Amount": 7})
        self.assertEqual(pencarian.cari_satu(42.5, "iteratif"), config.PESAN_KOSONG)
        self.assertEqual(pencarian.cari_satu(7, "iteratif")[0]["id"], b["id"])
        kelola.hapus(1)
        _, kunci = data.ambil_data()
        self.assertEqual(kunci, sorted(kunci))
        self.assertEqual(len(kunci), 1200)
        # data.ambil_halaman() asli ikut melihat perubahan
        self.assertEqual(data.ambil_halaman(1)["total_data"], 1200)

        kelola.simpan_data(self.path)
        with open(self.path) as f:
            self.assertEqual(sum(1 for _ in f), 1 + 1200 + 300)

        with self.assertRaises(ValueError):
            kelola.tambah({"Amount": "abc"})
        with self.assertRaises(ValueError):
            kelola.tambah({"Amount": -1})

    def test_pencarian_memakai_fitur_asli(self):
        _, kunci = data.ambil_data()
        for versi in ("iteratif", "rekursif"):
            baris, k, waktu, p = pencarian.cari_duplikat(5.5, versi)
            self.assertEqual(k, kunci.count(5.5))
            self.assertEqual(k, fitur.cari_duplikat(5.5, versi)[1])     # sama dengan fitur.py asli
            self.assertTrue(all(b["Amount"] == 5.5 for b in baris))
            self.assertLessEqual(len(baris), config.MAKS_HASIL)

            _, k, _, _ = pencarian.cari_rentang(5, 100, versi)
            self.assertEqual(k, sum(1 for x in kunci if 5 <= x <= 100))

            self.assertEqual(pencarian.cari_rentang(100, 5, versi), config.PESAN_KOSONG)
            self.assertEqual(pencarian.cari_duplikat(3.3, versi), config.PESAN_KOSONG)


if __name__ == "__main__":
    unittest.main()
