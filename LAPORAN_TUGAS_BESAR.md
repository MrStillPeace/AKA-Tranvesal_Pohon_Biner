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
Dalam sistem rekomendasi pariwisata Indonesia, ribuan penilaian wisatawan (*rating*) terhadap berbagai destinasi wisata terus masuk setiap waktu. Ketika sistem perlu menampilkan destinasi secara terurut berdasarkan *rating*, mencari destinasi dengan *rating* pada rentang tertentu, atau menyalin serta mengagregasi struktur indeks *rating* secara berulang, penyimpanan pada larik (*array*) tak terurut memaksa pemindaian linear berbiaya $O(n)$ pada setiap kueri.

Sebagai solusi, data rating pariwisata disusun ke dalam **Binary Search Tree (BST)** berdasarkan atribut **rating** dengan kunci komposit `(Rating, Record_Id)`:
1. Seluruh entri dengan *rating* lebih kecil berada pada subpohon kiri (*left subtree*), sedangkan *rating* lebih besar berada pada subpohon kanan (*right subtree*).
2. *Tie-breaker* `Record_Id` memastikan seluruh entri dengan nilai `Place_Ratings` identik (skala `1–5`) tetap tersimpan sebagai node unik tanpa menimpa data.
3. Pencarian rentang *rating* dapat memangkas cabang pohon di luar batas pencarian (*BST Pruning*). Pada 437 `Place_Id` unik yang diagregasi rata-rata ratingnya dari `tourism_rating.csv` dalam *Balanced BST* ($h = 9$), pencarian destinasi ber-rating tinggi `3.5 – 5.0` menemukan seluruh **37 destinasi** hanya dengan memeriksa **43 dari 437 node** — menghemat **90,2%** pemeriksaan dibandingkan pemindaian linear.

### 3.2 Dataset yang Digunakan
Penelitian ini menggunakan **satu berkas dataset tunggal** yaitu `data/tourism_rating.csv` dari **Indonesia Tourism Destination Dataset**:

| Atribut / Statistik | Nilai Aktual (`tourism_rating.csv`) |
| :--- | :--- |
| Jumlah baris data | **10.000 baris** (`User_Id`, `Place_Id`, `Place_Ratings`) |
| Jumlah `Place_Id` unik | **437 destinasi wisata** |
| Jumlah `User_Id` unik | **300 wisatawan** |
| Skala `Place_Ratings` | Bilangan bulat **1 – 5** (`★1`: 1.706, `★2`: 2.071, `★3`: 2.096, `★4`: 2.106, `★5`: 2.021) |
| Rentang rata-rata rating per `Place_Id` | **2,00 – 3,97** (122 nilai desimal unik) |

### 3.3 Peran Traversal Pohon Biner (Preorder, Inorder, Postorder)
Setelah data tersusun ke dalam BST berbasis *rating*, operasi **Traversal Pohon Biner** ($O(n)$) digunakan untuk mengunjungi seluruh $n$ node secara sistematis:
- **Inorder Traversal (Left → Root → Right):** Menghasilkan seluruh entri terurut dari *rating* terendah ke tertinggi (atau sebaliknya) tanpa pengurutan tambahan.
- **Preorder Traversal (Root → Left → Right):** Mengunjungi akar terlebih dahulu; berguna untuk serialisasi, *backup*, atau kloning struktur BST.
- **Postorder Traversal (Left → Right → Root):** Memproses anak sebelum induk; berguna untuk agregasi statistik subpohon dari bawah ke atas (*bottom-up*) maupun dealokasi pohon.

Fokus utama tugas besar ini adalah membandingkan efisiensi nyata (*running time*), penggunaan ruang (*stack depth*), dan ketahanan algoritma **Iteratif vs Rekursif** pada skenario **Best Case (Balanced BST)**, **Average Case (Urutan Asli `tourism_rating.csv`)**, dan **Worst Case (Skewed BST)** untuk ukuran masukan $n = 1$ hingga $n = 10.000$.

