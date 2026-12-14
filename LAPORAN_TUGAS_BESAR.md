# LAPORAN TUGAS BESAR ANALISIS KOMPLEKSITAS ALGORITMA

## 1. Judul Laporan

**Analisis Perbandingan Efisiensi Algoritma Traversal Pohon Biner (Preorder, Inorder, Postorder) Berbasis Iteratif dan Rekursif pada Binary Search Tree (BST) Rating Destinasi Pariwisata Indonesia**

*Mata Kuliah: Analisis Kompleksitas Algoritma — Semester Ganjil 2026/2027*

---

## 2. Nama Anggota Kelompok

| No | Nama Lengkap | NIM | Kelas | Peran |
| :-: | :--- | :--- | :-: | :--- |
| 1 | `[Isi Nama Anggota 1]` | `[Isi NIM 1]` | `[Kelas]` | Desain Struktur BST & Implementasi Algoritma |
| 2 | `[Isi Nama Anggota 2]` | `[Isi NIM 2]` | `[Kelas]` | Pengembangan Antarmuka Web & Visualisasi Grafik |
| 3 | `[Isi Nama Anggota 3]` | `[Isi NIM 3]` | `[Kelas]` | Pengujian Empiris, Analisis Kompleksitas & Laporan |

*(Silakan sesuaikan tabel nama anggota di atas sebelum pengumpulan ke LMS.)*

---

## 3. Deskripsi Studi Kasus Permasalahan

### 3.1 Latar Belakang Masalah Pariwisata
Sektor pariwisata Indonesia memiliki ratusan hingga ribuan destinasi wisata yang tersebar di berbagai kota besar dengan variasi kategori, harga tiket, dan tingkat kepuasan wisatawan (*rating*). Ketika sebuah sistem rekomendasi atau portal wisata perlu menampilkan daftar destinasi terurut berdasarkan *rating*, menyaring destinasi pada rentang *rating* tertentu (misalnya destinasi unggulan ber-rating `4.7 – 5.0`), atau menyalin serta mengagregasi struktur indeks destinasi secara berulang, penyimpanan data dalam bentuk larik (*array*) tak terurut memaksa pencarian linear berbiaya $O(n)$ untuk setiap kueri.

Untuk menjawab kebutuhan tersebut, data destinasi wisata disusun ke dalam **Binary Search Tree (BST)** berdasarkan atribut **rating**. Dengan struktur BST, setiap node menyimpan kunci komposit `(Rating, Record_Id)` sehingga:
1. Seluruh destinasi dengan *rating* lebih kecil berada pada subpohon kiri (*left subtree*), dan *rating* lebih besar berada pada subpohon kanan (*right subtree*).
2. Kunci komposit dengan *tie-breaker* `Record_Id` memastikan destinasi dengan *rating* identik (misalnya terdapat 98 destinasi ber-rating `4.5` pada dataset) tetap tersimpan unik sebagai node terpisah tanpa menimpa data.
3. Pencarian rentang *rating* dapat memangkas cabang pohon yang berada di luar batas pencarian (*BST Pruning*), mengurangi jumlah node yang diperiksa secara signifikan dibandingkan pemindaian linear. Pada uji 437 destinasi asli dalam *Balanced BST* ($h = 9$), pencarian destinasi unggulan dengan rating `4.7 – 5.0` menemukan seluruh **55 destinasi** hanya dengan memeriksa **63 node** — menghemat **85,6%** pemeriksaan dibandingkan pemindaian linear (437 node).

### 3.2 Dataset yang Digunakan
Penelitian ini menggunakan 4 berkas asli dari **Indonesia Tourism Destination Dataset** yang tersimpan pada direktori `data/`:

| Berkas Dataset | Jumlah Baris | Atribut Utama | Peran dalam Sistem |
| :--- | :---: | :--- | :--- |
| `tourism_with_id.csv` | 437 | `Place_Id`, `Place_Name`, `Category`, `City`, `Price`, `Rating`, `Time_Minutes`, `Lat`, `Long` | Data inti 437 destinasi unik (5 kota: Yogyakarta 126, Bandung 124, Jakarta 84, Semarang 57, Surabaya 46; 6 kategori; rentang rating `3.4 – 5.0`). |
| `tourism_rating.csv` | 10.000 | `User_Id`, `Place_Id`, `Place_Ratings` | Memperkaya jumlah ulasan & rata-rata rating tiap destinasi, serta menyediakan skala data asli hingga $n = 10.000$ node untuk pengujian kompleksitas waktu. |
| `package_tourism.csv` | 100 | `Package`, `City`, `Place_Tourism1..5` | Relasi paket wisata untuk tampilan detail destinasi pada aplikasi web. |
| `user.csv` | 300 | `User_Id`, `Location`, `Age` | Demografi rata-rata usia dan asal wisatawan terbanyak per destinasi. |

