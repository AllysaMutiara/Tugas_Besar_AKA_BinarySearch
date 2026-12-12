# Panduan Aplikasi Binary Search

Deskripsi tugas ada di `README.md`. File ini menjelaskan cara menjalankan aplikasinya.

## File asli (tidak diubah)

| File | Isi |
|---|---|
| `config.py` | Semua angka yang bisa direvisi: `PATH`, `N`, `N_MIN`, `STEPS`, `MAX_STEPS`, `LOOP`, `SEED`, `BARIS_PER_HAL`, `MAKS_HASIL` |
| `data.py` | `muat_data()` (baca CSV, ambil `N` baris, urutkan Amount — tidak dihitung), `ambil_data()`, `ambil_halaman(hal)` |
| `algoritma.py` | Binary search iteratif & rekursif, batas bawah & batas atas |
| `fitur.py` | `cari_satu`, `cari_duplikat`, `cari_rentang(..., versi)` → `(baris, k, waktu)` atau `"Data tidak ditemukan"` |

## File tambahan

| File | Isi |
|---|---|
| `kelola.py` | `muat()` (memanggil `data.muat_data()` asli), `simpan_data()`, `tambah()`, `ubah()`, `hapus()` dengan `bisect.insort` agar data tetap terurut |
| `search/iteratif.py`, `search/rekursif.py` | `binary_search`, `lower_bound`, `upper_bound` — langkahnya sama persis dengan `algoritma.py`, ditambah hitungan perbandingan. Semua mengembalikan `(hasil, jumlah_perbandingan)` |
| `pencarian.py` | Memanggil `fitur.py` asli (pencarian + waktu), lalu menambahkan jumlah perbandingan → `(baris, k, waktu, perbandingan)`. Juga `ringkasan()` untuk kartu dashboard |
| `benchmark.py` | `buat_subset(n)` (cache), `pilih_target(sub, mode)`, `ukur_waktu(fungsi, ...)` (timeit, `LOOP` kali), `data_grafik(n_max, mode)` |
| `app.py` + `templates/` + `static/` | Server Flask dan frontend (dashboard "Midnight Blue", font & Chart.js tanpa CDN) |
| `test_aplikasi.py` | Uji otomatis, termasuk uji bahwa `search/` identik dengan `algoritma.py` |
| `build_pages.py`, `pages_src/`, `pages/` | Versi Cloudflare Pages (Python jalan di browser lewat Pyodide) |

## Menjalankan di laptop

```bash
pip install -r requirements.txt
# atur PATH di config.py ke lokasi CSV
python app.py
# buka http://127.0.0.1:5000
```

Uji: `python -m unittest test_aplikasi -v`

## API

| Method | URL | Keterangan |
|---|---|---|
| GET | `/config` | `min`, `max`, `step` untuk slider (+ kolom, mode) |
| GET | `/data?hal=1` | Data per halaman |
| GET | `/ringkasan` | Statistik dataset untuk kartu dashboard |
| GET | `/cari?jenis=satu&nilai=1.5&versi=iteratif` | Cari satu data |
| GET | `/cari?jenis=duplikat&nilai=1.5&versi=rekursif` | Cari semua duplikat |
| GET | `/cari?jenis=rentang&min=10&max=20&versi=iteratif` | Cari rentang |
| GET | `/grafik?n_max=100000&mode=terburuk` | Data grafik; mode: `terbaik`, `rata-rata`, `terburuk` |
| POST | `/data` | Tambah (JSON, `Amount` wajib) |
| PUT | `/data/<id>` | Ubah |
| DELETE | `/data/<id>` | Hapus |

## Catatan pengukuran

- Waktu yang diukur hanya pemanggilan algoritma (pengurutan tidak dihitung).
- Grafik: tiap titik = rata-rata `LOOP` kali pencarian. Garis teori `c·log₂ n`,
  `c` dicari lewat least squares terhadap rata-rata waktu kedua versi.
- Jumlah perbandingan = banyaknya perbandingan `arr[mid]` dengan target.
  Kasus terbaik: elemen tengah; rata-rata: elemen acak (pakai `SEED`); terburuk: nilai di luar data.
- Jika data terlalu sedikit untuk `N_MIN`/`STEPS` (kurang dari 10 titik),
  grafik otomatis dibagi menjadi sekitar `MAX_STEPS` titik.

## Deploy ke Cloudflare Pages (*.pages.dev)

Pages hanya menyajikan file statis, jadi Flask tidak dipakai. Python dijalankan di browser
dengan Pyodide; semua file Python di atas dipakai apa adanya, sedangkan `app.py`
digantikan `pages_src/web_api.py` (endpoint sama).

1. `python build_pages.py` → membuat `pages/data.csv` (kolom V1..V28 dibuang agar di bawah
   batas 25 MiB per file), menyalin kode Python ke `pages/py/`, `static/` ke `pages/static/`,
   dan membuat `pages/index.html`. Jalankan ulang setiap kali kode berubah.
   - `python build_pages.py D:/AKA/file_lain.csv` → pakai CSV lain
   - `python build_pages.py --tanpa-data` → tanpa dataset; pengunjung men-drag CSV sendiri
2. **Upload manual**: dash.cloudflare.com → Workers & Pages → Create → Pages →
   Upload assets → seret folder `pages`.
3. **Lewat GitHub**: commit & push (termasuk folder `pages/`), lalu
   Create → Pages → Connect to Git → pilih repo. Build command **kosong**,
   Build output directory **`pages`**. `pages/.gitignore` membuat `pages/data.csv`
   tetap ikut ter-push walaupun `.gitignore` utama mengabaikan `*.csv`.

Catatan versi web:
- Tambah/ubah/hapus hanya tersimpan di tab browser sampai halaman dimuat ulang;
  tombol **Unduh CSV** mengunduh data terbaru.
- Waktu diukur di Python-WebAssembly, jadi angkanya lebih besar daripada versi Flask,
  tetapi bentuk kurvanya tetap log n. `pages/_headers` mengaktifkan timer presisi tinggi.
