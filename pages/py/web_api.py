# web_api.py
# Pengganti app.py untuk versi Cloudflare Pages.
# Python berjalan di browser (Pyodide), jadi tidak ada server Flask.
# JavaScript memanggil handle(method, path, query_json, body_json)
# dan mendapat JSON {"status": ..., "isi": ...}.
# Endpoint dan isi respons sama persis dengan app.py.
import json
import math
import re

import benchmark
import data
import kelola
import pencarian
from config import BARIS_PER_HAL, LABEL, LOOP, MAKS_HASIL, PESAN_KOSONG

PATH_CSV = "/data.csv"          # file di sistem file virtual Pyodide
PATH_UNDUH = "/data_unduh.csv"


class InputSalah(ValueError):
    pass


class TidakAda(LookupError):
    pass


def _angka(q, nama, wajib=True):
    teks = str(q.get(nama, "")).strip()
    if teks == "":
        if wajib:
            raise InputSalah(f'Parameter "{nama}" wajib diisi')
        return None
    try:
        nilai = float(teks)
    except ValueError:
        raise InputSalah(f'Parameter "{nama}" harus berupa angka')
    if math.isnan(nilai) or math.isinf(nilai):
        raise InputSalah(f'Parameter "{nama}" harus angka biasa')
    return nilai


def _versi(q):
    versi = q.get("versi", "iteratif")
    if versi not in ("iteratif", "rekursif"):
        raise InputSalah('versi harus "iteratif" atau "rekursif"')
    return versi


# ---------------------------------------------------------------- endpoint

def get_config(q):
    total = len(data.ambil_data()[1])
    n_min, n_max, langkah = benchmark.rentang_slider(total)
    return {
        "min": n_min,
        "max": n_max,
        "step": langkah,
        "total_data": total,
        "baris_per_hal": BARIS_PER_HAL,
        "maks_hasil": MAKS_HASIL,
        "ulangan": LOOP,
        "label": LABEL,
        "kolom": kelola.ambil_kolom(),
        "mode": list(benchmark.MODE),
    }


def get_data(q):
    try:
        hal = int(q.get("hal", 1))
    except ValueError:
        raise InputSalah('Parameter "hal" harus bilangan bulat')
    return data.ambil_halaman(hal)


def get_cari(q):
    jenis = q.get("jenis", "satu")
    versi = _versi(q)

    if jenis == "satu":
        hasil = pencarian.cari_satu(_angka(q, "nilai"), versi)
    elif jenis == "duplikat":
        hasil = pencarian.cari_duplikat(_angka(q, "nilai"), versi)
    elif jenis == "rentang":
        hasil = pencarian.cari_rentang(_angka(q, "min"), _angka(q, "max"), versi)
    else:
        raise InputSalah('jenis harus "satu", "duplikat", atau "rentang"')

    if hasil == PESAN_KOSONG:
        return {"ditemukan": False, "pesan": PESAN_KOSONG}

    baris, k, waktu, perbandingan = hasil
    if jenis == "satu":
        respons = {"baris": [baris], "indeks": k, "jumlah": 1}
    else:
        respons = {"baris": baris, "jumlah": k}

    respons.update({
        "ditemukan": True,
        "jenis": jenis,
        "versi": versi,
        "ditampilkan": len(respons["baris"]),
        "waktu_us": waktu * 1e6,
        "perbandingan": perbandingan,
    })
    return respons


def get_grafik(q):
    n_max = _angka(q, "n_max", wajib=False)
    mode = q.get("mode", "rata-rata")
    if mode not in benchmark.MODE:
        raise InputSalah(f"mode harus salah satu dari {list(benchmark.MODE)}")
    total = len(data.ambil_data()[1])
    try:
        return benchmark.data_grafik(n_max if n_max else total, mode)
    except ValueError as e:
        raise InputSalah(str(e))


def post_data(isian):
    try:
        return {"baris": kelola.tambah(isian), "peringatan": None}
    except ValueError as e:
        raise InputSalah(str(e))


def put_data(id_baris, isian):
    try:
        baris = kelola.ubah(id_baris, isian)
    except ValueError as e:
        raise InputSalah(str(e))
    if baris is None:
        raise TidakAda(f"Data dengan id {id_baris} tidak ada")
    return {"baris": baris, "peringatan": None}


def delete_data(id_baris):
    baris = kelola.hapus(id_baris)
    if baris is None:
        raise TidakAda(f"Data dengan id {id_baris} tidak ada")
    return {"baris": baris, "peringatan": None}


# ---------------------------------------------------------------- router

def handle(method, path, query_json="{}", body_json=None):
    q = json.loads(query_json or "{}")
    try:
        isian = json.loads(body_json) if body_json else None
    except ValueError:
        isian = None

    try:
        m = re.fullmatch(r"/data/(\d+)", path)
        if method == "GET" and path == "/config":
            isi, status = get_config(q), 200
        elif method == "GET" and path == "/data":
            isi, status = get_data(q), 200
        elif method == "GET" and path == "/ringkasan":
            isi, status = pencarian.ringkasan(), 200
        elif method == "GET" and path == "/cari":
            isi, status = get_cari(q), 200
        elif method == "GET" and path == "/grafik":
            isi, status = get_grafik(q), 200
        elif method == "POST" and path == "/data":
            isi, status = post_data(isian), 201
        elif method == "PUT" and m:
            isi, status = put_data(int(m.group(1)), isian), 200
        elif method == "DELETE" and m:
            isi, status = delete_data(int(m.group(1))), 200
        else:
            isi, status = {"error": f"{method} {path} tidak dikenal"}, 404
    except InputSalah as e:
        isi, status = {"error": str(e)}, 400
    except TidakAda as e:
        isi, status = {"error": str(e)}, 404

    return json.dumps({"status": status, "isi": isi})


# Dipanggil sekali saat halaman dibuka.
def mulai():
    kelola.muat(PATH_CSV)
    return len(data.ambil_data()[1])


# Menulis data (termasuk hasil CRUD) ke CSV untuk diunduh pengguna.
def unduh_csv():
    kelola.simpan_data(PATH_UNDUH)
    with open(PATH_UNDUH, encoding="utf-8") as f:
        return f.read()