### 3.3 Peran Traversal Pohon Biner (Preorder, Inorder, Postorder)
Setelah data destinasi wisata tersusun dalam BST berbasis *rating*, operasi **Traversal Pohon Biner** ($O(n)$) diperlukan untuk mengunjungi seluruh $n$ node secara sistematis:
- **Inorder Traversal (Left → Root → Right):** Menghasilkan seluruh destinasi dalam urutan *rating* menaik (atau terbalik untuk peringkat tertinggi ke terendah) tanpa perlu menjalankan algoritma pengurutan tambahan.
- **Preorder Traversal (Root → Left → Right):** Mengunjungi akar terlebih dahulu sebelum subpohonnya; berguna untuk serialisasi, *backup*, atau menyalin topologi BST indeks destinasi.
- **Postorder Traversal (Left → Right → Root):** Memproses kedua subpohon anak sebelum induknya; berguna untuk agregasi statistik subpohon (*bottom-up*) maupun dealokasi memori pohon.

Permasalahan utama dalam Analisis Kompleksitas Algoritma yang dikaji pada tugas besar ini adalah: **meskipun pendekatan iteratif dan rekursif untuk ketiga traversal tersebut sama-sama memiliki kelas kompleksitas waktu $O(n)$, bagaimana perbandingan efisiensi nyata (*running time*), penggunaan ruang memori (*stack depth*), dan ketahanan kedua pendekatan pada skenario terbaik (*Balanced BST*), rata-rata (*urutan asli dataset*), dan terburuk (*Skewed BST*) hingga $n = 10.000$?**

---

## 4. Deskripsi Algoritma Iteratif dan Rekursif

### 4.1 Struktur Node dan Kunci Komposit BST
Setiap node BST menyimpan `(rating, recordId, data, left, right)` dengan fungsi pembanding deterministik:

```text
function CompareKey(a, b):
    if a.rating ≠ b.rating then
        return a.rating - b.rating
    return a.recordId - b.recordId
```

### 4.2 Algoritma Traversal Iteratif (Explicit Stack)
Pendekatan iteratif menggantikan mekanisme pemanggilan fungsi berulang dengan sebuah struktur data **Explicit Stack** yang dialokasikan di memori *heap*.

#### a. Inorder Iteratif
```text
function InorderIterative(root):
    stack ← []
    result ← []
    curr ← root
    while curr ≠ null or stack is not empty:
        while curr ≠ null:
            stack.push(curr)
            curr ← curr.left
        curr ← stack.pop()
        result.push(curr.data)
        curr ← curr.right
    return result
```

#### b. Preorder Iteratif
```text
function PreorderIterative(root):
    if root = null then return []
    stack ← [root]
    result ← []
    while stack is not empty:
        curr ← stack.pop()
        result.push(curr.data)
        if curr.right ≠ null then stack.push(curr.right)
        if curr.left  ≠ null then stack.push(curr.left)
    return result
```

#### c. Postorder Iteratif (Single Stack + Pointer `lastVisited`)
```text
function PostorderIterative(root):
    stack ← []
    result ← []
    curr ← root
    lastVisited ← null
    while curr ≠ null or stack is not empty:
        if curr ≠ null:
            stack.push(curr)
            curr ← curr.left
        else:
            peek ← stack.top()
            if peek.right ≠ null and lastVisited ≠ peek.right:
                curr ← peek.right
            else:
                result.push(peek.data)
                lastVisited ← stack.pop()
    return result
```

