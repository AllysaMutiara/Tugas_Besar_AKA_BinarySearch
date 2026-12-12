# kelola.py
# Tambahan untuk data.py (data.py TIDAK diubah):
#   muat()        -> memanggil data.muat_data() asli, lalu menyiapkan CRUD
#   simpan_data() -> menulis data kembali ke CSV
#   tambah(), ubah(), hapus() -> memakai bisect.insort agar data tetap terurut
#
# CRUD bekerja langsung pada list milik data.py (data._data dan data._kunci),
# jadi data.ambil_data() dan data.ambil_halaman() asli tetap melihat data terbaru.
import bisect
import csv
import os

import data
from config import LABEL

_per_id = {}     # id -> baris, supaya ubah/hapus tidak perlu mencari linear
_kolom = []      # nama kolom CSV (urutan asli)
_sisa = []       # baris CSV di luar N (dibiarkan apa adanya saat simpan)
_id_berikut = 1
_versi = 0       # naik setiap data berubah (dipakai cache benchmark)


# ---------------------------------------------------------------- muat/simpan

def muat(path=None):
    """Muat data lewat data.muat_data() asli, lalu siapkan CRUD.
    path opsional: jika diisi, data.PATH diarahkan ke file itu."""
    global _per_id, _kolom, _sisa, _id_berikut, _versi

    if path is not None:
        data.PATH = path
    path = data.PATH

    # baca nama kolom (dan cek kolom kunci) sebelum data.muat_data()
    with open(path, "r", newline="") as file:
        reader = csv.DictReader(file)
        kolom = list(reader.fieldnames or [])
        if LABEL not in kolom:
            raise ValueError(f'Kolom "{LABEL}" tidak ada')
        sisa = [baris for nomor, baris in enumerate(reader) if nomor >= data.N]

    data.muat_data()

    semua, _ = data.ambil_data()
    _kolom = kolom
    _sisa = sisa
    _per_id = {b["id"]: b for b in semua}
    _id_berikut = max(_per_id, default=0) + 1
    _versi += 1


def simpan_data(path=None):
    """Tulis data (urut id = urutan asli CSV) lalu baris sisa.
    Ditulis ke file sementara dulu agar CSV tidak rusak bila gagal di tengah."""
    path = path or data.PATH
    sementara = path + ".tmp"
    with open(sementara, "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=_kolom, extrasaction="ignore")
        writer.writeheader()
        for i in sorted(_per_id):
            writer.writerow(_per_id[i])
        writer.writerows(_sisa)
    os.replace(sementara, path)


# ---------------------------------------------------------------- baca

def ambil_kolom():
    return list(_kolom)


def ambil_versi():
    return _versi


def ambil_baris(id_baris):
    return _per_id.get(id_baris)


def ambil_urutan_asli():
    """Nilai Amount dalam urutan asli CSV (urut id), untuk subset benchmark."""
    return [_per_id[i][LABEL] for i in sorted(_per_id)]


# ---------------------------------------------------------------- CRUD

def _rapikan(isian, dasar=None):
    """Ubah input menjadi baris yang valid. Amount wajib angka >= 0."""
    if not isinstance(isian, dict):
        raise ValueError("Data harus berupa objek JSON")

    baris = dict(dasar) if dasar else {k: "0" for k in _kolom}

    for k in _kolom:
        if k in isian and k != LABEL:
            baris[k] = str(isian[k])

    if LABEL in isian:
        try:
            nilai = float(isian[LABEL])
        except (TypeError, ValueError):
            raise ValueError(f"{LABEL} harus berupa angka")
        if nilai != nilai or nilai < 0:          # NaN atau negatif
            raise ValueError(f"{LABEL} harus angka >= 0")
        baris[LABEL] = nilai
    elif dasar is None:
        raise ValueError(f"{LABEL} wajib diisi")

    return baris


def _sisipkan(baris):
    """Sisipkan ke posisi yang benar dengan bisect.insort (cari posisi O(log n))."""
    semua, kunci = data.ambil_data()
    nilai = baris[LABEL]
    posisi = bisect.bisect_right(kunci, nilai)
    bisect.insort(kunci, nilai)          # insort menaruh di posisi bisect_right
    semua.insert(posisi, baris)


def _keluarkan(baris):
    """Keluarkan baris dari list data tanpa merusak urutan."""
    semua, kunci = data.ambil_data()
    posisi = bisect.bisect_left(kunci, baris[LABEL])
    while semua[posisi] is not baris:    # lewati Amount kembar
        posisi += 1
    del semua[posisi]
    del kunci[posisi]


def tambah(isian):
    global _id_berikut, _versi
    baris = _rapikan(isian)
    baris["id"] = _id_berikut
    _id_berikut += 1

    _sisipkan(baris)
    _per_id[baris["id"]] = baris
    _versi += 1
    return baris


def ubah(id_baris, isian):
    global _versi
    lama = _per_id.get(id_baris)
    if lama is None:
        return None

    baru = _rapikan(isian, dasar=lama)
    baru["id"] = id_baris

    _keluarkan(lama)
    _sisipkan(baru)
    _per_id[id_baris] = baru
    _versi += 1
    return baru


def hapus(id_baris):
    global _versi
    baris = _per_id.pop(id_baris, None)
    if baris is None:
        return None

    _keluarkan(baris)
    _versi += 1
    return baris
