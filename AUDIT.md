# AUDIT — Minimum Spanning Tree Blitz: Fastest Solver Wins

- **Lomba:** Minimum Spanning Tree Blitz: Fastest Solver Wins
- **Slug:** `u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa`
- **Entri:** `/home/hatch/workspace/makefun/mst-blitz/` (`main.py`, `README.md`, `LICENSE`, `tests/run_tests.py`)
- **Kit:** `/home/hatch/workspace/makefun/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa-kit/`
- **Tanggal audit:** 11 Des 2026, ~00:05–00:10 WIB
- **Auditor:** independen, baca-dari-nol; TIDAK mengubah file apa pun kecuali menulis laporan ini.
- **Python audit:** `/home/hatch/workspace/tools/python3.13/python/bin/python3.13` (Python 3.13.18 — terverifikasi).

## VERDICT: LOLOS DENGAN CATATAN

Satu temuan **blocking** (no. 1: file compiled `__pycache__/*.pyc` masih ada di folder entri — akan membuat entri **ditolak sebelum grading** bila ikut ter-push). Temuan ini trivial diperbaiki (hapus dua folder `__pycache__` sebelum push) dan bukan cacat kode. Di luar itu: **kebenaran, kontrak I/O, kecepatan, determinisme, lisensi, dan orisinalitas semuanya lolos** pada verifikasi independen saya, termasuk eksekusi dinamis penuh (bukan audit statis saja). Setelah temuan no. 1 diperbaiki, entri ini siap submit.

---

## 1. Kebenaran — baca `main.py` baris demi baris

Algoritme: Kruskal + union-find iteratif (path halving + union by size, di-inline di loop scan, tanpa function call per edge). Dua jalur ordering adaptif: sort `key=itemgetter(2)` bila `m <= 8n`, heapify+pop `(w, u, v)` bila `m > 8n`. Scan berhenti saat `taken == n-1`.

Pemeriksaan per kasus (semua benar):

| Kasus | Hasil pemeriksaan |
|---|---|
| V=1, E=0 → 0 | `if n == 1: return 0` sebelum membaca edge; benar (juga bila ada loop, jawaban tetap 0). |
| E=0, n≥2 → -1 | Ditangkap `m < n-1` maupun `taken != need`. |
| Disconnected (termasuk 1 vertex tanpa edge, 2 komponen) | `return total if taken == need else -1`. Vertex tanpa edge tidak pernah terjangkau `taken == n-1`, jadi -1. Benar — bukan "bobot forest" atau "bobot komponen vertex 0". |
| Loop (`u == v`) | Di-skip **sebelum** find di kedua jalur; loop tidak pernah masuk tree. Benar. |
| Repeated edges (sama/beda bobot) | Semua salinan ikut di-sort/heap; Kruskal mengambil yang teringan dulu, salinan lebih berat otomatis tertolak karena ujungnya sudah satu set. Benar — tidak ada "satu edge per bobot" atau "hanya pertama/terakhir". |
| Bobot 0 | Tidak ada pengecualian bobot 0; `0` dijumlahkan normal. Benar. |
| Bobot raksasa `2^62-1`, jawaban > 2^63 | Semua aritmetika `int` Python (exact, arbitrary precision); tidak ada `float`, tidak ada masking 32/53-bit, tidak ada akumulator 64-bit. Terverifikasi pada ex5 (`13844065254536904701` > 2^63) dan practice (`16852277187083699135348`). |
| Bobot sama semua | Sort by key hanya membandingkan bobot; total MST invarian terhadap tie-break. Terverifikasi (tes acak + kasus all-equal di §3). |
| Dense / sparse / chain / star | Semua bentuk tercakup benchmark (§3); tidak ada asumsi bentuk graf. |
| Off-by-one | `need = n-1`; early-break tepat saat `taken == need`; `m < n-1 → -1` sah karena tree butuh n-1 edge non-loop (loop dihitung di `m`, tapi kasus itu ditangkap `taken != need`). Vertex 0-based dipakai apa adanya, tanpa `+1`/`-1`. |

Jebakan dari `competition.yaml` — tidak satu pun kena:

