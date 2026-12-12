# build_pages.py
# Menyiapkan folder pages/ untuk di-upload ke Cloudflare Pages (*.pages.dev).
#
#   python build_pages.py                 -> pakai PATH dari config.py
#   python build_pages.py D:/AKA/x.csv    -> pakai CSV lain
#   python build_pages.py --semua-kolom   -> ikutkan V1..V28 (file jauh lebih besar)
#   python build_pages.py --tanpa-data    -> tanpa data.csv; pengunjung memilih CSV
#                                            sendiri dari komputernya di halaman web
#
# Yang dilakukan:
#   1. data.csv: N baris pertama (N dari config.py). Kolom V1..V28 dibuang secara default
#      karena tidak ditampilkan dan batas satu file di Pages 25 MiB.
#   2. Menyalin kode Python (config, data, fitur, benchmark, search/) ke pages/py/
#      supaya versi web selalu sama dengan versi Flask.
#   3. Menyalin static/ (gaya dashboard, font, Chart.js) dan membuat
#      pages/index.html dari templates/index.html.
import csv
import os
import re
import shutil
import sys

import config

AKAR = os.path.dirname(os.path.abspath(__file__))
TUJUAN = os.path.join(AKAR, "pages")
BATAS_FILE = 25 * 1024 * 1024

FILE_PY = [
    "config.py", "data.py", "algoritma.py", "fitur.py",
    "kelola.py", "pencarian.py", "benchmark.py",
    "search/__init__.py", "search/iteratif.py", "search/rekursif.py",
]


def buat_csv(sumber, semua_kolom):
    tujuan = os.path.join(TUJUAN, "data.csv")
    with open(sumber, newline="", encoding="utf-8") as fin:
        reader = csv.DictReader(fin)
        kolom = [k for k in reader.fieldnames
                 if semua_kolom or not re.fullmatch(r"V\d+", k)]
        with open(tujuan, "w", newline="", encoding="utf-8") as fout:
            writer = csv.DictWriter(fout, fieldnames=kolom, extrasaction="ignore")
            writer.writeheader()
            jumlah = 0
            for baris in reader:
                if jumlah >= config.N:
                    break
                writer.writerow(baris)
                jumlah += 1

    ukuran = os.path.getsize(tujuan)
    print(f"data.csv   : {jumlah} baris, kolom {kolom}, {ukuran / 1024 / 1024:.1f} MB")
    if ukuran > BATAS_FILE:
        sys.exit("data.csv lebih dari 25 MiB (batas Cloudflare Pages). "
                 "Jalankan tanpa --semua-kolom atau kecilkan N di config.py.")


def salin_python():
    folder = os.path.join(TUJUAN, "py")
    if os.path.isdir(folder):
        shutil.rmtree(folder)
    os.makedirs(os.path.join(folder, "search"))
    for f in FILE_PY:
        shutil.copy(os.path.join(AKAR, f), os.path.join(folder, f))
    shutil.copy(os.path.join(AKAR, "pages_src", "web_api.py"), folder)
    print(f"py/        : {len(FILE_PY) + 1} file Python")


def salin_static():
    tujuan = os.path.join(TUJUAN, "static")
    if os.path.isdir(tujuan):
        shutil.rmtree(tujuan)
    shutil.copytree(os.path.join(AKAR, "static"), tujuan)
    print("static/    : gaya, font, Chart.js")


def buat_index():
    with open(os.path.join(AKAR, "templates", "index.html"), encoding="utf-8") as f:
        html = f.read()
    with open(os.path.join(AKAR, "pages_src", "api_pages.js"), encoding="utf-8") as f:
        js = f.read()

    daftar = FILE_PY + ["web_api.py"]
    js = js.replace("__PY_FILES__", "[" + ", ".join(f'"{x}"' for x in daftar) + "]")

    html, n1 = re.subn(r"<!-- PYODIDE -->",
                       '<script src="pyodide/pyodide.js"></script>', html)
    html, n2 = re.subn(r"/\* API-MULAI.*?/\* API-SELESAI \*/",
                       lambda _: js, html, flags=re.S)
    if n1 != 1 or n2 != 1:
        sys.exit("templates/index.html berubah: penanda PYODIDE / API-MULAI tidak ditemukan.")

    with open(os.path.join(TUJUAN, "index.html"), "w", encoding="utf-8") as f:
        f.write(html)
    print("index.html : dibuat dari templates/index.html")


if __name__ == "__main__":
    argumen = [a for a in sys.argv[1:] if not a.startswith("--")]
    sumber = argumen[0] if argumen else config.PATH

    if "--tanpa-data" in sys.argv:
        lama = os.path.join(TUJUAN, "data.csv")
        if os.path.exists(lama):
            os.remove(lama)
        print("data.csv   : tidak disertakan (pengunjung memilih CSV sendiri)")
    else:
        if not os.path.isfile(sumber):
            sys.exit(f"CSV tidak ditemukan: {sumber}\nUbah PATH di config.py, "
                     "beri path: python build_pages.py D:/AKA/data.csv, "
                     "atau pakai --tanpa-data")
        buat_csv(sumber, "--semua-kolom" in sys.argv)
    salin_python()
    salin_static()
    buat_index()
    print("\nSelesai. Upload folder 'pages' ke Cloudflare Pages.")
