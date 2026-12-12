# search/iteratif.py
# Binary search versi ITERATIF.
# Semua fungsi mengembalikan (hasil, jumlah_perbandingan).
# jumlah_perbandingan = banyaknya perbandingan arr[mid] dengan target.


# Mencari indeks salah satu elemen yang == target.
# hasil = indeks, atau -1 jika tidak ada.
def binary_search(arr, target):
    low = 0
    high = len(arr) - 1
    hasil = -1
    perbandingan = 0

    while low <= high and hasil == -1:
        mid = (low + high) // 2
        perbandingan += 1
        if arr[mid] == target:
            hasil = mid
        else:
            perbandingan += 1
            if arr[mid] < target:
                low = mid + 1
            else:
                high = mid - 1

    return hasil, perbandingan


# Posisi pertama yang arr[i] >= target (len(arr) jika tidak ada).
def lower_bound(arr, target):
    low = 0
    high = len(arr)
    perbandingan = 0

    while low < high:
        mid = (low + high) // 2
        perbandingan += 1
        if arr[mid] < target:
            low = mid + 1
        else:
            high = mid

    hasil = low
    return hasil, perbandingan


# Posisi pertama yang arr[i] > target (len(arr) jika tidak ada).
def upper_bound(arr, target):
    low = 0
    high = len(arr)
    perbandingan = 0

    while low < high:
        mid = (low + high) // 2
        perbandingan += 1
        if arr[mid] <= target:
            low = mid + 1
        else:
            high = mid

    hasil = low
    return hasil, perbandingan