---

## 4. Deskripsi Algoritma Iteratif dan Rekursif

### 4.1 Struktur File Code::Blocks (`list.h`) — Node BST, Explicit Stack, dan Prototipe
Implementasi bahasa C++ disusun mengikuti struktur modular **Code::Blocks** yang terdiri dari tiga berkas: `list.h`, `list.cpp`, dan `main.cpp`, dengan batasan pustaka standar **hanya `#include <iostream>`** (tanpa STL `<stack>` maupun `<vector>`). Struktur *Explicit Stack* dibangun secara manual berbasis *linked list* di memori *heap*.

```cpp
// File: list.h
#ifndef LIST_H_INCLUDED
#define LIST_H_INCLUDED

#include <iostream>
using namespace std;

struct infotype {
    int rating;
    int recordId;
    int placeId;
};

typedef struct Node *adrNode;
struct Node {
    infotype info;
    adrNode left;
    adrNode right;
};

// Explicit Stack manual berbasis Linked List (memori heap, tanpa <stack>)
typedef struct StackElmt *adrStack;
struct StackElmt {
    adrNode data;
    adrStack next;
};

struct Stack {
    adrStack top;
};

// Primitif BST & Explicit Stack
adrNode createNode(int rating, int recordId, int placeId);
int compareKey(infotype a, infotype b);
void insertBST(adrNode &root, adrNode p);
void visitNode(adrNode p);
void createStack(Stack &S);
bool isEmptyStack(Stack S);
void push(Stack &S, adrNode p);
adrNode pop(Stack &S);
adrNode peek(Stack S);

// Traversal Iteratif & Rekursif
void inorderIterative(adrNode root);
void preorderIterative(adrNode root);
void postorderIterative(adrNode root);
void inorderRecursive(adrNode root);
void preorderRecursive(adrNode root);
void postorderRecursive(adrNode root);

#endif // LIST_H_INCLUDED
```

### 4.2 Algoritma Traversal Iteratif (`list.cpp` — Explicit Stack)
Pendekatan iteratif menggantikan rekursi dengan struktur data **Explicit Stack** manual di memori *heap* (diimplementasikan di `list.cpp` dengan `#include "list.h"`).

```cpp
// File: list.cpp
#include "list.h"

int compareKey(infotype a, infotype b) {
    if (a.rating != b.rating) return a.rating - b.rating;
    return a.recordId - b.recordId;
}

void push(Stack &S, adrNode p) {
    adrStack elm = new StackElmt;
    elm->data = p;
    elm->next = S.top;
    S.top = elm;
}

adrNode pop(Stack &S) {
    if (S.top == NULL) return NULL;
    adrStack elm = S.top;
    adrNode val = elm->data;
    S.top = elm->next;
    delete elm;
    return val;
}

// 1. INORDER ITERATIF — O(n) waktu, O(h) ruang heap
void inorderIterative(adrNode root) {
    Stack S;
    createStack(S);
    adrNode curr = root;
    while (curr != NULL || !isEmptyStack(S)) {
        while (curr != NULL) {
            push(S, curr);
            curr = curr->left;
        }
        curr = pop(S);
        visitNode(curr);
        curr = curr->right;
    }
}

// 2. PREORDER ITERATIF — O(n) waktu, O(h) ruang heap
void preorderIterative(adrNode root) {
    if (root == NULL) return;
    Stack S;
    createStack(S);
    push(S, root);
    while (!isEmptyStack(S)) {
        adrNode curr = pop(S);
        visitNode(curr);
        if (curr->right != NULL) push(S, curr->right);
        if (curr->left  != NULL) push(S, curr->left);
    }
}

// 3. POSTORDER ITERATIF (1-Stack + lastVisited) — O(n) waktu, O(h) ruang heap
void postorderIterative(adrNode root) {
    Stack S;
    createStack(S);
    adrNode curr = root;
    adrNode lastVisited = NULL;
    while (curr != NULL || !isEmptyStack(S)) {
        if (curr != NULL) {
            push(S, curr);
            curr = curr->left;
        } else {
            adrNode topNode = peek(S);
            if (topNode->right != NULL && lastVisited != topNode->right) {
                curr = topNode->right;
            } else {
                visitNode(topNode);
                lastVisited = topNode;
                pop(S);
            }
        }
    }
}
```