- **Recursive find:** tidak ada rekursi sama sekali; find iteratif dengan path halving. Chain 49.800 vertex aman.
- **Float / 32-bit / 53-bit:** tidak ada konversi float; `map(int, ...)` exact.
- **Loop masuk tree / spanning forest sebagai jawaban:** loop di-skip; disconnected → -1, bukan bobot forest.
- **Vertex tanpa edge terlewat:** tercakup `taken != need` (bukan hanya hitung `m < n-1`).
- **Berhenti satu edge kurang / buang baris terakhir / kolom bobot salah:** parsing `nums[2::3]=u, nums[3::3]=v, nums[4::3]=w` (jalur heap) dan `zip(it,it,it)` = `(u,v,w)` (jalur sort) — urutan kolom benar di kedua jalur; seluruh `m` edge dipakai.
- **Maximum spanning tree / urutan sebagai teks:** sort numerik ascending pada `int`.
- **Prim "mark saat di-queue":** tidak dipakai; ini Kruskal.

Detail jalur heap yang saya verifikasi eksplisit: `zip(nums[4::3], nums[2::3], nums[3::3])` menghasilkan `(w, u, v)` — indeks slice benar karena `nums = [n, m, u0, v0, w0, u1, v1, w1, …]`. Elemen heap `(w, u, v)` punya total order (banding int), jadi pop deterministis. Jalur sort: `iter(nums)` + dua `next()` lalu `zip(it, it, it)` menghasilkan `(u, v, w)` — benar.

Satu catatan kecil (bukan bug): `solve()` mengasumsikan input well-formed (tepat `3m+2` angka, sesuai jaminan format di `competition.yaml`). Input terpotong akan `IndexError`, tapi itu di luar kontrak.

## 2. Kontrak I/O file

- `main()` membaca `MAKEFUN_INPUT_DIR` (default `/input`) dan `MAKEFUN_OUTPUT_DIR` (default `/output`) — **env var didahulukan, literal sebagai fallback**, sesuai kontrak program/v1 dan driver process kit.
- Memilih file `*.in` di direktori input (di-`sorted`), menulis `<id>.out` (`in_name[:-3] + ".out"`) — nama file benar.
- Isi output: `str(ans) + "\n"` satu baris, tanpa spasi/CR — cocok dengan aturan "compared line by line" (LF akhir opsional, tetap ditulis).
- **Tidak ada output ke stdout dalam mode file** — terverifikasi: stdout 0 byte, stderr 0 byte pada run end-to-end 7 contoh.
- Fallback stdin/stdout hanya bila tidak ada file `.in` (pemakaian manual lokal); stdin tertutup di grading tidak memengaruhi jalur file. Catatan: bila `/input` ada tapi kosong, program diam-diam return tanpa menulis output — di luar kontrak (harness selalu memasang tepat satu `.in`), bukan risiko nyata.
- Hanya stdlib: `heapq, os, sys, operator` — tanpa network, tanpa modul native/WASM.

## 3. Kecepatan & risiko timeout — verifikasi dinamis (VM ini, python3.13)

### 3a. `tests/run_tests.py` — dijalankan ulang oleh auditor

```
edge cases: 10 OK
random small graphs vs Prim reference: 300 trials OK
bench dense              n=   390 m= 77865  best 0.070s  ans=5542228206903446991
bench repeated-weights   n= 27720 m= 87120  best 0.087s  ans=31978
bench chain              n= 49800 m= 59000  best 0.099s  ans=24858074676
bench star               n= 39600 m= 58079  best 0.091s  ans=73157199810738809368334
bench disconnected       n= 49800 m= 59000  best 0.105s  ans=-1
bench practice           n= 17600 m= 50600  best 0.084s  ans=16852277187083699135348 (matches kit)
ALL OK
```

Total runtime suite: 2,6 detik. Klaim builder terkonfirmasi.

### 3b. End-to-end `main.py` mode file, 7/7 contoh publik — byte-identical dengan reference kit

| Contoh | Jawaban | Status |
|---|---|---|
| ex1-brief | 6 | byte-identical |
| ex2-brief | -1 | byte-identical |
| ex3-brief | 7 | byte-identical |
| ex4-one-vertex | 0 | byte-identical |
| ex5-edges | 13844065254536904701 | byte-identical |
| ex6-no-edges | -1 | byte-identical |
| p1-practice | 16852277187083699135348 | byte-identical |

Practice end-to-end (termasuk start interpreter): **0,115 / 0,141 / 0,120 dtk wall** — klaim builder 0,110–0,119 dtk terkonfirmasi (run ke-2 0,141 dtk sedikit di atas rentang, masih noise/load VM; jauh di bawah cap 1,5 dtk practice).

