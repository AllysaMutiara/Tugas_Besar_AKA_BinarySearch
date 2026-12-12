# app.py
# Server Flask + frontend (templates/index.html).
# Jalankan:  python app.py   lalu buka http://127.0.0.1:5000
import math
import sys
import threading

from flask import Flask, jsonify, render_template, request

import benchmark
import data
import kelola
import pencarian
from config import BARIS_PER_HAL, LABEL, LOOP, MAKS_HASIL, PATH, PESAN_KOSONG

app = Flask(__name__)
_kunci_akses = threading.Lock()   # cegah baca & ubah data bersamaan


# ---------------------------------------------------------------- helper

class InputSalah(ValueError):
    pass


def _angka(nama, wajib=True):
    teks = request.args.get(nama, "").strip()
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


def _versi():
    versi = request.args.get("versi", "iteratif")
    if versi not in ("iteratif", "rekursif"):
        raise InputSalah('versi harus "iteratif" atau "rekursif"')
    return versi


def _gagal(pesan, kode=400):
    return jsonify({"error": pesan}), kode


@app.errorhandler(InputSalah)
def _tangani_input(e):
    return _gagal(str(e))


def _simpan():
    """Simpan ke CSV; kembalikan peringatan jika gagal (data di memori tetap)."""
    try:
        kelola.simpan_data()
        return None
    except OSError as e:
        return f"Perubahan belum tersimpan ke CSV: {e}"


# ---------------------------------------------------------------- halaman

@app.get("/")
def index():
    return render_template("index.html")


@app.get("/config")
def config():
    with _kunci_akses:
        total = len(data.ambil_data()[1])
    n_min, n_max, langkah = benchmark.rentang_slider(total)
    return jsonify({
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
    })


@app.get("/data")
def lihat_data():
    try:
        hal = int(request.args.get("hal", 1))
    except ValueError:
        raise InputSalah('Parameter "hal" harus bilangan bulat')
    with _kunci_akses:
        return jsonify(data.ambil_halaman(hal))


@app.get("/ringkasan")
def ringkasan():
    with _kunci_akses:
        return jsonify(pencarian.ringkasan())


# ---------------------------------------------------------------- pencarian

@app.get("/cari")
def cari():
    jenis = request.args.get("jenis", "satu")
    versi = _versi()

    with _kunci_akses:
        if jenis == "satu":
            hasil = pencarian.cari_satu(_angka("nilai"), versi)
        elif jenis == "duplikat":
            hasil = pencarian.cari_duplikat(_angka("nilai"), versi)
        elif jenis == "rentang":
            hasil = pencarian.cari_rentang(_angka("min"), _angka("max"), versi)
        else:
            raise InputSalah('jenis harus "satu", "duplikat", atau "rentang"')

    if hasil == PESAN_KOSONG:
        return jsonify({"ditemukan": False, "pesan": PESAN_KOSONG})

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
    return jsonify(respons)


# ---------------------------------------------------------------- grafik

@app.get("/grafik")
def grafik():
    n_max = _angka("n_max", wajib=False)
    mode = request.args.get("mode", "rata-rata")
    if mode not in benchmark.MODE:
        raise InputSalah(f"mode harus salah satu dari {list(benchmark.MODE)}")

    with _kunci_akses:
        total = len(data.ambil_data()[1])
        try:
            hasil = benchmark.data_grafik(n_max if n_max else total, mode)
        except ValueError as e:
            raise InputSalah(str(e))
    return jsonify(hasil)


# ---------------------------------------------------------------- CRUD

@app.post("/data")
def tambah_data():
    isian = request.get_json(silent=True)
    with _kunci_akses:
        try:
            baris = kelola.tambah(isian)
        except ValueError as e:
            raise InputSalah(str(e))
        peringatan = _simpan()
    return jsonify({"baris": baris, "peringatan": peringatan}), 201


@app.put("/data/<int:id_baris>")
def ubah_data(id_baris):
    isian = request.get_json(silent=True)
    with _kunci_akses:
        try:
            baris = kelola.ubah(id_baris, isian)
        except ValueError as e:
            raise InputSalah(str(e))
        if baris is None:
            return _gagal(f"Data dengan id {id_baris} tidak ada", 404)
        peringatan = _simpan()
    return jsonify({"baris": baris, "peringatan": peringatan})


@app.delete("/data/<int:id_baris>")
def hapus_data(id_baris):
    with _kunci_akses:
        baris = kelola.hapus(id_baris)
        if baris is None:
            return _gagal(f"Data dengan id {id_baris} tidak ada", 404)
        peringatan = _simpan()
    return jsonify({"baris": baris, "peringatan": peringatan})


# ---------------------------------------------------------------- main

if __name__ == "__main__":
    try:
        kelola.muat()
    except FileNotFoundError:
        sys.exit(f"File dataset tidak ditemukan: {PATH}\n"
                 "Ubah PATH di config.py.")
    print(f"{len(data.ambil_data()[1])} baris dimuat dari {PATH}")
    app.run(debug=False, threaded=True)
