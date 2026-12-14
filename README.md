# Tugas Besar Analisis Kompleksitas Algoritma — Traversal Pohon Biner (BST) Pariwisata Indonesia

Aplikasi web interaktif, program benchmark Python, dan laporan lengkap untuk studi kasus:
> **Traversal Pohon Biner (Preorder / Inorder / Postorder) — $O(n)$**  
> **Pariwisata:** Menyusun data destinasi wisata ke dalam **Binary Search Tree (BST)** berdasarkan *rating* untuk mempercepat pencarian destinasi dengan *rating* tertentu, menggunakan **Indonesia Tourism Destination Dataset**.

---

## Fitur Utama Aplikasi Web

Memenuhi dan melampaui seluruh **5 Application Requirements** pada Deskripsi Tugas Besar:

1. **Antarmuka Utama Modern & Responsif** — dilengkapi ringkasan 4 dataset asli (437 destinasi, 10.000 rating, 100 paket wisata, 300 wisatawan) dan 4 tab kerja interaktif.
2. **Pemilihan Algoritma & Skenario** — pengguna dapat memilih **Iteratif**, **Rekursif**, atau **Bandingkan Keduanya**, memilih **Inorder / Preorder / Postorder**, serta memilih skenario **Best Case (Balanced BST)**, **Average Case (Urutan Asli Dataset)**, dan **Worst Case (Skewed BST)**.
3. **Penentuan Input Size ($n$) Fleksibel** — uji ukuran tunggal ($n = 1 \dots 20.000$) dengan tombol cepat maupun seri multi-ukuran otomatis (`1, 10, 20, 50, 100, 200, 437, 1000, 2500, 5000, 10000`).
4. **Tabel Perbandingan Running Time Iteratif vs Rekursif** — menampilkan tinggi pohon $h$, rata-rata waktu (ms), kedalaman stack maksimum ($O(h)$), deteksi *Stack Overflow*, verifikasi kesamaan output, serta tombol **Unduh CSV**.
5. **Visualisasi Grafik Running Time Interaktif** — grafik Canvas HiDPI dengan hover tooltip, toggle **Waktu (ms) vs Kedalaman Stack**, toggle **Skala Linear vs Logaritmik**, garis referensi $O(n)$, serta tombol **Unduh PNG**.
6. **Bonus Fitur Studi Kasus & Presentasi:**
   - **Tab Eksplorasi & Cari Rating BST:** pencarian rentang rating menggunakan *BST Pruning* (memangkas hingga 85,6% node pada 437 destinasi asli) + modal detail destinasi, ulasan, demografi wisatawan, dan paket wisata.
   - **Tab Visualisasi Pohon & Animasi:** diagram SVG BST destinasi nyata dengan animasi langkah-demi-langkah (*Play / Pause / Step*) beserta tampilan isi **Explicit Stack / Call Stack** secara real-time.
   - **Tab Pseudocode & Analisis:** ringkasan penurunan kompleksitas asimtotik dan pseudocode lengkap.

---

## Struktur Proyek

```text
d:\AKA-Tranvesal_Pohon_Biner\
├── data\                           # 4 berkas CSV asli Indonesia Tourism Destination Dataset
│   ├── tourism_with_id.csv         # 437 destinasi wisata Indonesia
│   ├── tourism_rating.csv          # 10.000 data rating pengguna
│   ├── package_tourism.csv         # 100 paket wisata
│   └── user.csv                    # 300 profil wisatawan
├── scripts\
│   └── prepare_data.py             # Mengolah 4 CSV -> web/js/dataset.js
├── benchmark\
│   ├── bst_benchmark.py            # Benchmark empiris Python & generator grafik SVG
│   └── results\                    # Hasil CSV, JSON, dan 3 grafik SVG laporan
├── web\
│   ├── index.html                  # Halaman utama aplikasi web
│   ├── css\styles.css              # Stylesheet responsif & aksesibel
│   └── js\
│       ├── dataset.js              # Data olahan 4 CSV asli (siap offline)
│       ├── bst.js                  # BST + Traversal Iteratif & Rekursif + BST Search
│       ├── benchmark.js            # Engine pengukuran running time adaptif
│       ├── charts.js               # Renderer grafik interaktif Canvas HiDPI + Export PNG
│       ├── tree_viz.js             # Visualizer pohon SVG + animasi langkah
│       └── app.js                  # Controller UI utama
├── server.py                       # Server HTTP lokal ringan (tanpa pip install)
├── LAPORAN_TUGAS_BESAR.md          # Laporan lengkap sesuai 7 komponen wajib PDF
└── README.md                       # Dokumentasi proyek
```

---

## Cara Menjalankan

### 1. Menjalankan Aplikasi Web (Direkomendasikan)
Tidak membutuhkan instalasi paket tambahan (cukup Python 3 bawaan):

```powershell
python server.py
```

Browser akan otomatis membuka `http://127.0.0.1:8080/`.  
*(Aplikasi juga dapat dibuka langsung melalui `web/index.html` di browser tanpa server.)*

### 2. Menjalankan Ulang Benchmark Python & Membuat Grafik Laporan

```powershell
python benchmark\bst_benchmark.py
```

Hasil tabel dan grafik vektor SVG akan tersimpan di `benchmark\results\`.

### 3. Memproses Ulang Dataset CSV (Opsional)

```powershell
python scripts\prepare_data.py
```