#### Analisis Kompleksitas Asimtotik Algoritma Iteratif
- **Kompleksitas Waktu:** Setiap dari $n$ node di-`push` tepat 1 kali dan di-`pop` tepat 1 kali ke dalam *explicit stack* (pada Postorder 1-stack, setiap node di-*peek* paling banyak 2 kali), sehingga:
  $$T_{\text{iter}}(n) = (c_1 + c_2 + c_3)n = \Theta(n) \in O(n)$$
- **Kompleksitas Ruang:** $S_{\text{iter}}(n) = O(h)$ di memori *heap* — yakni $O(\log n)$ pada *Balanced BST* (Best Case) dan $O(n)$ pada *Skewed BST* (Worst Case), **bebas risiko *Call Stack Overflow***.

### 4.3 Algoritma Traversal Rekursif (`list.cpp`) dan Program Utama (`main.cpp`)

```cpp
// Lanjutan list.cpp — Traversal Rekursif (Implicit Call Stack)

// 1. INORDER REKURSIF — T(n) = T(k) + T(n - k - 1) + c = Θ(n)
void inorderRecursive(adrNode root) {
    if (root == NULL) return;
    inorderRecursive(root->left);
    visitNode(root);
    inorderRecursive(root->right);
}

// 2. PREORDER REKURSIF — T(n) = T(k) + T(n - k - 1) + c = Θ(n)
void preorderRecursive(adrNode root) {
    if (root == NULL) return;
    visitNode(root);
    preorderRecursive(root->left);
    preorderRecursive(root->right);
}

// 3. POSTORDER REKURSIF — T(n) = T(k) + T(n - k - 1) + c = Θ(n)
void postorderRecursive(adrNode root) {
    if (root == NULL) return;
    postorderRecursive(root->left);
    postorderRecursive(root->right);
    visitNode(root);
}
```

```cpp
// File: main.cpp
#include "list.h"

int main() {
    adrNode root = NULL;
    insertBST(root, createNode(3, 1, 179));
    insertBST(root, createNode(2, 2, 344));
    insertBST(root, createNode(5, 3, 5));
    insertBST(root, createNode(3, 4, 373));

    cout << "Inorder Iteratif : "; inorderIterative(root); cout << endl;
    cout << "Inorder Rekursif : "; inorderRecursive(root); cout << endl;
    return 0;
}
```

#### Analisis Kompleksitas Asimtotik Algoritma Rekursif
Misalkan pohon berukuran $n$ memiliki $k$ node di subpohon kiri dan $n - k - 1$ node di subpohon kanan ($0 \le k \le n - 1$):
- **Relasi Rekurensi:**
  $$T(0) = c_0, \qquad T(n) = T(k) + T(n - k - 1) + c$$
- **Pembuktian Substitusi:** Dengan hipotesis $T(m) = (c + c_0)m + c_0$:
  $$T(n) = \big[(c + c_0)k + c_0\big] + \big[(c + c_0)(n - k - 1) + c_0\big] + c = (c + c_0)n + c_0 = \Theta(n) \in O(n)$$
  Variabel $k$ saling menghilangkan, sehingga waktu eksekusi asimtotik selalu $\Theta(n)$ terlepas dari bentuk pohon.