### 3c. Uji stres tambahan oleh auditor (di luar klaim builder)

| Skenario | solve() best-of-3 |
|---|---|
| Acak maks `n=50.000, m=100.000` (sort path) | 0,233–0,242 dtk |
| Heap path `n=5.000, m=100.000` (rasio 20) | 0,143–0,164 dtk |
| **Heap path disconnected, full-pop semua edge** (`n=5.000, m=100.000`, 2 komponen) | 0,298–0,306 dtk |
| Sort path semua bobot sama (`n=50.000, m=100.000`, w=7) | 0,096–0,102 dtk |

**Penilaian risiko timeout:** tidak ada path yang mendekati cap 1,05–1,28 dtk. Skenario terburuk yang saya bangun (heap full-pop, 0,30 dtk + ~0,03 dtk start interpreter ≈ 0,33 dtk) masih ~3x di bawah cap terketat 1,05 dtk. Hidden test terbesar (`m=100.000`, di bawah batas) semuanya diuji pada skala yang sama atau lebih besar. Grader bisa lebih lambat dari VM ini, tetapi margin ~3x terhadap cap dan fakta entri ini lebih cepat dari reference house (0,23–0,32 dtk wall di grader) memberi headroom yang cukup.

**Ambang heap `m > 8n`:** aman. Hanya hidden test dense (m/n ≈ 200) yang memakai jalur heap; 7 hidden test lain (m/n ≈ 1,2–3,1) memakai sort. Jalur heap terburuk (full-pop saat disconnected) tetap 0,30 dtk pada skala maks. Tidak ada rezim kepadatan menengah yang berbahaya: pada rasio 20 pun heap 0,14–0,16 dtk.

**Risiko memori:** input maks ~100.000 edge → `nums` ~300.002 int + daftar edge ~100.000 tuple; jauh di bawah batas 1024 MB (input teks maks ~3,2 MB pada batas baru). Tidak ada struktur yang tumbuh kuadratik. Aman.

## 4. Determinisme

**Terverifikasi empiris:** 2 run end-to-end atas 7 contoh menghasilkan output identik (`diff -r` bersih); practice sha256 identik di 3 run terpisah:

```
6d2f0bd40af86c8dd3e2c1970a47fb94096cd254c53b2fd7f7d71a2ccb1fc8b8
```

Isi: `16852277187083699135348\n` — cocok dengan reference kit dan klaim builder.

**Alasan dari kode:** tidak ada `random`, `time`, `dict`/`set` iteration, atau input nondeterministis. Sort stabil atas bobot `int`; heap punya total order `(w, u, v)`; urutan penjumlahan total mengikuti urutan bobot menaik yang sama setiap run; union-find deterministis. Dua run grading wajib menulis byte yang sama — terpenuhi.

## 5. LICENSE, README, ukuran repo, file compiled

- **LICENSE:** baris pertama tepat `SPDX-License-Identifier: 0BSD`, isi 0BSD standar. **Lolos.**
- **README:** klaim algoritme/kontrak akurat. Tabel waktu vs hasil ukur ulang saya (best-of-3, VM sama):

  | case | README | ukur ulang saya | selisih |
  |---|---|---|---|
  | dense | 0,082 | 0,070 | −0,012 (lebih cepat) |
  | repeated-weights | 0,086 | 0,087 | +0,001 |
  | chain | 0,097 | 0,099 | +0,002 |
  | star | 0,090 | 0,091 | +0,001 |
  | disconnected | 0,116 | 0,105 | −0,011 (lebih cepat) |
  | practice | 0,085 | 0,084 | −0,001 |

  Semua selisih ≤ 0,012 dtk = noise antar-run (dan satu run end-to-end practice saya 0,141 dtk vs klaim 0,110–0,119 — masih noise/load). Tidak ada klaim yang menyesatkan; angka README boleh dibiarkan atau di-refresh, opsional.
- **Ukuran repo:** total folder 34.319 byte termasuk `__pycache__`; **tanpa `__pycache__` hanya 16.028 byte** — jauh di bawah batas 1 MiB (1.048.576 byte). **Lolos.**
- **File binary/compiled:** lihat temuan no. 1 (blocking).

## 6. Orisinalitas

