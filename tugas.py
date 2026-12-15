"""Modul tugas proyek SO. Fungsi di file ini di-import oleh process worker."""
import hashlib
import math
import random
import urllib.request


# ================= W1: unduh satu file =================
def unduh(i, port):
    """Unduh file ke-i dari server lokal, kembalikan hash SHA-256 isinya."""
    with urllib.request.urlopen(f"http://127.0.0.1:{port}/file/{i}", timeout=60) as resp:
        data = resp.read()
    return hashlib.sha256(data).hexdigest()


# ================= W2: olah satu gambar =================
def buat_gambar(i, seed, sisi):
    """ Gambar RGB sintetis yang deterministik: list baris berisi tuple (r, g, b)."""
    rng = random.Random(seed * 100_003 + i)
    cx, cy = rng.randrange(sisi), rng.randrange(sisi)
    skala = 255 / sisi
    gambar = []
    for y in range(sisi):
        baris = []
        for x in range(sisi):
            v = max(0, 255 - int((abs(x - cx) + abs(y - cy)) * skala))
            baris.append(((v + rng.randrange(48)) % 256,
                          (v // 2 + rng.randrange(48)) % 256,
                          (255 - v + rng.randrange(48)) % 256))
        gambar.append(baris)
    return gambar


def grayscale(gambar):
    """[TODO] Ubah gambar RGB menjadi grayscale (list baris berisi int 0-255).

    Menggunakan rumus luminance (0.299*R + 0.587*G + 0.114*B) sesuai kepekaan mata manusia.
    """
    return [
        [min(255, max(0, int(0.299 * r + 0.587 * g + 0.114 * b))) for r, g, b in baris]
        for baris in gambar
    ]


def operasi_tambahan(gray):
    """[TODO] Deteksi tepi Sobel 3x3 dengan loop Python murni.

    Piksel di tepi terluar gambar diisi 0 karena tidak memiliki jendela 3x3 yang utuh.
    """
    tinggi = len(gray)
    lebar = len(gray[0])
    hasil = [[0] * lebar for _ in range(tinggi)]
    for y in range(1, tinggi - 1):
        atas = gray[y - 1]
        tengah = gray[y]
        bawah = gray[y + 1]
        baris_hasil = hasil[y]
        for x in range(1, lebar - 1):
            gx = (
                -atas[x - 1] + atas[x + 1]
                - 2 * tengah[x - 1] + 2 * tengah[x + 1]
                - bawah[x - 1] + bawah[x + 1]
            )
            gy = (
                -atas[x - 1] - 2 * atas[x] - atas[x + 1]
                + bawah[x - 1] + 2 * bawah[x] + bawah[x + 1]
            )
            mag = math.isqrt(gx * gx + gy * gy)
            baris_hasil[x] = 255 if mag > 255 else mag
    return hasil


def threshold(gray, ambang):
    """[TODO] Ubah setiap piksel menjadi 0 atau 255 berdasarkan ambang."""
    return [[255 if v >= ambang else 0 for v in baris] for baris in gray]


def olah_gambar(i, seed, sisi, ambang):
    """[DISEDIAKAN] Pipeline lengkap W2. Mengembalikan hash hasil agar keluaran antarvarian bisa dibandingkan."""
    g = grayscale(buat_gambar(i, seed, sisi))
    g = operasi_tambahan(g)
    biner = threshold(g, ambang)
    return hashlib.sha256(bytes(v for baris in biner for v in baris)).hexdigest()