#### Analisis Kompleksitas Asimtotik Algoritma Iteratif
- **Operasi Dasar:** Operasi `push`, `pop`, pengecekan pointer, dan kunjungan node (`result.push`).
- **Kompleksitas Waktu:** Pada Inorder, Preorder, maupun Postorder iteratif, setiap node dari $n$ node dimasukkan ke *stack* tepat **1 kali** dan dikeluarkan tepat **1 kali** (pada Postorder 1-stack, setiap node di-*peek* paling banyak 2 kali). Total operasi dasar adalah:
  $$T_{\text{iter}}(n) = c_1 \cdot n + c_2 \cdot n + c_3 \cdot n = (c_1 + c_2 + c_3)n = \Theta(n) \in O(n)$$
- **Kompleksitas Ruang:** Menyimpan simpul aktif sepanjang lintasan dari akar ke daun terdalam pada *heap stack*, yakni $S_{\text{iter}}(n) = O(h)$:
  - *Best Case (Balanced BST):* $h = \lfloor \log_2 n \rfloor + 1 \implies S_{\text{iter}}(n) = O(\log n)$.
  - *Worst Case (Skewed BST):* $h = n \implies S_{\text{iter}}(n) = O(n)$ di memori *heap* (aman dari batas *call stack*).

---

### 4.3 Algoritma Traversal Rekursif (Implicit Call Stack)
Pendekatan rekursif mengikuti definisi induktif pohon biner secara langsung, di mana status penelusuran disimpan secara implisit pada **Call Stack** sistem operasi / runtime.

```text
function InorderRecursive(node, result):
    if node = null then return
    InorderRecursive(node.left, result)
    result.push(node.data)
    InorderRecursive(node.right, result)

function PreorderRecursive(node, result):
    if node = null then return
    result.push(node.data)
    PreorderRecursive(node.left, result)
    PreorderRecursive(node.right, result)

function PostorderRecursive(node, result):
    if node = null then return
    PostorderRecursive(node.left, result)
    PostorderRecursive(node.right, result)
    result.push(node.data)
```

#### Analisis Kompleksitas Asimtotik Algoritma Rekursif
Misalkan pohon memiliki $n$ node, dengan $k$ node pada subpohon kiri dan $n - k - 1$ node pada subpohon kanan ($0 \le k \le n - 1$).
- **Relasi Rekurensi:**
  $$T(0) = c_0$$
  $$T(n) = T(k) + T(n - k - 1) + c \quad \text{untuk } n \ge 1$$
- **Pembuktian dengan Metode Substitusi:**
  Hipotesis: $T(m) = (c + c_0)m + c_0$ untuk semua $m \ge 0$.
  - *Basis ($m = 0$):* $T(0) = (c + c_0)(0) + c_0 = c_0$ (terbukti).
  - *Langkah Induksi:*
    $$T(n) = \big[(c + c_0)k + c_0\big] + \big[(c + c_0)(n - k - 1) + c_0\big] + c$$
    $$T(n) = (c + c_0)(n - 1) + 2c_0 + c = (c + c_0)n - c - c_0 + 2c_0 + c$$
    $$T(n) = (c + c_0)n + c_0 = \Theta(n) \in O(n)$$
  Perhatikan bahwa variabel $k$ saling menghilangkan, sehingga **kompleksitas waktu asimtotik traversal rekursif selalu $\Theta(n)$ baik pada *Balanced BST* ($k \approx n/2$) maupun *Skewed BST* ($k = n - 1$ atau $k = 0$)**.
- **Kompleksitas Ruang:** Membutuhkan $h$ *activation frame* bersamaan di *call stack*, yakni $S_{\text{rek}}(n) = O(h)$:
  - *Best Case (Balanced BST):* $O(\log n)$ frame.
  - *Worst Case (Skewed BST):* $O(n)$ frame pada *call stack* yang memiliki kapasitas terbatas (di Python default `1.000` frame; di engine V8 Browser ~`8.000 – 10.000` frame), sehingga berisiko tinggi menimbulkan **`RecursionError` / `Stack Overflow`**.

---

## 5. Hasil Pengujian Empiris & Grafik Perbandingan Running Time

