# Proyek UAS Arsitektur Komputer dan Sistem Operasi
## Thread vs Process vs Async: Perbandingan Kinerja Konkurensi Python pada Pengunduhan File dan Pengolahan Gambar

**Program Studi S-1 Sains Data — Fakultas Matematika dan Ilmu Pengetahuan Alam**  
**Universitas Negeri Surabaya (Semester Gasal 2026/2027)**

---

### Identitas Kelompok 6

| Nama Mahasiswa | NIM |
| :--- | :--- |
| Akmal Surya Basuni | 26031554024 |
| Shahana Aqila | 26031554131 |
| Azzahra Oktarellia Rahma | 26031554147 |

---

### Deskripsi Proyek

Proyek ini membangun dan mengevaluasi simulasi dua *batch job* malam pada layanan *e-learning* kampus untuk menentukan model konkurensi yang paling efisien pada masing-masing karakteristik beban kerja:

1. **W1 — Unduh File (*I/O-bound*):** Mengunduh **300 file** berukuran acak **20–120 KB** dari server HTTP lokal dengan jeda respons acak **40–140 ms** per permintaan, lalu memverifikasi integritasnya menggunakan hash SHA-256.
2. **W2 — Olah Gambar (*CPU-bound*):** Mengolah **300 gambar sintetis** berukuran **128×128 piksel** menggunakan loop Python murni (tanpa NumPy/Pillow/OpenCV agar tidak melepas GIL) melalui tahapan:
   - Konversi **Grayscale** dengan rumus *luminance* (`0.299R + 0.587G + 0.114B`).
   - **Deteksi Tepi Sobel 3×3** (piksel tepi terluar diisi `0`).
   - **Thresholding** biner dengan ambang `128`.

#### Varian Model Konkurensi yang Diuji
- **V1 — Sekuensial:** Satu thread dalam satu process sebagai *baseline* perhitungan *speedup*.
- **V2 — Threading:** `ThreadPoolExecutor` dalam satu process.
- **V3 — Multiprocessing:** `ProcessPoolExecutor` dengan metode start `spawn` dan `chunksize = max(1, len(ids) // (n_worker * 4))`.
- **V4 — Asyncio:**
  - Pada **W1 (`V4`):** *Event loop* satu thread menggunakan `aiohttp` dan `asyncio.Semaphore`.
  - Pada **W2 (`V4a`):** *Coroutine* biasa dalam satu thread.
  - Pada **W2 (`V4b`):** Pendelegasian komputasi melalui `loop.run_in_executor` ke `ProcessPoolExecutor`.

---

### Lingkungan Pengujian & Konfigurasi Eksperimen

| Parameter | Nilai |
| :--- | :--- |
| **Sistem Operasi** | Linux 6.18.58.1-microsoft-standard-WSL2 (Ubuntu) |
| **Versi Python** | Python 3.14.4 (`gil_aktif = True`) |
| **Prosesor (CPU)** | 6 Core Fisik / 12 Core Logis |
| **Memori (RAM)** | 8,2 GB |
| **Seed & ID Konfigurasi** | `6042` (`konfig_id: f0addc14`) |
| **Sidik Hipotesis** | `25a73b64c02b` (dikunci sebelum eksperimen) |
| **Variasi Worker** | `1, 2, 4, 8, 16, 32, 64` |
| **Jumlah Ulangan** | `5` ulangan per konfigurasi (`255` total pengukuran) |

---

### Struktur Repositori

```text
├── Proyek_Arsitektur_Komputer_SO.ipynb         # Notebook utama eksperimen & analisis
├── tugas.py                                    # Modul fungsi W1 (unduh) dan W2 (Sobel murni Python)
├── server_lokal.py                             # Server HTTP lokal simulasi beban I/O
├── pemantau_lokal.py                           # Process terpisah pemantau CPU per core & RSS
├── konfig_kelompok.json                        # Konfigurasi parameter dan spesifikasi mesin uji
├── hipotesis.json                              # Hipotesis awal terkunci beserta sidik & timestamp
├── hasil_mentah.csv                            # Data mentah 255 pengukuran eksperimen penuh
├── grafik1_speedup.png                         # Visualisasi speedup terhadap jumlah worker
├── grafik2_cpu_per_core.png                    # Heatmap pemakaian CPU per core (W2: V2 vs V3)
├── grafik3_context_switch.png                  # Perbandingan context switch voluntary vs non-voluntary
├── Laporan_Proyek_UAS_AKSO_Kelompok_6.docx     # Laporan evaluasi akhir proyek UAS (15 halaman)
├── .gitignore                                  # Daftar pengecualian file lokal
└── README.md                                   # Dokumentasi repositori
```

---

### Cara Menjalankan Proyek

1. **Gunakan lingkungan Linux (Ubuntu / WSL2) dengan Python 3.12+:**
   ```bash
   python3 -m venv .venv_linux
   source .venv_linux/bin/activate
   pip install psutil pandas matplotlib aiohttp jupyter ipykernel
   ```

2. **Buka dan jalankan Notebook:**
   ```bash
   jupyter notebook
   ```
   *(Atau buka folder di VS Code dengan ekstensi **WSL** dan pilih kernel `.venv_linux`, lalu jalankan sel secara berurutan dari Bagian 0 hingga Bagian 8.)*

---

### Ringkasan Hasil Pengukuran Utama

| Workload | Varian Terbaik | Waktu Median Baseline (V1) | Waktu Median Terbaik | Speedup Maksimum | Catatan Kunci |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **W1 (I/O-bound)** | **V4 — Asyncio** *(setara cepat dengan V2, paling efisien)* | 27,96 s | **0,53 s** *(64 worker)* | **52,66×** | V4 hanya mencatat `235` *voluntary context switch* di 64 worker (vs `2.245` pada V2) dengan RAM ~191 MB. |
| **W2 (CPU-bound)** | **V4b / V3 — Process Pool** | 4,29 s | **1,31 s** *(V4b, 8w)* / **1,35 s** *(V3, 16w)* | **3,27×** *(V4b)* / **3,16×** *(V3)* | V2 dan V4a tertahan di ~1,00× akibat GIL & eksekusi sinkron 1 thread; lewat dari 16 worker speedup V3/V4b turun karena *oversubscription* & biaya `spawn`. |

#### Visualisasi Hasil Eksperimen

**1. Speedup terhadap Jumlah Worker**
![Grafik 1 Speedup](grafik1_speedup.png)

**2. Pemakaian CPU per Core pada W2 (Threading vs Multiprocessing, 4 Worker)**
![Grafik 2 CPU per Core](grafik2_cpu_per_core.png)

**3. Context Switch Voluntary vs Non-voluntary (16 Worker)**
![Grafik 3 Context Switch](grafik3_context_switch.png)

---

### Kesimpulan Singkat
- **Untuk beban kerja I/O-bound (W1):** **Asyncio (V4)** merupakan pilihan terbaik karena mencapai *speedup* hingga **52,66×** pada 64 worker dengan jumlah *context switch* dan jejak memori paling rendah berkat *event loop* satu thread.
- **Untuk beban kerja CPU-bound (W2):** **Multiprocessing (V3)** atau **Asyncio + `ProcessPoolExecutor` (V4b)** wajib digunakan untuk melewati batasan GIL dan memanfaatkan banyak core CPU secara paralel, dengan jumlah worker optimal berada di kisaran jumlah core perangkat (**8–16 worker** pada sistem 6 core fisik / 12 core logis).