- **Kompleksitas Ruang:** $S_{\text{rek}}(n) = O(h)$ *activation frame* pada *call stack*. Pada *Skewed BST* ($h = n$), kebutuhan *call stack* $O(n)$ melampaui batas bawaan runtime (Python default `1.000` frame; Browser V8 ~`8.000–10.000` frame) dan menyebabkan **`RecursionError` / `Stack Overflow`**.

---

## 5. Hasil Pengujian Empiris & Grafik Perbandingan Running Time

Pengujian dijalankan pada 11 ukuran masukan ($n = 1, 10, 20, 50, 100, 200, 437, 1000, 2000, 5000, 10000$) murni menggunakan `data/tourism_rating.csv` pada Python 3.11.3 (`benchmark/bst_benchmark.py`, timer `perf_counter_ns()`) dan diverifikasi pula secara *real-time* pada aplikasi web (`web/index.html`). Seluruh urutan output iteratif dan rekursif terverifikasi **100% identik**.

### 5.1 Skenario Best Case — Balanced BST (Inorder)

| Input Size ($n$) | Tinggi Pohon ($h$) | Iteratif Python (ms) | Rekursif Python (ms) | Rasio R / I | Max Stack (Iter / Rek) |
| ---: | ---: | ---: | ---: | :---: | :---: |
| 1 | 1 | 0,00036 | 0,00081 | 2,23× | 1 / 1 |
| 10 | 4 | 0,00222 | 0,00298 | 1,34× | 3 / 4 |
| 20 | 5 | 0,00369 | 0,00466 | 1,26× | 4 / 5 |
| 50 | 6 | 0,00818 | 0,01006 | 1,23× | 5 / 6 |
| 100 | 7 | 0,02125 | 0,02006 | 0,94× | 6 / 7 |
| 200 | 8 | 0,03438 | 0,03665 | 1,07× | 7 / 8 |
| 437 | 9 | 0,06481 | 0,07222 | 1,11× | 8 / 9 |
| 1.000 | 10 | 0,17182 | 0,17499 | 1,02× | 9 / 10 |
| 2.000 | 11 | 0,27014 | 0,46793 | 1,73× | 10 / 11 |
| 5.000 | 13 | 0,71291 | 0,96940 | 1,36× | 12 / 13 |
| 10.000 | 14 | 1,39213 | 1,87144 | 1,34× | 13 / 14 |

![Grafik Running Time Inorder — Best Case Balanced BST](benchmark/results/grafik_balanced_inorder.svg)

### 5.2 Skenario Average Case — Urutan Asli `tourism_rating.csv` (Inorder)

| Input Size ($n$) | Tinggi Ideal | Tinggi Aktual ($h$) | Iteratif Python (ms) | Rekursif Python (ms) | Rasio R / I | Max Stack (Iter / Rek) | Status Batas Default Python (`1.000`) |
| ---: | ---: | ---: | ---: | ---: | :---: | :---: | :---: |
| 50 | 6 | 17 | 0,00881 | 0,01232 | 1,40× | 3 / 17 | Aman |
| 100 | 7 | 31 | 0,01779 | 0,01872 | 1,05× | 3 / 31 | Aman |
| 200 | 8 | 56 | 0,03669 | 0,04088 | 1,11× | 3 / 56 | Aman |
| 437 | 9 | 122 | 0,08003 | 0,10363 | 1,29× | 3 / 122 | Aman |
| 1.000 | 10 | 270 | 0,22864 | 0,31753 | 1,39× | 3 / 270 | Aman |
| 2.000 | 11 | 500 | 0,32457 | 0,69248 | 2,13× | 3 / 500 | Aman |
| 5.000 | 13 | 1.123 | 1,00899 | 2,03829 | 2,02× | 3 / 1.123 | **OVERFLOW (`RecursionError`)** |
| 10.000 | 14 | 2.109 | 1,78447 | 3,74846 | 2,10× | 3 / 2.109 | **OVERFLOW (`RecursionError`)** |