Pengujian dilakukan pada 11 ukuran masukan $n \in \{1, 10, 20, 50, 100, 200, 437, 1000, 2000, 5000, 10000\}$ dengan 3 skenario struktur BST (*Best Case — Balanced*, *Average Case — Urutan Dataset Asli*, dan *Worst Case — Skewed*) menggunakan dua lingkungan uji:
1. **Python 3.11.3** (`benchmark/bst_benchmark.py`) dengan timer nanodetik `time.perf_counter_ns()` dan rata-rata pengulangan adaptif (batas rekursi sementara dinaikkan ke `25.000` agar kurva penuh hingga $n = 10.000$ tetap dapat diamati sambil menandai titik batas *default* `1.000`).
2. **Aplikasi Web Interaktif (JavaScript / Chromium V8)** (`web/index.html`) menggunakan `performance.now()` dengan pengulangan adaptif dan *JIT warm-up*.

Seluruh hasil urutan output antara Iteratif dan Rekursif diverifikasi **100% identik** di semua kasus yang berhasil dieksekusi.

### 5.1 Tabel Hasil — Skenario Best Case (Balanced BST, Inorder)

| Input Size ($n$) | Tinggi Pohon ($h$) | Iteratif Python (ms) | Rekursif Python (ms) | Rasio R / I | Max Stack (Iter / Rek) |
| ---: | ---: | ---: | ---: | :---: | :---: |
| 1 | 1 | 0,00124 | 0,00282 | 2,27× | 1 / 1 |
| 10 | 4 | 0,00839 | 0,00869 | 1,04× | 3 / 4 |
| 20 | 5 | 0,00881 | 0,01591 | 1,80× | 4 / 5 |
| 50 | 6 | 0,03076 | 0,03853 | 1,25× | 5 / 6 |
| 100 | 7 | 0,04962 | 0,07571 | 1,53× | 6 / 7 |
| 200 | 8 | 0,10483 | 0,13406 | 1,28× | 7 / 8 |
| 437 | 9 | 0,21679 | 0,15007 | 0,69× | 8 / 9 |
| 1.000 | 10 | 0,45999 | 0,61469 | 1,34× | 9 / 10 |
| 2.000 | 11 | 1,16451 | 1,43903 | 1,24× | 10 / 11 |
| 5.000 | 13 | 2,80616 | 3,69935 | 1,32× | 12 / 13 |
| 10.000 | 14 | 6,47683 | 7,88157 | 1,22× | 13 / 14 |

> **Verifikasi pada Aplikasi Web (V8 JS, Balanced Inorder, $n = 10.000$, $h = 14$):** Iteratif selesai dalam **0,2660 ms**, Rekursif **0,6909 ms** (Iteratif **2,60× lebih cepat**, kedalaman stack `13 / 14`).

![Grafik Running Time Inorder — Best Case Balanced BST](benchmark/results/grafik_balanced_inorder.svg)

### 5.2 Tabel Hasil — Skenario Average Case (Urutan Asli Dataset Pariwisata, Inorder)

| Input Size ($n$) | Tinggi Ideal ($\lfloor\log_2 n\rfloor+1$) | Tinggi Aktual ($h$) | Iteratif Python (ms) | Rekursif Python (ms) | Rasio R / I | Max Stack (Iter / Rek) |
| ---: | ---: | ---: | ---: | ---: | :---: | :---: |
| 50 | 6 | 15 | 0,02705 | 0,03324 | 1,23× | 5 / 15 |
| 100 | 7 | 29 | 0,05042 | 0,07684 | 1,52× | 5 / 29 |
| 437 | 9 | 101 | 0,23907 | 0,40845 | 1,71× | 6 / 101 |
| 1.000 | 10 | 136 | 0,74823 | 0,99110 | 1,33× | 8 / 136 |
| 2.000 | 11 | 177 | 1,14653 | 1,99163 | 1,74× | 9 / 177 |
| 5.000 | 13 | 319 | 2,09308 | 4,39942 | 2,10× | 10 / 319 |
| 10.000 | 14 | 553 | 3,78210 | 8,21127 | 2,17× | 11 / 553 |

### 5.3 Tabel Hasil — Skenario Worst Case (Skewed BST, Rating Terurut Menurun 5.0 → 3.4)

