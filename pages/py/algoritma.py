# algoritma.py
def bs_iteratif(arr, target):
    low = 0
    high = len(arr) - 1
    hasil = -1

    while low <= high and hasil == -1:
        mid = (low + high) // 2
        if arr[mid] == target:
            hasil = mid
        elif arr[mid] < target:
            low = mid + 1
        else:
            high = mid - 1

    return hasil


def bs_rekursif(arr, target, low, high):
    hasil = -1

    if low <= high:
        mid = (low + high) // 2
        if arr[mid] == target:
            hasil = mid
        elif arr[mid] < target:
            hasil = bs_rekursif(arr, target, mid + 1, high)
        else:
            hasil = bs_rekursif(arr, target, low, mid - 1)

    return hasil


def batas_bawah_iteratif(arr, target):
    low = 0
    high = len(arr)

    while low < high:
        mid = (low + high) // 2
        if arr[mid] < target:
            low = mid + 1
        else:
            high = mid

    hasil = low
    return hasil


def batas_bawah_rekursif(arr, target, low, high):
    hasil = low

    if low < high:
        mid = (low + high) // 2
        if arr[mid] < target:
            hasil = batas_bawah_rekursif(arr, target, mid + 1, high)
        else:
            hasil = batas_bawah_rekursif(arr, target, low, mid)

    return hasil


def batas_atas_iteratif(arr, target):
    low = 0
    high = len(arr)

    while low < high:
        mid = (low + high) // 2
        if arr[mid] <= target:
            low = mid + 1
        else:
            high = mid

    hasil = low
    return hasil


def batas_atas_rekursif(arr, target, low, high):
    hasil = low

    if low < high:
        mid = (low + high) // 2
        if arr[mid] <= target:
            hasil = batas_atas_rekursif(arr, target, mid + 1, high)
        else:
            hasil = batas_atas_rekursif(arr, target, low, mid)

    return hasil