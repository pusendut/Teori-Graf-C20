# Praktikum Teori Graf - C kelompok C20

Repository ini berisi implementasi program Python untuk dua permasalahan Teori Graf, yaitu **Largest Monotonically Increasing Subsequence** dan **The Knight's Tour Problem**.

## Anggota Kelompok C20
- Azhar Abiyu Rasendriya Harun - 5025211177

## Tujuan Praktikum
1. Memodelkan permasalahan pencarian *Largest Monotonically Increasing Subsequence* menggunakan struktur **Rooted Tree** serta membandingkannya dengan pendekatan *Dynamic Programming* dan *Patience Sorting*.
2. Mengimplementasikan algoritma traversal graf (**Warnsdorff's Heuristic + Backtracking**) untuk menyelesaikan *The Knight's Tour Problem* dalam bentuk **Open Tour** (*Hamiltonian Path*) dan **Closed Tour** (*Hamiltonian Cycle*) pada papan catur `8 × 8`.

---

## Struktur Repository

```text
.
├── images/
│   ├── hasil-lmis.png                # Screenshot hasil eksekusi Praktikum 1
│   └── hasil-knights-tour.png        # Screenshot hasil eksekusi Praktikum 2
├── praktikum-1-lmis/
│   └── lmis.py                       # Praktikum 1: Largest Monotonically Increasing Subsequence
├── praktikum-2-knights-tour/
│   └── knights_tour.py               # Praktikum 2: The Knight's Tour (Open & Closed Tour + GUI & SVG)
├── TG PRAKTIKUM.pdf                  # Slide materi & soal praktikum
└── README.md                         # Dokumentasi ini
```

---

## Praktikum 1: Largest Monotonically Increasing Subsequence

> **Referensi Slide:** Halaman 3 & Halaman 17 (*Tugas Praktikum - 1*)

### 1. Deskripsi Masalah
Diberikan sebuah urutan bilangan `A = [a₀, a₁, …, aₙ₋₁]`, dicari **subsequence** (tidak harus bersebelahan, tetapi mempertahankan urutan indeks) yang **monotonik menaik** (`aᵢ₁ < aᵢ₂ < … < aᵢₖ` dengan `i₁ < i₂ < … < iₖ`) dengan panjang `k` sebesar mungkin.

### 2. Pemodelan dengan Tree (Teori Graph)
Sesuai Slide Halaman 3, permasalahan ini dimodelkan sebagai sebuah **Rooted Tree**:
- **Root** (level 0) merupakan simpul awal kosong.
- Anak dari root (level 1) adalah seluruh elemen pada urutan input.
- Untuk setiap simpul `(aᵢ, i)`, anak-anaknya adalah seluruh elemen `(aⱼ, j)` dengan `j > i` dan `aⱼ > aᵢ` (atau `aⱼ ≥ aᵢ` untuk mode *non-decreasing*).
- Setiap **path dari root ke sebarang simpul (root-to-node)** merepresentasikan satu *monotonically increasing subsequence* yang valid, sedangkan setiap **path dari root ke leaf (root-to-leaf)** merepresentasikan *subsequence* maksimal yang sudah tidak dapat diperpanjang lagi.
- **Largest Monotonically Increasing Subsequence** adalah path terpanjang (kedalaman / level maksimum) pada tree tersebut.
- Memenuhi **Teorema 2-2**: untuk sebuah tree dengan `v` vertex, jumlah edge selalu `e = v - 1`.
  - **Contoh pembuktian pada tree input `4, 1, 13, 7, 0, 2, 8, 11, 3`:** Tree yang terbentuk memiliki `v = 49` vertex (1 virtual `(ROOT)` + 48 simpul elemen). Karena setiap vertex selain `(ROOT)` memiliki tepat 1 edge menuju *parent*-nya, maka jumlah edge adalah `e = 49 - 1 = 48`, sehingga terbukti `e = v - 1`.

### 3. Contoh Kasus dari Slide Halaman 3
Untuk input:
```text
4, 1, 13, 7, 0, 2, 8, 11, 3
```
Hasil yang ditemukan oleh program:
- **Panjang maksimum:** `4`
- **Semua solusi Largest Monotonically Increasing Subsequence (4 solusi):**
  1. `4 → 7 → 8 → 11`
  2. `1 → 7 → 8 → 11`
  3. `1 → 2 → 8 → 11`
  4. `0 → 2 → 8 → 11`

```mermaid
flowchart TD
    R((Root)) --> N4((4))
    R --> N1((1))
    R --> N13((13))
    R --> N7((7))
    R --> N0((0))
    R --> N2((2))
    R --> N8((8))
    R --> N11((11))
    R --> N3((3))

    N4 --> N4_7((7)) --> N4_7_8((8)) --> N4_7_8_11((11))
    N1 --> N1_7((7)) --> N1_7_8((8)) --> N1_7_8_11((11))
    N1 --> N1_2((2)) --> N1_2_8((8)) --> N1_2_8_11((11))
    N0 --> N0_2((2)) --> N0_2_8((8)) --> N0_2_8_11((11))
```
*(Diagram di atas menyoroti 4 jalur Largest Monotonically Increasing Subsequence terpanjang dari keseluruhan tree.)*

### 4. Perbandingan Algoritma, Tabel DP, dan Pseudocode
| Algoritma | Kompleksitas Waktu | Kelebihan |
| :--- | :---: | :--- |
| **Tree DFS (Slide Hal. 3)** | `O(2ⁿ)` terburuk | Memvisualisasikan seluruh kemungkinan subsequence secara intuitif sebagai Tree |
| **Dynamic Programming** | `O(n²)` | Cepat, stabil, dan dapat merekonstruksi semua solusi beserta tabel `DP[i]` |
| **Patience Sorting + Binary Search** | `O(n log n)` | Paling optimal untuk urutan data berukuran sangat besar |

**Contoh Tabel Dynamic Programming (`4, 1, 13, 7, 0, 2, 8, 11, 3`):**

| Indeks `i` | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| Nilai `a[i]` | 4 | 1 | 13 | 7 | 0 | 2 | 8 | 11 | 3 |
| `DP[i]` | 1 | 1 | 2 | 2 | 1 | 2 | 3 | **4** | 3 |
| `parent[i]` | `[]` | `[]` | `[0, 1]` | `[0, 1]` | `[]` | `[1, 4]` | `[3, 5]` | `[6]` | `[5]` |

**Proses Memperoleh Panjang Maksimum & Rekonstruksi Solusi:**
1. Nilai `DP[i]` menyatakan panjang *subsequence* menaik terpanjang yang berakhir pada indeks `i`, dihitung dengan `DP[i] = 1 + max(DP[j])` untuk semua `j < i` dengan `a[j] < a[i]` (dan menyimpan semua indeks `j` yang menghasilkan nilai maksimum ke `parent[i]`).
2. Panjang maksimum diperoleh dari `max(DP) = 4`, yang tercapai pada indeks `i = 7` (`a[7] = 11`).
3. Rekonstruksi seluruh solusi dilakukan dengan *backtracking* dari setiap indeks `i` yang memiliki `DP[i] == max(DP)` mengikuti daftar `parent[i]` hingga `parent` kosong, lalu membalik urutan elemennya:
   - `7 (11) ← 6 (8) ← 3 (7) ← 0 (4)` ⇒ `4 → 7 → 8 → 11`
   - `7 (11) ← 6 (8) ← 3 (7) ← 1 (1)` ⇒ `1 → 7 → 8 → 11`
   - `7 (11) ← 6 (8) ← 5 (2) ← 1 (1)` ⇒ `1 → 2 → 8 → 11`
   - `7 (11) ← 6 (8) ← 5 (2) ← 4 (0)` ⇒ `0 → 2 → 8 → 11`

**Pseudocode Ringkas (Tree DFS & Dynamic Programming):**
```text
# Pendekatan 1: Tree DFS
procedure BUILD_TREE(parent):
    for j from parent.index + 1 to n - 1:
        if parent is ROOT or seq[j] > parent.value:
            if node_count >= max_nodes: return
            child ← Node(seq[j], j)
            parent.children.append(child)
            BUILD_TREE(child)

# Pendekatan 2: Dynamic Programming
for i from 0 to n - 1:
    DP[i] ← 1; parent[i] ← []
    for j from 0 to i - 1:
        if seq[j] < seq[i]:
            if DP[j] + 1 > DP[i]:
                DP[i] ← DP[j] + 1; parent[i] ← [j]
            else if DP[j] + 1 == DP[i]:
                parent[i].append(j)
max_len ← max(DP)
# Rekonstruksi semua jalur dengan backtracking dari indeks i dengan DP[i] == max_len
```

> **Catatan Batasan Implementasi:** Pada `lmis.py`, pembangunan tree dibatasi oleh `max_nodes=1500` (`build_lmis_tree`) dan rekonstruksi jalur DP dibatasi oleh `max_paths=200` (`lmis_dp`). Pembatasan ini diterapkan agar program tetap responsif dan tidak kehabisan memori pada urutan input berukuran besar yang memiliki jumlah cabang eksponensial; sehingga pada input sangat besar, sebagian cabang tree atau jumlah solusi yang ditampilkan dapat terpotong sementara panjang maksimum tetap akurat.

### 5. Fitur Program (`praktikum-1-lmis/lmis.py`)
- Pilihan contoh default dari slide, input urutan bebas, atau generator acak.
- Mendukung mode **Strictly Increasing (`<`)** dan **Non-Decreasing (`<=`)**.
- Menampilkan hasil lengkap di terminal (semua solusi Largest Monotonically Increasing Subsequence beserta **ASCII Tree**).
- Jendela **GUI Visualisasi Tree (`tkinter`)** dengan penyorotan warna hijau pada seluruh jalur terpanjang dan tombol **Export SVG**.

### 6. Hasil Eksekusi & Penjelasan
Berikut hasil eksekusi program `python praktikum-1-lmis/lmis.py` untuk contoh urutan bilangan dari Slide Halaman 3 (`4, 1, 13, 7, 0, 2, 8, 11, 3`):

![Hasil Eksekusi Largest Monotonically Increasing Subsequence](images/hasil-lmis.png)

**Penjelasan Hasil:**
- **Urutan Input:** `4, 1, 13, 7, 0, 2, 8, 11, 3` (9 bilangan).
- **Panjang Maksimum:** `4` — artinya *subsequence* menaik terpanjang yang bisa dibentuk memiliki 4 elemen (kedalaman maksimum tree dari `(ROOT)` ke *leaf* adalah 4).
- **4 Solusi Largest Monotonically Increasing Subsequence Terpanjang:**
  1. `4 -> 7 -> 8 -> 11`
  2. `1 -> 7 -> 8 -> 11`
  3. `1 -> 2 -> 8 -> 11`
  4. `0 -> 2 -> 8 -> 11`
- **Cara Membaca Visualisasi Tree:**
  - `(ROOT)` bercabang ke setiap elemen input sebagai titik awal *subsequence*.
  - Setiap simpul hanya bercabang ke bilangan yang berada **di sebelah kanannya** pada input dan bernilai **lebih besar** (*strictly increasing*). Contoh: dari `13` tidak ada cabang lagi karena tidak ada bilangan setelah `13` yang lebih besar darinya.
  - Simpul bertanda **`*`** menandai jalur yang menghasilkan panjang maksimum (`4`), yaitu tepat 4 cabang yang berakhir pada `11 *` di level ke-4.

### 7. Kesimpulan Praktikum 1
Pemodelan *Rooted Tree* mempermudah pemahaman seluruh kemungkinan *monotonically increasing subsequence* secara visual dan memenuhi Teorema 2-2 (`e = v - 1`), sementara pendekatan *Dynamic Programming* (`O(n²)`) dan *Patience Sorting* (`O(n log n)`) memberikan solusi yang jauh lebih efisien untuk input berukuran besar dengan hasil panjang maksimum yang konsisten.

---

## Praktikum 2: The Knight's Tour Problem

> **Referensi Slide:** Halaman 25 & Halaman 26 (*Tugas Praktikum – The Knight's Tour*)

### 1. Deskripsi Masalah
Sebuah bidak kuda (*knight*) diletakkan pada **sebarang kotak** papan catur berukuran `8 × 8` (64 kotak), lalu bergerak sesuai aturan langkah kuda (bentuk huruf **L**: `(±2, ±1)` atau `(±1, ±2)`) untuk mengunjungi **seluruh kotak tepat satu kali**, dengan menunjukkan rute perjalanan seperti diagram kanan bawah pada Slide Halaman 25.

Terdapat dua kondisi yang diminta:
- **a. Open Tour (Hamiltonian Path):** Kuda mengunjungi seluruh 64 kotak tepat satu kali dan boleh berhenti di sebarang kotak. Pada *Knight's Graph* (64 vertex), lintasan ini merupakan **Hamiltonian Path** yang terdiri dari **63 perpindahan (63 edge)**.
- **b. Closed Tour (Hamiltonian Cycle):** Kuda mengunjungi seluruh 64 kotak tepat satu kali dan berakhir pada **attacking square** dari kotak awal sehingga dapat kembali ke kotak awal. Lintasan ini merupakan **Hamiltonian Cycle** yang terdiri dari **64 edge** (63 perpindahan antar kotak + 1 edge penutup dari kotak ke-64 kembali ke kotak ke-1).

### 2. Algoritma: Warnsdorff's Heuristic + Backtracking
Program menggabungkan:
1. **Warnsdorff's Rule (Heuristic):** Pada setiap langkah, kuda memprioritaskan kotak tujuan yang belum dikunjungi yang memiliki jumlah langkah lanjutan (*onward degree*) **paling sedikit**.
2. **Tie-Breaking & Pruning:**
   - Memprioritaskan kotak yang lebih dekat ke tepi/sudut papan saat *onward degree* sama.
   - Pruning *dead-end* (menghindari kotak berderajat 0 sebelum langkah terakhir).
   - Khusus **Closed Tour**, memastikan selalu tersisa minimal satu tetangga kotak awal yang belum dikunjungi sebelum langkah ke-`N²`.
3. **Bounded Backtracking:** Mencoba strategi *tie-breaker* alternatif secara otomatis sehingga solusi Open maupun Closed Tour ditemukan dalam hitungan **milidetik** dari **semua 64 kotak awal** pada papan `8 × 8`.

**Pseudocode Ringkas:**
```text
function DFS(r, c, step):
    if step == N * N:
        return (not closed) or IS_ATTACKING(r, c, start_r, start_c)
    if closed and step < N * N - 1 and not HAS_UNVISITED_START_NEIGHBOR():
        return False

    candidates ← semua (nr, nc) valid & belum dikunjungi dari (r, c)
    hapus kandidat dengan onward_degree(nr, nc) == 0 jika step < N * N - 1
    urutkan candidates berdasarkan (onward_degree terkecil, tie_breaker)

    for (nr, nc) in candidates:
        tandai board[nr][nc] ← step; path.append((nr, nc))
        if DFS(nr, nc, step + 1): return True
        hapus tanda board[nr][nc]; path.pop(); backtracks += 1
        if backtracks >= max_backtracks: return False
    return False
```

**Analisis Kompleksitas:**
- Dengan **Warnsdorff's Heuristic**, pada papan standar `8 × 8` jalur umumnya ditemukan tanpa atau dengan sangat sedikit *backtrack*, sehingga waktu eksekusi praktisnya mendekati **`O(N²)`** (linear terhadap jumlah kotak papan).
- Namun secara teoretis, pada **kasus terburuk (*worst-case*)**, pencarian *backtracking* memiliki kompleksitas **eksponensial `O(8^(N²))`** karena setiap kotak memiliki hingga 8 kemungkinan langkah kuda. Pada implementasi, pertumbuhan eksponensial ini dibatasi oleh `max_backtracks=150000` per strategi *tie-breaking*.

> **Catatan Teori (Teorema Schwenk, 1991):** Pada papan persegi panjang `m × n` (`m ≤ n`), *Closed Knight's Tour* ada jika dan hanya jika tidak satu pun kondisi berikut terpenuhi: (1) `m` dan `n` keduanya ganjil (karena *Knight's Graph* bersifat bipartit sehingga siklus harus berpanjang genap), (2) `m ∈ {1, 2, 4}`, atau (3) `m = 3` dan `n ∈ {4, 6, 8}`. Untuk papan persegi `N × N`:
> - **`2 × 2`**: Tidak ada langkah kuda yang valid sama sekali (derajat setiap vertex adalah 0).
> - **`4 × 4`**: Meskipun jumlah kotaknya genap (16), struktur grafnya tidak memungkinkan siklus Hamiltonian — empat kotak pusat hanya terhubung ke kotak tepi tertentu yang membentuk *bottleneck* sehingga mustahil mengunjungi seluruh 16 kotak lalu kembali ke titik awal tanpa mengulang vertex.
> - Dengan demikian, *Closed Knight's Tour* pada papan persegi `N × N` hanya ada untuk `N` genap dengan `N ≥ 6`.

### 3. Fitur Program (`praktikum-2-knights-tour/knights_tour.py`)
- **GUI Desktop Interaktif (`tkinter`)**:
  - Menampilkan rute perjalanan kuda dengan garis penghubung antar titik tengah kotak, titik awal, panah akhir, dan garis hijau putus-putus penutup siklus untuk *Closed Tour* (**Mode Grid Minimalis** aktif secara default menyerupai gambar kanan bawah Slide Hal. 25).
  - Klik langsung kotak mana saja di papan catur untuk mengubah posisi awal kuda.
  - Mendukung **Open Tour** & **Closed Tour**, pilihan ukuran papan (`6×6`, `8×8`, `10×10`, `12×12`), tombol **Animasikan**, opsi tampilkan nomor langkah, dan **Export SVG**.
- **Mode Terminal (CLI)**:
  - Menampilkan matriks urutan langkah `1..N^2` dalam bentuk tabel papan catur ASCII, urutan notasi catur (`a1`–`h8`), verifikasi otomatis, serta opsi ekspor `.svg`.

### 4. Hasil Eksekusi & Penjelasan
Berikut hasil eksekusi program `python praktikum-2-knights-tour/knights_tour.py` pada papan catur standar `8 × 8` dengan posisi awal di **`a8`**:

![Hasil Eksekusi The Knight's Tour](images/hasil-knights-tour.png)

**Penjelasan Hasil:**
- **Cara Membaca Matriks Papan:** Setiap kotak pada papan `8 × 8` (kolom `a`–`h`, baris `1`–`8`) berisi nomor urutan kunjungan kuda dari **`1`** (posisi awal) hingga **`64`** (posisi akhir). Tidak ada angka yang berulang, yang membuktikan seluruh 64 kotak dikunjungi tepat satu kali.
- **a. Open Tour (`a8 -> d6`):**
  - Kuda memulai perjalanan di **`a8`** (langkah `1`), bergerak sesuai pola langkah kuda (huruf **L**), dan mengakhiri perjalanan di **`d6`** (langkah `64`).
  - Karena kotak akhir `d6` bukan *attacking square* dari `a8`, perjalanan ini berhenti di sebarang kotak dan membentuk **Hamiltonian Path**.
- **b. Closed Tour (`a8 -> b6`):**
  - Kuda memulai perjalanan di **`a8`** (langkah `1`), mengunjungi seluruh 64 kotak tepat satu kali, dan berakhir di **`b6`** (langkah `64`).
  - Kotak **`b6`** berjarak 2 baris dan 1 kolom dari **`a8`** (`|Δr| = 2, |Δc| = 1`), sehingga **`b6` adalah *attacking square* dari `a8`**. Kuda dapat langsung melompat kembali ke kotak awal `a8` dalam 1 langkah (total **64 edge**) dan membentuk **Hamiltonian Cycle**.

### 5. Validasi (`verify_tour`) & Pengujian Seluruh 64 Posisi Awal (`8 × 8`)
Fungsi `verify_tour(path, n, closed)` memverifikasi setiap solusi yang dihasilkan dengan empat syarat:
1. **Kelengkapan kunjungan:** `len(path) == N²` (seluruh 64 kotak tercatat).
2. **Keunikan vertex:** `len(set(path)) == N²` (tidak ada kotak yang dikunjungi lebih dari sekali).
3. **Validitas perpindahan kuda:** setiap pasangan berurutan `(path[i], path[i+1])` memenuhi langkah kuda `(|Δr|, |Δc|) ∈ {(2, 1), (1, 2)}` (63 perpindahan valid).
4. **Penutupan siklus (khusus Closed Tour):** `is_attacking(path[-1], path[0])` bernilai `True` (edge ke-64 kembali ke kotak awal).

Hasil pengujian langsung `solve_knights_tour()` dan `verify_tour()` pada **seluruh 64 kotak awal (`a1`–`h8`)** papan `8 × 8`:

| Jenis Tour | Keberhasilan (Valid `verify_tour`) | Waktu Min / Rata-rata / Maks | Backtrack Min / Maks / Total |
| :--- | :---: | :---: | :---: |
| **Open Tour** (`8 × 8`) | **64 / 64** (100%) | `0.280` / `0.304` / `0.450` ms | `0` / `0` / `0` |
| **Closed Tour** (`8 × 8`) | **64 / 64** (100%) | `0.298` / `0.347` / `0.813` ms | `0` / `15` / `130` |

### 6. Kesimpulan Praktikum 2
Kombinasi *Warnsdorff's Heuristic*, *tie-breaking*, *pruning*, dan *bounded backtracking* berhasil menemukan solusi *Open Tour* (Hamiltonian Path, 63 perpindahan) maupun *Closed Tour* (Hamiltonian Cycle, 64 edge) secara valid dan cepat (< 1 ms) dari seluruh 64 kotak awal pada papan `8 × 8`.

---

## Cara Menjalankan di Terminal / IDE

### Praktikum 1 (Largest Monotonically Increasing Subsequence)
```bash
# Langsung jalankan contoh default Slide Hal. 3 dan tampilkan hasil di terminal
python praktikum-1-lmis/lmis.py

# Dengan input bilangan custom
python praktikum-1-lmis/lmis.py 10 22 9 33 21 50 41 60
```

### Praktikum 2 (The Knight's Tour)
```bash
# Langsung jalankan Open Tour & Closed Tour (8x8) dan tampilkan hasil di terminal
python praktikum-2-knights-tour/knights_tour.py

# Dengan posisi awal, jenis tour (open/closed), dan ukuran papan custom
python praktikum-2-knights-tour/knights_tour.py e4 closed 8
```

---

## Referensi
1. Bondy, J. A., & Murty, U. S. R. (2008). *Graph Theory*. Graduate Texts in Mathematics, Vol. 244. Springer.
2. Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C. (2009). *Introduction to Algorithms* (3rd ed.). MIT Press.
3. Aldous, D., & Diaconis, P. (1999). Longest Increasing Subsequences: From Patience Sorting to the Baik-Deift-Johansson Theorem. *Bulletin of the American Mathematical Society*, 36(4), 413–432.
4. Schwenk, A. J. (1991). Which Rectangular Chessboards Have a Knight's Tour? *Mathematics Magazine*, 64(5), 325–332.
5. Warnsdorff, H. C. von. (1823). *Des Rösselsprungs einfachste und allgemeinste Lösung*. Schmalkalden: Th. G. Fr. Varnhagen.
