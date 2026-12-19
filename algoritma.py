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
    if low > high:
        return -1

    mid = (low + high) // 2
    if arr[mid] == target:
        return mid
    elif arr[mid] < target:
        return bs_rekursif(arr, target, mid + 1, high)
    else:
        return bs_rekursif(arr, target, low, mid - 1)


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
    # Base case: batas pencarian sudah ditemukan
    if low == high:
        return low

    mid = (low + high) // 2

    if arr[mid] < target:
        return batas_bawah_rekursif(arr, target, mid + 1, high)
    else:
        return batas_bawah_rekursif(arr, target, low, mid)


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
    if low == high:
        return low

    mid = (low + high) // 2

    if arr[mid] <= target:
        return batas_atas_rekursif(arr, target, mid + 1, high)
    else:
        return batas_atas_rekursif(arr, target, low, mid)