Kode ditulis sendiri, bukan salinan kit: **kit tidak menyediakan solver apa pun** — folder `program/` kit hanya berisi scorer (`judge.ts`, `main.ts`); `grep` untuk `kruskal|prim|def solve` di kit kosong. Struktur `main.py` (docstring kontrak, ambang adaptif `_HEAP_MIN_RATIO = 8`, union-find di-inline, dua jalur ordering dengan komentar pengukuran) adalah gaya penulisan asli, bukan template. `tests/run_tests.py` memakai referensi Prim O(V²) independen yang ditulis terpisah dari solver. **Lolos.**

## 7. Verifikasi dinamis — status

**Verifikasi dinamis BERHASIL dijalankan penuh** (tidak diblokir execution-risk check): `tests/run_tests.py` lolos total, 7/7 contoh publik byte-identical end-to-end, determinisme sha256 terkonfirmasi, plus 3 uji stres tambahan oleh auditor. Saya tidak menjalankan `makefun check` ulang (kit check builder sudah dilaporkan; temuan `entry_source` soal `__pycache__` saya konfirmasi langsung dari isi folder) dan tidak menjalankan grade-local driver kit secara terpisah karena verifikasi end-to-end saya di atas sudah mencakup jalur yang sama (env `MAKEFUN_INPUT_DIR`/`MAKEFUN_OUTPUT_DIR` + perbandingan byte dengan reference kit).

---

## Daftar temuan

### Blocking

1. **File compiled `__pycache__/*.pyc` masih ada di folder entri** — `__pycache__/main.cpython-313.pyc` (5.980 byte) dan `tests/__pycache__/run_tests.cpython-313.pyc` (12.311 byte). Per `competition.yaml`, repo yang berisi file compiled/binary **ditolak sebelum grading** (`entry_source` pada kit check builder memang gagal karena ini). **Perbaikan:** hapus kedua folder `__pycache__` sebelum push (dan pastikan `.gitignore` / proses push tidak menyertakannya kembali — file-file ini kemungkinan dibuat ulang oleh run tes saya sendiri saat audit, jadi hapus sesaat sebelum push, setelah tes terakhir). Auditor tidak menghapusnya karena mandat audit melarang mengubah file.

### Minor

2. **Komentar ambang heap di `main.py` membingungkan** — tertulis "(measured: clearly faster at m/n >= 20, about even at m/n ~= 20 for large n …)" — dua klausa itu bertentangan (`>= 20` vs `~= 20`). Tidak berpengaruh ke kode (ambang 8 sudah tepat dan terverifikasi). **Perbaikan opsional:** rapikan kalimatnya, mis. "clearly faster at m/n ≳ 20; threshold 8 keeps a safety margin".
3. **Angka waktu di README sedikit stale** (lihat tabel §5, selisih maks 0,012 dtk, dua arah). Bukan klaim salah, hanya noise antar-run. **Perbaikan opsional:** refresh dari hasil ukur terakhir atau biarkan.

### Catatan (bukan temuan)

4. `solve()` mengasumsikan input well-formed sesuai jaminan `competition.yaml` (tepat `3m+2` angka). Di luar kontrak, input terpotong akan `IndexError` — bukan risiko grading.
5. Bila `/input` ada tapi kosong (tanpa `.in`), `main()` diam-diam return tanpa output (fallback stdin). Di luar kontrak — harness selalu memasang satu `.in`. Bukan risiko grading.
6. `transcripts_present` pada kit check builder: ditangani parent saat submit, bukan builder — dicatat di sini hanya sebagai pengingat, bukan temuan audit ini.

---

## Ringkasan untuk parent

- **Verdict: LOLOS DENGAN CATATAN** — satu-satunya blocker adalah `__pycache__` (temuan no. 1); hapus sebelum push, lalu entri siap submit.
- Kebenaran: semua edge case + 300 graf acak vs Prim independen lolos (dijalankan ulang); 7/7 contoh publik byte-identical; determinisme sha256 `6d2f0b…fc8b8` terkonfirmasi.
- Kecepatan: worst-case yang saya bangun 0,30 dtk solve() (heap full-pop) — ~3x headroom dari cap terketat 1,05 dtk; practice end-to-end 0,115–0,141 dtk wall.
- LICENSE 0BSD baris pertama benar; repo 16 KB tanpa pycache (batas 1 MiB); orisinal (kit tidak punya solver).
- Jangan buat repo/push/submit dari sesi audit ini — sesuai mandat, parent yang memilih nama repo + push + submit.
