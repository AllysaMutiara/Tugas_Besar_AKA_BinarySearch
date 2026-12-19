# Tugas Besar AKA: Binary Search Iteratif vs Rekursif

Tugas Besar mata kuliah **Analisis Kompleksitas Algoritma (AKA)**. Proyek ini mengimplementasikan
**Binary Search (Pencarian Biner)** dalam dua versi, **iteratif** dan **rekursif**, pada data transaksi
kartu kredit, lalu membandingkan kompleksitas waktu dan memorinya secara teori maupun lewat pengukuran
running time. Hasilnya ditampilkan dalam aplikasi web (dashboard Flask) yang juga bisa di-deploy ke
Cloudflare Pages.

| | |
|---|---|
| **Algoritma** | Binary Search (Pencarian Biner) |
| **Kompleksitas** | O(log n) |
| **Domain studi kasus** | Perbankan dan Transaksi |
| **Dataset** | [Credit Card Fraud Detection Dataset (Kaggle)](https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud) |
| **Kunci pencarian** | Kolom `Amount` (nominal transaksi) |

**Deskripsi kasus:** Binary Search versi iteratif dan rekursif dipakai untuk mencari data secara cepat
pada data transaksi nasabah yang sudah diurutkan berdasarkan nominal transaksi (`Amount`).

> Penjelasan teknis yang lebih rinci (isi tiap file, API, catatan pengukuran, deploy) ada di
> [`PANDUAN.md`](PANDUAN.md).

## Fitur

- **Cari satu data**: transaksi dengan `Amount` tepat sama dengan nilai yang dicari.
- **Cari duplikat**: *semua* transaksi dengan `Amount` yang sama (memakai batas bawah / *lower bound* dan batas atas / *upper bound*).
- **Cari rentang**: semua transaksi dengan `min ≤ Amount ≤ max`.
- **Pilihan versi**: setiap pencarian bisa memakai versi iteratif atau rekursif, dan menampilkan waktu eksekusi (µs) serta jumlah putaran.
- **Grafik running time**: iteratif vs rekursif vs garis teori `c·log₂ n`, untuk kasus terbaik, rata-rata, dan terburuk, dengan slider ukuran input `n`.
- **Dashboard**: ringkasan dataset (total, min, max, rata-rata, median, jumlah fraud, histogram).
- **Kelola data (CRUD)**: tambah, ubah, hapus transaksi; posisi data baru dicari dengan binary search agar data tetap terurut.

## Struktur folder

```
Tugas_Besar_AKA_BinarySearch/
├── README.md            # Deskripsi tugas (dokumen ini)
├── PANDUAN.md           # Panduan teknis: isi file, API, catatan pengukuran, deploy
├── requirements.txt     # flask, matplotlib
├── config.py            # Semua pengaturan: PATH, N, N_MIN, STEPS, MAX_STEPS, LOOP, SEED, BARIS_PER_HAL
│
├── data.py              # Baca CSV, urutkan Amount dengan insertion sort, paginasi
├── algoritma.py         # Binary search iteratif & rekursif, batas bawah & batas atas  ← inti tugas
├── fitur.py             # cari_satu, cari_duplikat, cari_rentang (+ waktu eksekusi)
│
├── search/
│   ├── iteratif.py      # Sama dengan algoritma.py + penghitung putaran
│   └── rekursif.py      # Sama dengan algoritma.py + penghitung putaran
├── pencarian.py         # fitur.py + jumlah putaran, ringkasan dashboard
├── kelola.py            # Muat/simpan CSV, tambah/ubah/hapus data
├── benchmark.py         # Pengukuran running time (timeit) & data grafik
├── grafik_laporan.py    # Grafik running time kasus rata-rata untuk laporan (matplotlib)
├── test_aplikasi.py     # Uji otomatis
│
├── app.py               # Server Flask
├── templates/index.html # Halaman dashboard
├── static/              # CSS, font, Chart.js (tanpa CDN)
│
├── build_pages.py       # Membuat versi statis untuk Cloudflare Pages
├── pages_src/           # Sumber versi Pages (web_api.py, api_pages.js)
└── pages/               # Hasil build Pages (Python jalan di browser lewat Pyodide)
```

## Cara menjalankan

### 1. Persiapan

- Python 3.10 atau lebih baru

```bash
pip install -r requirements.txt
```

### 2. Siapkan dataset

1. Unduh dataset dari [Kaggle: Credit Card Fraud Detection](https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud) (file `creditcard.csv`, harus punya kolom `Amount`).
2. Ubah `PATH` di `config.py` ke lokasi file CSV tersebut, dan `N` ke jumlah baris yang ingin dibaca.

```python
# config.py
PATH = "D:/TugasBesarAKA/creditcard1k.csv"
N = 285000
```

> File `*.csv` tidak ikut di-push ke GitHub karena diabaikan oleh `.gitignore` (kecuali `pages/data.csv`).
> Pengurutan awal memakai insertion sort (O(n²)), jadi memuat data yang sangat besar bisa memakan waktu lama.

### 3. Jalankan aplikasi web

```bash
python app.py
```

Lalu buka http://127.0.0.1:5000 di browser.

### 4. Jalankan uji

```bash
python -m unittest test_aplikasi -v
```

### 5. Grafik untuk laporan

```bash
python grafik_laporan.py
```

Menampilkan grafik running time kasus rata-rata (iteratif, rekursif, teori `c·log₂ n`) dan mencetak
tabel angkanya di terminal. Ukuran input diatur di variabel `UKURAN` di dalam file.

### 6. Versi Cloudflare Pages (opsional)

```bash
python build_pages.py
python -m http.server 8000 --directory pages
```

Buka http://localhost:8000 untuk mencoba, lalu upload folder `pages/` ke Cloudflare Pages. Langkah
lengkapnya ada di [`PANDUAN.md`](PANDUAN.md#deploy-ke-cloudflare-pages-pagesdev).

## Cara kerja algoritma

Data diurutkan sekali di awal berdasarkan `Amount` (di `data.py`, tidak ikut diukur). Setelah itu setiap
pencarian membagi dua ruang pencarian:

1. Ambil elemen tengah `mid = (low + high) // 2`.
2. Jika `arr[mid] == target`, data ditemukan.
3. Jika `arr[mid] < target`, lanjut ke separuh kanan (`low = mid + 1`).
4. Jika `arr[mid] > target`, lanjut ke separuh kiri (`high = mid - 1`).
5. Ulangi sampai ketemu, atau `low > high` (data tidak ditemukan).

- **Iteratif** (`bs_iteratif`) mengulang langkah di atas dengan `while`.
- **Rekursif** (`bs_rekursif`) memanggil dirinya sendiri dengan batas `low`/`high` yang baru.
- **Batas bawah** = indeks pertama dengan `arr[i] ≥ target`; **batas atas** = indeks pertama dengan `arr[i] > target`.
  Jumlah data yang sama dengan `target` = `batas_atas − batas_bawah`. Untuk rentang: `batas_atas(max) − batas_bawah(min)`.
