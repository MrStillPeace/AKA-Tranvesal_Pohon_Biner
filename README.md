# Tugas Besar Analisis Kompleksitas Algoritma — Traversal Pohon Biner (BST) Rating Pariwisata Indonesia

Aplikasi web interaktif, program benchmark Python, dan laporan lengkap untuk studi kasus:
> **Traversal Pohon Biner (Preorder / Inorder / Postorder) — $O(n)$**  
> **Pariwisata:** Menyusun data destinasi wisata ke dalam **Binary Search Tree (BST)** berdasarkan *rating* untuk mempercepat pencarian destinasi dengan *rating* tertentu, menggunakan **dataset tunggal `data/tourism_rating.csv`** (10.000 baris: `User_Id`, `Place_Id`, `Place_Ratings`; 437 `Place_Id` unik; 300 `User_Id` unik).

---

## Fitur Utama Aplikasi Web

Memenuhi seluruh **5 Application Requirements** pada Deskripsi Tugas Besar:

1. **Antarmuka Utama Modern & Responsif** — menampilkan ringkasan statistik `tourism_rating.csv` dan 4 tab kerja interaktif.
2. **Pemilihan Algoritma & Skenario** — pengguna dapat memilih **Iteratif**, **Rekursif**, atau **Bandingkan Keduanya**, memilih **Inorder / Preorder / Postorder**, serta memilih skenario **Best Case (Balanced BST)**, **Average Case (Urutan Asli `tourism_rating.csv`)**, dan **Worst Case (Skewed BST)**.
3. **Penentuan Input Size ($n$) Fleksibel** — uji ukuran tunggal ($n = 1 \dots 20.000$) dengan tombol cepat maupun seri multi-ukuran otomatis (`1, 10, 20, 50, 100, 200, 437, 1000, 2500, 5000, 10000`).
4. **Tabel Perbandingan Running Time Iteratif vs Rekursif** — menampilkan tinggi pohon $h$, rata-rata waktu (ms), kedalaman stack ($O(h)$), deteksi *Stack Overflow*, verifikasi kesamaan output, serta tombol **Unduh CSV**.
5. **Visualisasi Grafik Running Time Interaktif** — grafik Canvas HiDPI dengan hover tooltip, toggle **Waktu (ms) vs Kedalaman Stack**, toggle **Skala Linear vs Logaritmik**, garis referensi $O(n)$, serta tombol **Unduh PNG**.
6. **Bonus Fitur Studi Kasus & Presentasi:**
   - **Tab Eksplorasi & Cari Rating BST:** pencarian rentang rata-rata rating pada 437 `Place_Id` unik (diagregasi murni dari `tourism_rating.csv`) dengan *BST Pruning* (memangkas hingga **90,2%** pemeriksaan node) + modal detail distribusi bintang `★1–★5` & sampel rating pengguna.
   - **Tab Visualisasi Pohon & Animasi:** diagram SVG BST dengan animasi langkah-demi-langkah (*Mulai / Jeda / Langkah*) dan tampilan isi **Explicit Stack / Call Stack** secara *real-time*.
   - **Tab Pseudocode & Analisis:** penurunan kompleksitas asimtotik dan pseudocode lengkap.

---

## Struktur Proyek

```text
d:\AKA-Tranvesal_Pohon_Biner\
├── data\
│   └── tourism_rating.csv          # Sumber data tunggal (10.000 baris rating)
├── scripts\
│   └── prepare_data.py             # Mengolah tourism_rating.csv -> web/js/dataset.js
├── benchmark\
│   ├── bst_benchmark.py            # Benchmark empiris Python & generator grafik SVG
│   └── results\                    # Hasil CSV, JSON, dan 3 grafik SVG laporan
├── web\
│   ├── index.html                  # Halaman utama aplikasi web
│   ├── css\styles.css              # Stylesheet responsif & aksesibel
│   └── js\
│       ├── dataset.js              # Data olahan murni dari tourism_rating.csv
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

### 1. Menjalankan Aplikasi Web
```powershell
python server.py
```
Browser akan otomatis membuka `http://127.0.0.1:8080/` (atau buka langsung `web/index.html`).

### 2. Menjalankan Ulang Benchmark Python & Grafik Laporan
```powershell
python benchmark\bst_benchmark.py
```

### 3. Memproses Ulang `tourism_rating.csv` (Opsional)
```powershell
python scripts\prepare_data.py
```