| Input Size ($n$) | Tinggi ($h$) | Iteratif Python (ms) | Rekursif Python (ms)* | Rasio R / I | Status Batas Default Python (`1.000`) | Status Browser JS (V8) |
| ---: | ---: | ---: | ---: | :---: | :---: | :--- |
| 1 | 1 | 0,00138 | 0,01563 | 11,34× | Aman | Aman |
| 10 | 10 | 0,00821 | 0,00895 | 1,09× | Aman | Aman |
| 50 | 50 | 0,01452 | 0,02510 | 1,73× | Aman | Aman |
| 100 | 100 | 0,04476 | 0,03909 | 0,87× | Aman | Aman |
| 200 | 200 | 0,10409 | 0,14841 | 1,43× | Aman | Aman |
| 437 | 437 | 0,19115 | 0,51438 | 2,69× | Aman | Aman |
| 1.000 | 1.000 | 0,44046 | 1,10397 | 2,51× | **OVERFLOW (`RecursionError`)** | Aman |
| 2.000 | 2.000 | 1,03769 | 1,75095 | 1,69× | **OVERFLOW (`RecursionError`)** | Aman |
| 5.000 | 5.000 | 2,44978 | 5,17223 | 2,11× | **OVERFLOW (`RecursionError`)** | Iter `0,0913 ms` vs Rek `0,2029 ms` (2,22×) |
| 10.000 | 10.000 | 5,22641 | 10,74644 | 2,06× | **OVERFLOW (`RecursionError`)** | Iter `0,1512 ms` vs **Rek `Stack Overflow!`** |

*\*Diukur pada Python setelah `sys.setrecursionlimit(25000)` dinaikkan secara manual agar kurva asimtotik tetap dapat divisualisasikan.*

![Grafik Running Time Inorder — Worst Case Skewed BST](benchmark/results/grafik_skewed_inorder.svg)

### 5.4 Perbandingan Tiga Jenis Traversal (Preorder, Inorder, Postorder) pada $n = 10.000$

| Skenario BST | Jenis Traversal | Iteratif Python (ms) | Rekursif Python (ms) | Rasio R / I | Max Stack (Iter / Rek) |
| :--- | :--- | ---: | ---: | :---: | :---: |
| **Balanced ($h = 14$)** | Inorder | 6,47683 | 7,88157 | 1,22× | 13 / 14 |
| **Balanced ($h = 14$)** | Preorder | 7,55154 | 7,36343 | 0,98× | 13 / 14 |
| **Balanced ($h = 14$)** | Postorder | 7,54930 | 6,73806 | 0,89× | 14 / 14 |
| **Skewed ($h = 10.000$)** | Inorder | 5,22641 | 10,74644 | 2,06× | 10.000 / 10.000 |
| **Skewed ($h = 10.000$)** | Preorder | 5,34854 | 15,03309 | 2,81× | 1 / 10.000 |
| **Skewed ($h = 10.000$)** | Postorder | 6,67650 | 14,66270 | 2,20× | 10.000 / 10.000 |

![Grafik Perbandingan Tiga Jenis Traversal — Balanced BST](benchmark/results/grafik_semua_traversal.svg)

---

## 6. Analisis Perbandingan Kedua Algoritma

Berdasarkan pembuktian matematis dan data eksperimen pada Section 5, diperoleh enam temuan analitis utama:

1. **Kesamaan Kelas Kompleksitas Waktu ($\Theta(n)$) Terbukti Secara Empiris**
   Pada ketiga grafik, kurva *running time* baik untuk algoritma iteratif maupun rekursif naik secara **linier** sebanding dengan bertambahnya ukuran input $n$. Sebagai contoh pada *Balanced BST* Inorder, ketika $n$ meningkat $10\times$ dari `1.000` menjadi `10.000`, waktu eksekusi iteratif meningkat dari `0,46 ms` ke `6,48 ms` dan rekursif dari `0,61 ms` ke `7,88 ms`, konsisten dengan kelas asimtotik $O(n)$.

2. **Pengaruh Overhead Pemanggilan Fungsi (*Activation Frame*) terhadap Faktor Konstan**
   Meskipun berada pada kelas asimtotik yang sama ($\Theta(n)$), secara praktik **algoritma iteratif lebih cepat $1,2\times$ hingga $2,8\times$** pada hampir seluruh pengujian (khususnya Inorder dan Preorder). Hal ini disebabkan setiap panggilan rekursif harus mengalokasikan *stack frame* baru (menyimpan *return address*, parameter, dan variabel lokal), sedangkan pendekatan iteratif hanya melakukan operasi `push`/`pop` ringan pada larik *heap* dalam satu perulangan `while`.