### 5.3 Skenario Worst Case — Skewed BST (Rating Terurut Menurun 5 → 1, Inorder)

| Input Size ($n$) | Tinggi ($h$) | Iteratif Python (ms) | Rekursif Python (ms)* | Rasio R / I | Max Stack (Iter / Rek) | Status Batas Default Python (`1.000`) |
| ---: | ---: | ---: | ---: | :---: | :---: | :---: |
| 1 | 1 | 0,00034 | 0,00475 | 13,79× | 1 / 1 | Aman |
| 10 | 10 | 0,00173 | 0,00268 | 1,55× | 10 / 10 | Aman |
| 50 | 50 | 0,00717 | 0,00930 | 1,30× | 50 / 50 | Aman |
| 100 | 100 | 0,01948 | 0,02019 | 1,04× | 100 / 100 | Aman |
| 200 | 200 | 0,03264 | 0,05286 | 1,62× | 200 / 200 | Aman |
| 437 | 437 | 0,06468 | 0,17695 | 2,74× | 437 / 437 | Aman |
| 1.000 | 1.000 | 0,15345 | 0,39404 | 2,57× | 1.000 / 1.000 | **OVERFLOW (`RecursionError`)** |
| 2.000 | 2.000 | 0,30761 | 0,85061 | 2,77× | 2.000 / 2.000 | **OVERFLOW (`RecursionError`)** |
| 5.000 | 5.000 | 0,87111 | 2,03889 | 2,34× | 5.000 / 5.000 | **OVERFLOW (`RecursionError`)** |
| 10.000 | 10.000 | 1,73511 | 3,95990 | 2,28× | 10.000 / 10.000 | **OVERFLOW (`RecursionError`)** |

*\*Diukur pada Python setelah `sys.setrecursionlimit(25000)` dinaikkan secara manual agar kurva asimtotik penuh hingga $n = 10.000$ dapat diamati.*

![Grafik Running Time Inorder — Worst Case Skewed BST](benchmark/results/grafik_skewed_inorder.svg)

### 5.4 Perbandingan Tiga Jenis Traversal (Preorder, Inorder, Postorder) pada $n = 10.000$

| Skenario BST | Jenis Traversal | Iteratif Python (ms) | Rekursif Python (ms) | Rasio R / I | Max Stack (Iter / Rek) |
| :--- | :--- | ---: | ---: | :---: | :---: |
| **Balanced ($h = 14$)** | Inorder | 1,3921 | 1,8714 | 1,34× | 13 / 14 |
| **Balanced ($h = 14$)** | Preorder | 1,3226 | 2,3482 | 1,77× | 13 / 14 |
| **Balanced ($h = 14$)** | Postorder | 2,7906 | 2,1575 | 0,77× | 14 / 14 |
| **Skewed ($h = 10.000$)** | Inorder | 1,7351 | 3,9599 | 2,28× | 10.000 / 10.000 |
| **Skewed ($h = 10.000$)** | Preorder | 1,3569 | 4,3319 | 3,19× | 1 / 10.000 |
| **Skewed ($h = 10.000$)** | Postorder | 2,2090 | 4,0028 | 1,81× | 10.000 / 10.000 |

![Grafik Perbandingan Tiga Jenis Traversal — Balanced BST](benchmark/results/grafik_semua_traversal.svg)

---

## 6. Analisis Perbandingan Kedua Algoritma

1. **Konfirmasi Empiris Kelas Kompleksitas Waktu $\Theta(n)$:**
   Pada seluruh grafik, *running time* iteratif maupun rekursif tumbuh secara linier mengikuti kenaikan $n$. Pada *Balanced BST* Inorder, kenaikan $n$ sebesar $10\times$ (dari `1.000` ke `10.000`) meningkatkan waktu iteratif dari `0,17 ms` ke `1,39 ms` dan rekursif dari `0,17 ms` ke `1,87 ms`, sesuai dengan kelas $O(n)$.

