# search/rekursif.py
# Binary search versi REKURSIF.
# Nama dan isi fungsi sama dengan search/iteratif.py.
# Semua fungsi mengembalikan (hasil, jumlah_perbandingan).
# Parameter low/high opsional: pemanggilan cukup fungsi(arr, target).


# Mencari indeks salah satu elemen yang == target.
# hasil = indeks, atau -1 jika tidak ada.
def binary_search(arr, target, low=0, high=None):
    if high is None:
        high = len(arr) - 1

    hasil = -1
    perbandingan = 0

    if low <= high:
        mid = (low + high) // 2
        perbandingan += 1
        if arr[mid] == target:
            hasil = mid
        else:
            perbandingan += 1
            if arr[mid] < target:
                hasil, sisa = binary_search(arr, target, mid + 1, high)
            else:
                hasil, sisa = binary_search(arr, target, low, mid - 1)
            perbandingan += sisa

    return hasil, perbandingan


# Posisi pertama yang arr[i] >= target (len(arr) jika tidak ada).
def lower_bound(arr, target, low=0, high=None):
    if high is None:
        high = len(arr)

    hasil = low
    perbandingan = 0

    if low < high:
        mid = (low + high) // 2
        perbandingan += 1
        if arr[mid] < target:
            hasil, sisa = lower_bound(arr, target, mid + 1, high)
        else:
            hasil, sisa = lower_bound(arr, target, low, mid)
        perbandingan += sisa

    return hasil, perbandingan


# Posisi pertama yang arr[i] > target (len(arr) jika tidak ada).
def upper_bound(arr, target, low=0, high=None):
    if high is None:
        high = len(arr)

    hasil = low
    perbandingan = 0

    if low < high:
        mid = (low + high) // 2
        perbandingan += 1
        if arr[mid] <= target:
            hasil, sisa = upper_bound(arr, target, mid + 1, high)
        else:
            hasil, sisa = upper_bound(arr, target, low, mid)
        perbandingan += sisa

    return hasil, perbandingan