3. **Nuansa Menarik pada Postorder Balanced BST**
   Pada skenario *Balanced BST* Python ($n = 10.000$), Postorder Rekursif (`6,74 ms`) sedikit lebih cepat (~11%) dibanding Postorder Iteratif 1-stack (`7,55 ms`). Alasannya logis: ketika pohon dangkal ($h = 14$), biaya *overhead* rekursi kecil, sedangkan Postorder Iteratif 1-stack membutuhkan langkah tambahan `peek` serta pengecekan kondisi `last_visited != peek.right` untuk membedakan apakah cabang kanan sudah dikunjungi. Namun begitu pohon menjadi miring (*Skewed BST*, $h = 10.000$), Postorder Iteratif kembali jauh lebih unggul (`6,68 ms` vs `14,66 ms`, **2,20× lebih cepat**) sekaligus aman dari *overflow*.

4. **Temuan Spesifik Studi Kasus: Ketidakseimbangan Alami Dataset Pariwisata Indonesia**
   Pada skenario *Average Case* (urutan asli dataset CSV), tinggi BST untuk 437 destinasi mencapai **$h = 101$** (jauh di atas tinggi ideal $h = 9$), dan untuk 10.000 entri mencapai **$h = 553$** (hampir $40\times$ tinggi ideal $h = 14$). Penyebabnya adalah distribusi *rating* pariwisata yang sangat terkonsentrasi di rentang `4.3 – 4.6` dengan `Place_Id` yang naik secara berurutan, sehingga membentuk rantai panjang ke kanan pada *rating* yang sama. Temuan ini membuktikan bahwa pada data pariwisata nyata, asumsi pohon selalu seimbang tidak berlaku tanpa mekanisme *self-balancing* (AVL / Red-Black Tree).

5. **Perbedaan Kritis Ketahanan Memori pada Skenario Terburuk (*Worst Case — Skewed BST*)**
   Jika sistem memuat data destinasi yang sudah terurut berdasarkan *rating* (misalnya halaman "Top Rated Destinations" dari `5.0 → 3.4`), BST standar terdegradasi menjadi *linked list* dengan tinggi $h = n$:
   - **Algoritma Rekursif** gagal fatal dengan **`RecursionError`** pada Python mulai $n = 1.000$ (batas default) dan **`RangeError: Maximum call stack size exceeded`** pada browser JavaScript (V8) di $n = 10.000$.
   - **Algoritma Iteratif** memanfaatkan memori *heap* sehingga tetap berjalan cepat dan stabil di $n = 10.000$ baik di Python (`5,23 ms`) maupun di browser (`0,1512 ms`) tanpa galat apa pun. Bahkan untuk Preorder Iteratif pada pohon miring ke kiri, ukuran maksimum *explicit stack* hanya **1 node** ($O(1)$) dibanding **10.000 frame** pada Rekursif!

6. **Kesimpulan dan Rekomendasi Pemilihan Algoritma**
   - **Gunakan Algoritma Iteratif (Explicit Stack)** sebagai pilihan utama pada aplikasi produksi dan sistem informasi pariwisata berskala besar atau dinamis, karena lebih cepat secara konstan, hemat *call stack*, dan kebal terhadap *Stack Overflow* pada kondisi *Worst Case*.
   - **Gunakan Algoritma Rekursif** hanya jika keterbacaan kode menjadi prioritas utama **dan** tinggi pohon dijamin tetap logaritmik ($O(\log n)$) menggunakan struktur pohon seimbang otomatis seperti **AVL Tree** atau **Red-Black Tree**.

---

## 7. Referensi

1. Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C. (2022). *Introduction to Algorithms* (4th ed.). MIT Press.
2. Levitin, A. (2012). *Introduction to the Design and Analysis of Algorithms* (3rd ed.). Pearson Education.
3. Sedgewick, R., & Wayne, K. (2011). *Algorithms* (4th ed.). Addison-Wesley Professional.
4. Prasetia, A. (2021). *Indonesia Tourism Destination Dataset* (`tourism_with_id.csv`, `tourism_rating.csv`, `package_tourism.csv`, `user.csv`). Kaggle Datasets.
5. Python Software Foundation. (2026). *`sys.getrecursionlimit` & `time.perf_counter_ns` — Python 3.11 Documentation*. https://docs.python.org/3/
6. MDN Web Docs. (2026). *`Performance.now()` — Web APIs*. https://developer.mozilla.org/
