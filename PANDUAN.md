# Panduan Aplikasi Binary Search

Deskripsi tugas ada di `README.md`. File ini menjelaskan isi kode dan cara menjalankan aplikasinya.

## File inti

| File | Isi |
|---|---|
| `config.py` | Semua angka yang bisa direvisi: `PATH`, `N`, `N_MIN`, `STEPS`, `MAX_STEPS`, `LOOP`, `SEED`, `BARIS_PER_HAL` |
| `data.py` | `insertion_sort()`, `muat_data()` (baca CSV, ambil `N` baris, urutkan Amount dengan insertion sort, tidak ikut diukur), `ambil_data()`, `ambil_halaman(hal)` |
| `algoritma.py` | Binary search iteratif & rekursif, batas bawah (lower bound) & batas atas (upper bound) |
| `fitur.py` | `cari_satu`, `cari_duplikat`, `cari_rentang(..., versi)` → `(baris, k, waktu)` atau `"Data tidak ditemukan"`. Duplikat dan rentang mengembalikan semua baris yang cocok |

## File tambahan

| File | Isi |
|---|---|
| `kelola.py` | `muat()` (memanggil `data.muat_data()`), `simpan_data()`, `tambah()`, `ubah()`, `hapus()`. Posisi data dicari dengan `batas_atas_iteratif` / `batas_bawah_iteratif` dari `algoritma.py`, lalu elemen digeser agar data tetap terurut |
| `search/iteratif.py`, `search/rekursif.py` | `binary_search`, `lower_bound`, `upper_bound`. Langkahnya sama persis dengan `algoritma.py`, ditambah hitungan putaran. Semua mengembalikan `(hasil, jumlah_putaran)` |
| `pencarian.py` | Memanggil `fitur.py` (pencarian + waktu), lalu menambahkan jumlah putaran → `(baris, k, waktu, putaran)`. Juga `ringkasan()` untuk kartu dashboard |
| `benchmark.py` | `buat_subset(n)` (cache), `pilih_target(sub, mode)`, `ukur_waktu(versi, ...)` (timeit `LOOP` kali terhadap `algoritma.py`), `data_grafik(n_max, mode)` |
| `grafik_laporan.py` | Grafik running time kasus rata-rata untuk laporan (matplotlib): iteratif, rekursif, dan teoritis `c·log₂ n`, plus tabel angka di terminal |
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

Grafik laporan: `python grafik_laporan.py` (ukuran input diatur di variabel `UKURAN`)

## API

| Method | URL | Keterangan |
|---|---|---|
| GET | `/config` | `min`, `max`, `step` untuk slider (+ kolom, mode) |
| GET | `/data?hal=1` | Data per halaman |
| GET | `/ringkasan` | Statistik dataset untuk kartu dashboard |
| GET | `/cari?jenis=satu&nilai=1.5&versi=iteratif` | Cari satu data |
| GET | `/cari?jenis=duplikat&nilai=1.5&versi=rekursif` | Cari semua duplikat (semua hasil dikirim, ditampilkan per halaman di web) |
| GET | `/cari?jenis=rentang&min=10&max=20&versi=iteratif` | Cari rentang (semua hasil dikirim, ditampilkan per halaman di web) |
| GET | `/grafik?n_max=100000&mode=terburuk` | Data grafik; mode: `terbaik`, `rata-rata`, `terburuk` |
| POST | `/data` | Tambah (JSON, `Amount` wajib) |
| PUT | `/data/<id>` | Ubah |
| DELETE | `/data/<id>` | Hapus |

## Catatan pengukuran

- Waktu yang diukur hanya pemanggilan algoritma di `algoritma.py` (pengurutan dan penghitungan putaran tidak ikut diukur).
- Grafik: tiap titik = rata-rata `LOOP` kali pencarian. Garis teori `c·log₂ n`,
  `c` dicari lewat least squares terhadap rata-rata waktu kedua versi.
- Jumlah putaran = banyaknya putaran loop / pemanggilan rekursif (1 putaran = 1 perbandingan tiga arah `arr[mid]` dengan target).
  Kasus terburuk cari satu = ⌊log₂ n⌋ + 1. Duplikat dan rentang = putaran lower bound + upper bound (paling banyak 2⌈log₂ n⌉).
- Kasus terbaik: elemen tengah; rata-rata: elemen acak (pakai `SEED`); terburuk: nilai di luar data.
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
2. **Coba dulu di laptop**: `python -m http.server 8000 --directory pages`, lalu buka
   http://localhost:8000 (jangan buka `pages/index.html` langsung dengan double-click).
3. **Upload manual**: dash.cloudflare.com → Workers & Pages → Create → Pages →
   Upload assets → seret folder `pages`.
4. **Lewat GitHub**: commit & push (termasuk folder `pages/`), lalu
   Create → Pages → Connect to Git → pilih repo. Build command **kosong**,
   Build output directory **`pages`**. `pages/.gitignore` membuat `pages/data.csv`
   tetap ikut ter-push walaupun `.gitignore` utama mengabaikan `*.csv`.

Catatan versi web:
- Tambah/ubah/hapus hanya tersimpan di tab browser sampai halaman dimuat ulang;
  tombol **Unduh CSV** mengunduh data terbaru.
- Waktu diukur di Python-WebAssembly, jadi angkanya lebih besar daripada versi Flask,
  tetapi bentuk kurvanya tetap log n. `pages/_headers` mengaktifkan timer presisi tinggi.