2. **Faktor Konstan & Overhead Pemanggilan Fungsi:**
   Meskipun memiliki kelas asimtotik identik ($\Theta(n)$), **algoritma iteratif lebih cepat $1,3\times$ hingga $3,2\times$** pada mayoritas skenario karena menghindari biaya alokasi *activation frame* pada setiap pemanggilan fungsi rekursif.

3. **Nuansa pada Postorder Balanced BST:**
   Pada *Balanced BST* ($h = 14$, $n = 10.000$), Postorder Rekursif (`2,16 ms`) sedikit lebih cepat dibanding Postorder Iteratif 1-stack (`2,79 ms`), karena saat pohon dangkal *overhead* rekursi sangat kecil sementara Postorder Iteratif 1-stack melakukan pengecekan `peek` dan pointer `last_visited` tambahan. Namun pada *Skewed BST* ($h = 10.000$), Postorder Iteratif kembali unggul **1,81× lebih cepat** (`2,21 ms` vs `4,00 ms`) sekaligus bebas *overflow*.

4. **Temuan Penting pada Urutan Asli `tourism_rating.csv` (Average Case):**
   Karena `Place_Ratings` hanya memiliki 5 nilai diskrit (`1, 2, 3, 4, 5`) sedangkan `record_id` naik monoton `1..10.000`, penyisipan langsung sesuai urutan CSV membentuk 5 rantai panjang ke kanan sehingga tinggi pohon melonjak hingga **$h = 1.123$** pada $n = 5.000$ dan **$h = 2.109$** pada $n = 10.000$! Akibatnya:
   - Algoritma **Rekursif** sudah mengalami **`RecursionError`** pada batas default Python (`1.000`) bahkan di skenario **Average Case** ($n \ge 5.000$)!
   - Algoritma **Iteratif** hanya membutuhkan **`max_stack = 3`** untuk Inorder pada $n = 10.000$ dan berjalan **2,10× lebih cepat** (`1,78 ms` vs `3,75 ms`).

5. **Ketahanan Memori pada Skenario Terburuk (Worst Case — Skewed BST):**
   Ketika data dimasukkan terurut (`5 → 1`, $h = n$), algoritma **Rekursif** gagal akibat *Call Stack Overflow* mulai $n = 1.000$ di Python default dan di $n = 10.000$ pada browser JavaScript (V8), sementara **Iteratif** tetap berjalan stabil di semua ukuran dengan kecepatan hingga **3,19× lebih cepat** (Preorder: `1,36 ms` vs `4,33 ms`).

6. **Rekomendasi Pemilihan Algoritma:**
   - **Algoritma Iteratif (Explicit Stack)** adalah pilihan paling tepat dan aman untuk sistem pengolahan data rating pariwisata (`tourism_rating.csv`) yang memiliki banyak nilai rating duplikat dan skala besar.
   - **Algoritma Rekursif** sebaiknya hanya dipakai bila struktur pohon dijamin seimbang otomatis (*AVL Tree* / *Red-Black Tree*) sehingga tinggi pohon selalu $O(\log n)$.

---

## 7. Referensi

1. Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C. (2022). *Introduction to Algorithms* (4th ed.). MIT Press.
2. Levitin, A. (2012). *Introduction to the Design and Analysis of Algorithms* (3rd ed.). Pearson Education.
3. Sedgewick, R., & Wayne, K. (2011). *Algorithms* (4th ed.). Addison-Wesley Professional.
4. Prasetia, A. (2021). *Indonesia Tourism Destination Dataset (`tourism_rating.csv`)*. Kaggle Datasets.
5. Python Software Foundation. (2026). *`sys.getrecursionlimit` & `time.perf_counter_ns` — Python 3.11 Documentation*. https://docs.python.org/3/
6. MDN Web Docs. (2026). *`Performance.now()` — Web APIs*. https://developer.mozilla.org/
