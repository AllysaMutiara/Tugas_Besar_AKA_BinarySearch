import csv
from config import PATH, LABEL, N, BARIS_PER_HAL

# Insertion sort
def insertion_sort(arr, key=lambda x: x):
    for i in range(1, len(arr)):
        item = arr[i]
        j = i - 1
        while j >= 0 and key(arr[j]) > key(item):
            arr[j + 1] = arr[j]
            j -= 1
        arr[j + 1] = item

# Menyimpan seluruh data transaksi
_data = []

# Menyimpan nilai Amount untuk binary search
_kunci = []

# Membaca dan mengurutkan data dari CSV
def muat_data():
    global _data, _kunci

    _data = []

    with open(PATH, 'r', newline='') as file:
        reader = csv.DictReader(file)

        for nomor, baris in enumerate(reader):
            if nomor >= N:
                break

            baris[LABEL] = float(baris[LABEL])
            baris['id'] = nomor + 1

            _data.append(baris)

    # Mengurutkan data berdasarkan Amount (Insertion Sort)
    insertion_sort(_data, key=lambda x: x[LABEL])

    # Mengambil nilai Amount saja
    _kunci = []

    for baris in _data:
        _kunci.append(baris[LABEL])



# Mengambil seluruh data dan nilai Amount
def ambil_data():
    return _data, _kunci


# Mengambil data berdasarkan halaman
def ambil_halaman(hal):
    total_data = len(_data)
    total_halaman = max(1, (total_data + BARIS_PER_HAL - 1) // BARIS_PER_HAL)

    if hal < 1:
        hal = 1

    if hal > total_halaman:
        hal = total_halaman

    awal = (hal - 1) * BARIS_PER_HAL
    akhir = awal + BARIS_PER_HAL

    return {
        'halaman': hal,
        'total_halaman': total_halaman,
        'total_data': total_data,
        'data': _data[awal:akhir]
    }
