# search/rekursif.py
# Binary search versi REKURSIF.
# Semua fungsi mengembalikan (hasil, jumlah_putaran).
# Parameter low/high opsional: pemanggilan cukup fungsi(arr, target).


# Mencari indeks salah satu elemen yang == target.
# hasil = indeks, atau -1 jika tidak ada.
def binary_search(arr, target, low=0, high=None):
    if high is None:
        high = len(arr) - 1

    hasil = -1
    putaran = 0

    if low <= high:
        mid = (low + high) // 2
        putaran = 1
        if arr[mid] == target:
            hasil = mid
        elif arr[mid] < target:
            hasil, sisa = binary_search(arr, target, mid + 1, high)
            putaran += sisa
        else:
            hasil, sisa = binary_search(arr, target, low, mid - 1)
            putaran += sisa

    return hasil, putaran


# Posisi pertama yang arr[i] >= target (len(arr) jika tidak ada).
def lower_bound(arr, target, low=0, high=None):
    if high is None:
        high = len(arr)

    hasil = low
    putaran = 0

    if low < high:
        mid = (low + high) // 2
        putaran += 1
        if arr[mid] < target:
            hasil, sisa = lower_bound(arr, target, mid + 1, high)
        else:
            hasil, sisa = lower_bound(arr, target, low, mid)
        putaran += sisa

    return hasil, putaran


# Posisi pertama yang arr[i] > target (len(arr) jika tidak ada).
def upper_bound(arr, target, low=0, high=None):
    if high is None:
        high = len(arr)

    hasil = low
    putaran = 0

    if low < high:
        mid = (low + high) // 2
        putaran += 1
        if arr[mid] <= target:
            hasil, sisa = upper_bound(arr, target, mid + 1, high)
        else:
            hasil, sisa = upper_bound(arr, target, low, mid)
        putaran += sisa

    return hasil, putaran