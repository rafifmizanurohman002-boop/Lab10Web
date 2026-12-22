# LAPORAN PRAKTIKUM 13 — Testing, Debugging, Evaluasi Performa dan Usability

**Mata Kuliah:** Pemrograman Web (OBE)
**Praktikum:** 13 — Testing, debugging, evaluasi performa dan usability
**(+ Materi Tambahan: Pagination dan Pencarian Data Berbasis AJAX)**

| Keterangan | Isi |
|---|---|
| Nama | Rafif Mizanurohman |
| NIM | 312510377 |
| Kelas | I252A |
| Program Studi | S1 Teknik Informatika — Universitas Pelita Bangsa, 2026 |
| Aplikasi yang diuji | Lab10Web (`lab10_php_oop`) — proyek dari Praktikum 10 |

---

## 1. Deskripsi Aplikasi dan Fitur yang Diuji

Lab10Web (`lab10_php_oop`) adalah aplikasi web modular berbasis **PHP OOP**: front controller
+ whitelist routing (`index.php`), class library (`Database` dengan MySQLi *prepared statement*,
`Form` dinamis), template bersama (header/sidebar/footer), dan modul CRUD **artikel** serta
**kategori**, ditambah halaman-halaman latihan OOP. Pada praktikum ini **tidak ada pembangunan
aplikasi baru** — hanya pemeriksaan, perbaikan, dan penambahan fitur pagination/pencarian AJAX.

**Fitur yang diuji:**

| No | Fitur | Keterangan |
|---|---|---|
| 1 | Front controller, `.htaccess`, template, routing whitelist | halaman 404, path traversal |
| 2 | CRUD artikel (tambah/ubah/hapus) + validasi server-side | TC-02 s.d. TC-05 |
| 3 | CRUD kategori + validasi | TC-10 |
| 4 | Keamanan dasar | tolak GET hapus, tolak traversal, escape XSS |
| 5 | **Endpoint JSON pagination & pencarian** (`api/artikel-list.php`) — *baru* | TC-11, TC-12 |
| 6 | **UI daftar AJAX (Fetch API + debounce)** — *baru* | AJ-01 s.d. AJ-09 |
| 7 | Konsistensi ringkasan beranda vs data | TC-01 |
| 8 | Performa halaman | Praktik D (§6 laporan ini) |
| 9 | Usability | Praktik E (§7 laporan ini) |
| 10 | Autentikasi (login/logout/sesi) | **TIDAK RELEVAN** — aplikasi tidak memiliki fitur autentikasi; seluruh halaman terbuka untuk semua pengunjung, sehingga kasus login/logout tidak dinyatakan PASS (lihat TC-13) |

---

## 2. Lingkungan Pengujian

| Komponen | Kondisi |
|---|---|
| Sistem operasi | Windows 11 (10.0.26300-SP0), 64-bit |
| Web server | Apache 2.4.58 (XAMPP), `mod_rewrite`, `mod_deflate`, `mod_filter` aktif |
| PHP / Database | PHP 8.2.12 (MySQLi), MySQL/MariaDB, database `latihan_oop` |
| Browser | Chromium 156.0.8078.4 headless (Playwright 1.64.1) + Lighthouse 13.9.1 |
| Alamat uji | `http://localhost/lab10_php_oop` (localhost, port 80) |
| Data uji | 62 artikel (60 artikel uji + 2 artikel bawaan), 3 kategori — `database/data_uji_praktik13.sql` |
| Akun uji | Tidak ada sistem akun (tanpa autentikasi); data yang dibuat selalu dibersihkan kembali |
| Waktu pelaksanaan | 22 Desember 2026, 21.48–22.20 WIB |
| Bukti | `hasil_pengujian_praktik13.txt`, `hasil_pengujian.txt`, `hasil_performa_*.txt`, `lighthouse_*.json`, `screenshots/p13-*.png` |

---

## 3. Perubahan Kode (Implementasi Materi Tambahan + Perbaikan Temuan)

| File | Perubahan |
|---|---|
| `api/artikel-list.php` **(baru)** | Endpoint JSON: `q`, `page`, `per_page` (whitelist 5/10/20); halaman di luar rentang di-*clamp* ke halaman terakhir; `try/catch` → `error_log` + HTTP 500 dengan pesan generik (detail tidak dikirim ke pengguna) |
| `assets/js/artikel-list.js` **(baru)** | Fetch API, **debounce 350 ms**, render memakai `textContent` (anti-XSS), navigasi Sebelumnya/Berikutnya, reset ke halaman 1 saat kata kunci berubah, pesan ramah saat request gagal |
| `module/artikel/index.php` | Menambahkan kotak pencarian `#keyword`, `#status` (aria-live), `#artikel-tbody`, `#pagination`; server tetap merender halaman 1 sebagai tampilan awal/fallback tanpa JavaScript |
| `class/Database.php` | `countArtikel()`, `countArtikelByJudul($q)`, `getArtikelPage($q,$limit,$offset)` — semua *prepared statement*; `LIMIT`/`OFFSET` diikat sebagai integer |
| `module/beranda/index.php` | **Perbaikan temuan #3:** `count($db->getAllArtikel())` → `$db->countArtikel()` (`COUNT(*)`) |
| `.htaccess` | **Perbaikan temuan #4:** `AddOutputFilterByType DEFLATE` untuk html/plain/css/js/json/xml |
| `C:\xampp\apache\conf\httpd.conf` | **Perbaikan konfigurasi:** `LoadModule deflate_module` dan `LoadModule filter_module` sebelumnya dikomentari (nonaktif) → diaktifkan |
| `database/data_uji_praktik13.sql` **(baru)** | 62 artikel data uji (2 artikel bawaan dipertahankan pada id 61–62 agar tetap di halaman 1) |
| `uji_praktik13.py`, `ukur_performa.py` **(baru)** | Skrip pengujian TC/AJ dan skrip pengukuran performa |

### 3.1 Cara kerja LIMIT/OFFSET, Fetch API, dan debounce pada implementasi ini

- **LIMIT/OFFSET** — server menghitung `offset = (page − 1) × 10`, lalu
  `SELECT ... ORDER BY id DESC LIMIT ? OFFSET ?` sehingga maksimal 10 baris dikirim per
  permintaan (bukan 62). Jumlah total halaman = `ceil(COUNT(*) / 10)`.
- **Fetch API** — `loadArtikel()` mengirim `GET api/artikel-list.php?q=...&page=...`,
  memeriksa `response.ok` dan `result.success`, lalu memperbarui `<tbody>`, navigasi halaman,
  dan `#status` **tanpa reload penuh halaman**. Seluruh teks dari server dimasukkan lewat
  `textContent` sehingga tidak pernah dieksekusi sebagai HTML.
- **Debounce** — setiap ketikan membatalkan timer sebelumnya (`clearTimeout`) dan menjadwalkan
  request baru 350 ms kemudian; 10 huruf yang diketik cepat hanya menghasilkan **1 request**
  (diuji pada AJ-09). Kata kunci baru selalu memanggil `loadArtikel(1)` sehingga nomor halaman
  kembali ke awal.

---

## 4. Test Case dan Hasil Pengujian

> Status PASS = hasil aktual sesuai hasil yang diharapkan. Hasil lengkap:
> `hasil_pengujian_praktik13.txt` (dibuat otomatis oleh `uji_praktik13.py`).
> Waktu: 22 Des 2026 22.10 WIB, Chromium headless, viewport 1280×900.

### 4.1 Test case fungsional (Praktik A/B)

| ID | Fitur | Langkah / data uji | Hasil yang diharapkan | Hasil aktual | Status | Bukti |
|---|---|---|---|---|---|---|
| TC-01 | Beranda & ringkasan data | Buka `/beranda/index` | HTTP 200, koneksi DB berhasil, jumlah artikel konsisten dengan API | HTTP 200; beranda = 62, API = 62 | PASS | `p13-tc01-beranda.png` |
| TC-02 | Validasi form | Kirim form tambah dengan judul/kategori/isi kosong | Validasi tampil, data tidak disimpan | 3 pesan validasi tampil; jumlah data 62 → 62 | PASS | `p13-tc02-validasi.png` |
| TC-02b | Pesan validasi di browser | Lewati validasi `required`, submit ulang | Error-list tampil di atas form | `error-list` tampil | PASS | `p13-tc02-validasi.png` |
| TC-03 | Create | Tambah artikel "TC03 Artikel Uji Praktikum 13" (status terbit, tag `tc03, uji`) | Tersimpan, redirect ke daftar, pesan sukses | Redirect `/artikel/index` + "berhasil disimpan" + baris tampil | PASS | `p13-tc03-create.png` |
| TC-04 | Update | Ubah judul & isi artikel TC-03 | Perubahan tersimpan dan ditampilkan | "berhasil diubah"; judul lama tidak ada | PASS | `p13-tc04-update.png` |
| TC-05 | Delete | Hapus artikel TC-03 (konfirmasi dialog diterima) | Data tidak lagi tampil | Baris hilang + "berhasil dihapus" | PASS | `p13-tc05-delete.png` |
| TC-06 | Keamanan hapus | Akses `GET /artikel/hapus` | Ditolak, data tidak berubah | Dialihkan dengan pesan "harus melalui tombol hapus"; 62 → 62 | PASS | `p13-tc06-get-ditolak.png` |
| TC-07 | Routing whitelist | Buka `/admin/rahasia` | 404 | HTTP 404 + halaman "404 - Modul atau halaman tidak ditemukan" | PASS | `p13-tc07-404.png` |
| TC-08 | Keamanan traversal | `GET /artikel/%2e%2e/%2e%2e/config` | Ditolak whitelist | HTTP 404 | PASS | catatan laporan |
| TC-09 | XSS | Simpan judul `<script>alert("xss")</script>` | Tampil sebagai teks, tidak dieksekusi | `&lt;script&gt;` tampil, tidak ada tag/script eksekusi | PASS | `p13-tc09-xss.png` |
| TC-10 | CRUD kategori | Tambah → ubah → hapus "Kategori Uji P13"; kirim nama kosong | CRUD berhasil; nama kosong ditolak | 4 langkah benar; "Nama kategori wajib diisi." tampil | PASS | `p13-tc10-kategori.png` |
| TC-11 | API berhasil | `GET api/artikel-list.php?q=&page=1` | Status & format JSON sesuai | HTTP 200, `application/json`, 10 data/halaman, properti pagination lengkap | PASS | `p13-tc11-api-ok.png` |
| TC-12 | API gagal | `page=abc`, `page=999`, `per_page=999` | Input tidak valid ditangani tanpa detail internal | `page=abc`→1; `page=999`→clamp halaman terakhir; `per_page=999`→10; tanpa `Fatal error`/`mysqli`/query bocor | PASS | `p13-tc12-api-invalid.png` |
| TC-13 | Login / akses tanpa sesi / logout | — | — | **Tidak relevan:** aplikasi Lab10Web (Praktikum 10) tidak memiliki fitur autentikasi/sesi; tidak dinyatakan PASS | TIDAK RELEVAN | — |
| TC-14 | Kebersihan error | Seluruh sesi pengujian | Tanpa error JS/PHP di console | Console bersih (error 404 halaman uji & request yang sengaja di-abort sudah difilter sebagai *expected*) | PASS | catatan laporan |

### 4.2 Pengujian fitur pagination & pencarian AJAX (Materi Tambahan)

| ID | Skenario | Langkah | Hasil yang diharapkan | Hasil aktual | Status | Bukti |
|---|---|---|---|---|---|---|
| AJ-01 | Halaman pertama | Buka daftar artikel | Maksimal 10 data + info halaman benar | 10 baris; "Halaman 1 dari 7"; status "62 data ditemukan." | PASS | `p13-aj01-halaman-1.png` |
| AJ-02 | Halaman berikutnya | Klik **Berikutnya** | Data berganti tanpa reload penuh | id baris 62 → 52; penanda `window.__tandaUjiNoReload` tetap ada | PASS | `p13-aj02-halaman-2.png` |
| AJ-03 | Halaman sebelumnya | Klik **Sebelumnya** | Kembali ke halaman awal | Kembali ke id 62 | PASS | `p13-aj03-kembali.png` |
| AJ-04 | Pencarian cocok | Ketik "Pagination 07" | Hanya data yang cocok | 1 baris ("Artikel Uji Pagination 07"); "1 data ditemukan." | PASS | `p13-aj04-pencarian-cocok.png` |
| AJ-05 | Pencarian tidak cocok | Ketik "zzqqxx99" | Pesan data tidak ditemukan | "Data tidak ditemukan." + "0 data ditemukan." | PASS | `p13-aj05-pencarian-kosong.png` |
| AJ-06 | Pencarian dari halaman akhir | Sampai halaman 7, lalu ubah kata kunci | Request kembali ke halaman 1 | Request terakhir `q=Pagination+07&page=1`; label halaman 7 hilang; 1 baris tampil | PASS | `p13-aj06-reset-halaman.png` |
| AJ-07 | Input kosong | Hapus kata kunci | Seluruh data tampil + pagination | 10 baris; "62 data ditemukan."; "Halaman 1 dari 7" | PASS | `p13-aj07-input-kosong.png` |
| AJ-08 | Request gagal | Endpoint di-abort (server/URL tidak terjangkau) | Pesan gagal tampil, aplikasi tidak crash | "Data gagal dimuat." + status error, pagination dikosongkan; **pulih** setelah request berhasil kembali | PASS | `p13-aj08-request-gagal.png` |
| AJ-09 | Debounce | Ketik 10 huruf cepat (delay 30 ms) | Tanpa debounce ≈10 request | **1 request** setelah jeda 350 ms | PASS | `p13-aj09-debounce.png` |

**Rekap:** 24 test case → **23 PASS, 0 FAIL, 1 TIDAK RELEVAN** (AJ-01 s.d. AJ-09 semuanya PASS).

### 4.3 Pengujian ulang (regression testing) — Praktik B langkah 5

| Skrip | Isi | Hasil |
|---|---|---|
| `uji_otomatis.py` (pengujian lama Praktikum 10) | 87 pemeriksaan: routing, OOP, Form, DB, CRUD artikel/kategori, escaping, 404 | **87 PASS / 0 FAIL** (`hasil_pengujian.txt`) |

Pengujian lama dijalankan **setelah** seluruh perubahan (pagination, AJAX, kompresi) untuk
memastikan tidak ada fungsi terdampak. Semua pemeriksaan lulus, termasuk "Data awal artikel
tampil", "GET route hapus ditolak", dan "Tidak ada pesan error PHP/JS".

---

## 5. Temuan, Debugging, dan Perbaikan (Praktik C)

### Temuan 1 — Beranda memuat seluruh baris hanya untuk menghitung jumlah *(Prioritas: Sedang — SELESAI)*

- **Gejala:** `module/beranda/index.php` memanggil `count($dbBeranda->getAllArtikel())`.
- **Pemeriksaan:** `SELECT id,judul,kategori,status,tag,isi ... ORDER BY id DESC` mengambil
  **seluruh baris termasuk kolom `isi` (TEXT)** hanya untuk menghasilkan satu angka.
- **Penyebab:** pemakaian `getAllArtikel()` sebagai pengganti fungsi penghitung.
- **Perbaikan:** method baru `Database::countArtikel()` → `SELECT COUNT(*) AS total FROM artikel`.
- **Verifikasi:** TC-01 (beranda = API = 62) PASS; regression 87/87 PASS.

### Temuan 2 — Daftar artikel memuat seluruh record tanpa pagination dan tanpa pencarian *(Prioritas: Tinggi — SELESAI)*

- **Gejala (audit performa §6):** halaman daftar mentransfer **50.336 byte** untuk 62 artikel
  (HTML ± 46 KB), 100% baris dirender sekaligus; tidak ada cara mencari data selain menelusuri
  halaman satu per satu.
- **Dampak:** saat data tumbuh, waktu muat dan ukuran halaman naik linear; pengguna sulit
  menemukan data (usability).
- **Perbaikan:** pagination server-side (`LIMIT`/`OFFSET` 10 baris) + pencarian AJAX dengan
  debounce (§3), divalidasi dengan AJ-01 s.d. AJ-09.
- **Verifikasi ukur ulang:** 50.336 → **23.581 byte** (−53%) hanya dari pagination; seluruh
  test case AJ PASS; regression 87/87 PASS.

### Temuan 3 — Respons server tidak dikompresi: `mod_deflate` & `mod_filter` nonaktif *(Prioritas: Sedang — SELESAI)*

- **Gejala:** header respons tanpa `Content-Encoding` (dibuktikan `ukur_performa.py`,
  kolom "Kompresi: TIDAK").
- **Penyebab:** pada `httpd.conf` XAMPP, `#LoadModule deflate_module` dan
  `#LoadModule filter_module` masih terkomentari, dan `.htaccess` belum menyetel filter.
- **Perbaikan (konfigurasi):** aktifkan kedua modul di `httpd.conf` (perlu restart Apache),
  tambahkan `AddOutputFilterByType DEFLATE` pada `.htaccess`. Catatan: MIME `.js` ternyata
  `text/javascript` sehingga daftar awal belum memampatkannya — ditambahkan, lalu diukur ulang.
- **Verifikasi:** `Content-Encoding: gzip` pada HTML/CSS/JS; §6 menunjukkan penurunan transfer.

### Temuan 4 — Sisa data uji menghalangi pengujian otomatis *(Prioritas: Sedang — SELESAI)*

- **Gejala:** saat regression pertama dijalankan, skrip berhenti pada penghapusan user
  "Uji Otomatis" (`TimeoutError` baris tidak terdetas). Pemeriksaan lanjutan menemukan baris
  `Uji Otomatis` tertinggal di tabel `users` dari pengujian sebelumnya.
- **Analisis:** POST penghapusan diuji manual (`aksi=hapus&id=24`) → baris terhapus, artinya
  logika aplikasi **benar**; skrip uji dijalankan ulang → **87/87 PASS** (kegagalan tidak
  terulang). Kesimpulan: kegagalan berasal dari *race* timing pada skrip uji lama (menunggu
  navigasi yang belum dimulai) **bukan bug aplikasi**, ditambah sisa data yang sudah dibersihkan.
- **Tindakan:** bersihkan sisa data, jalankan ulang pengujian penuh → lulus semua.

### Temuan 5 — Tidak ada autentikasi/otorisasi *(Prioritas: Tinggi — RISIKO, belum dikerjakan)*

- Semua halaman (termasuk tambah/ubah/hapus) terbuka untuk semua pengunjung tanpa login.
- Ini risiko nyata, namun **di luar lingkup Praktikum 13** (fitur autentikasi tidak ada pada
  proyek hasil Praktikum 10). Catat sebagai risiko + rekomendasi; jangan dinyatakan lolos.

### Alat debugging yang digunakan (sesuai §7)

- **Console** — memantau error JS selama pengujian (TC-14: bersih); error 404 halaman uji dan
  request yang sengaja di-abort dicatat sebagai *expected*.
- **Network** — memverifikasi request Fetch ke `artikel-list.php`, query string `q` & `page`,
  status HTTP, dan bahwa respons benar-benar JSON (`success`, `data`, `pagination`).
- **Log PHP** — `C:\xampp\apache\logs\error.log` diperiksa sebelum/sesudah perbaikan; pada
  pengujian akhir tidak ada warning/error PHP baru.
- **Teknik:** reproduksi → isolasi (DB vs browser vs skrip) → inspeksi (query manual, log) →
  hipotesis → perbaikan terkecil → verifikasi (test case awal + regression).

---

## 6. Evaluasi Performa (Praktik D)

**Metode:** `ukur_performa.py` — 2 halaman (beranda & daftar artikel), 3 kali muat per
halaman dengan konteks browser baru (tanpa cache), diambil nilai **median**. Kondisi sama
untuk semua pengukuran: localhost, Chromium headless, tanpa throttling jaringan.

### 6.1 Sebelum optimasi (kondisi awal: tanpa pagination, tanpa kompresi)

| Indikator | Halaman 1 — Beranda | Halaman 2 — Daftar Artikel |
|---|---|---|
| Jumlah request | 2 | 2 |
| Transferred size | 7.745 byte | **50.336 byte** |
| Resource terbesar | style.css (4.213 byte) | style.css (4.213 byte) |
| Request terlambat | style.css (140 ms) | style.css (60 ms) |
| DOMContentLoaded / Load | 38 ms / 43 ms | 43 ms / 46 ms |
| Kompresi | TIDAK | TIDAK |
| Skor Lighthouse | — (belum diaudit) | — (belum diaudit) |

### 6.2 Setelah optimasi #1 (pagination + pencarian AJAX, sebelum kompresi)

| Indikator | Halaman 1 — Beranda | Halaman 2 — Daftar Artikel |
|---|---|---|
| Jumlah request | 2 | 4 (HTML, CSS, JS, JSON API) |
| Transferred size | 7.745 byte | **23.581 byte** |
| Resource terbesar | style.css (4.213 byte) | artikel-list.js (5.593 byte) |
| Request terlambat | style.css (298 ms) | artikel-list.php (271 ms) |
| DOMContentLoaded / Load | 94 ms / 125 ms | 233 ms / 233 ms |
| Kompresi | TIDAK | TIDAK |

### 6.3 Setelah optimasi #2 (aktifkan kompresi gzip) — kondisi akhir

| Indikator | Halaman 1 — Beranda | Halaman 2 — Daftar Artikel |
|---|---|---|
| Jumlah request | 2 | 4 |
| Transferred size | **2.909 byte** | **6.218 byte** |
| Resource terbesar | style.css (1.550 byte) | artikel-list.js (1.954 byte) |
| Request terlambat | style.css (235 ms) | artikel-list.php (173 ms) |
| DOMContentLoaded / Load | 74 ms / 93 ms | 135 ms / 156 ms |
| Kompresi | YA (gzip) | YA (gzip) |
| **Skor Performance Lighthouse** | **97 / 100** | **100 / 100** |

### 6.4 Perbandingan sebelum–sesudah (bukti pengukuran ulang)

| Halaman | Sebelum | Sesudah (pagination + gzip) | Selisih |
|---|---|---|---|
| Beranda | 7.745 byte | 2.909 byte | **−4.836 byte (−62,4%)** |
| Daftar artikel | 50.336 byte | 6.218 byte | **−44.118 byte (−87,6%)** |

**Detail Lighthouse (kondisi akhir, default simulated throttling, kategori Performance):**

| Metrik | Beranda | Daftar Artikel |
|---|---|---|
| Skor Performance | 97 | 100 |
| First Contentful Paint | 0,8 dtk | 1,1 dtk |
| Largest Contentful Paint | 0,8 dtk | 1,1 dtk |
| Total Blocking Time | 200 ms | 0 ms |
| Cumulative Layout Shift | 0 | 0 |
| Speed Index | 0,9 dtk | 1,3 dtk |
| Total byte weight | 34 KiB | 37 KiB |

**Temuan utama & pembacaan jujur:**
1. **Ukuran transfer turun drastis** (−87,6% halaman artikel) berkat pagination (10 baris
   alih-alih 62) + gzip.
2. **Jumlah request halaman artikel naik 2 → 4** (ada JS + 1 request API) dan DCL awal naik
   (43 → 135 ms) — konsekuensi wajar AJAX; sebagai gantinya pencarian/navigasi halaman
   berikutnya **tidak lagi memuat ulang seluruh halaman** dan jauh terasa lebih ringan.
3. Lighthouse TBT beranda 200 ms (skor tetap 97) — kandidat optimasi lanjutan: audit
   render-blocking. Skor Lighthouse dibaca bersama konteks: localhost tanpa throttling
   jaringan, kondisi yang sama untuk kedua halaman.

**Rekomendasi yang dipilih (§8.1 modul) dan status:**
1. Gunakan pagination untuk daftar data besar → **diterapkan** (Terukur: 50.336 → 23.581 byte).
2. Kompresi untuk aset teks → **diterapkan** (Terukur: 23.581 → 6.218 byte).
3. Tidak memuat library/JS yang tidak dipakai → dipertahankan (hanya 1 file JS, 1,9 KB
   terkompresi), tidak ada aset gambar pada aplikasi.
4. Periksa query berat → diperbaiki pada Temuan 1 (`COUNT(*)` alih-alih mengambil seluruh baris).

---

## 7. Evaluasi Usability (Praktik E)

> **Catatan pelaksanaan:** bagian ini membutuhkan **3 responden manusia** (teman sekelas).
> Instrumen di bawah sudah disiapkan lengkap; kolom hasil observasi dan kuesioner **diisi
> saat praktik** bersama responden. Responden mengerjakan skenario **tanpa petunjuk
> langkah demi langkah**; pengamat hanya mencatat — tidak mengarahkan (kecuali alasan
> keselamatan/etika). Waktu dihitung dari tugas dimulai hingga selesai (detik).

### 7.1 Skenario tugas responden

| Kode | Skenario untuk responden | Kriteria berhasil |
|---|---|---|
| U-01 | Masuk ke aplikasi menggunakan akun/data yang diberikan (buka alamat aplikasi) | Responden berhasil membuka aplikasi tanpa bantuan |
| U-02 | Temukan menu untuk melihat daftar data (artikel) | Responden menemukan halaman daftar |
| U-03 | Tambahkan satu data contoh melalui form | Responden menyimpan data dengan benar |
| U-04 | Ubah data yang baru dibuat | Responden menemukan fungsi edit dan menyimpan perubahan |
| U-05 | Keluar dari aplikasi (tutup/kembali ke awal) | Responden menyelesaikan tanpa kebingungan |

### 7.2 Tabel observasi *(diisi saat praktik — minimal 3 responden)*

| Responden | Tugas | Berhasil? (Ya/Tidak) | Waktu (detik) | Kesalahan/Komentar |
|---|---|---|---|---|
| R1 | U-01 s.d. U-05 | | | |
| R2 | U-01 s.d. U-05 | | | |
| R3 | U-01 s.d. U-05 | | | |

### 7.3 Kuesioner persepsi (skala 1–5; 1 = sangat tidak setuju, 5 = sangat setuju) *(diisi responden)*

| No | Pernyataan | R1 | R2 | R3 | Rata-rata |
|---|---|---|---|---|---|
| 1 | Saya dapat memahami struktur navigasi aplikasi | | | | |
| 2 | Label menu dan tombol mudah dipahami | | | | |
| 3 | Formulir mudah diisi dan memberikan umpan balik yang jelas | | | | |
| 4 | Saya dapat menyelesaikan tugas tanpa banyak bantuan | | | | |
| 5 | Tampilan aplikasi konsisten pada halaman yang saya gunakan | | | | |
| 6 | Saya merasa nyaman menggunakan aplikasi ini | | | | |

**Pelaporan:** sajikan jumlah responden (3) dan skala (1–5) bersama rata-ratanya. Jangan
menyimpulkan hasil 3 responden mewakili seluruh populasi pengguna. Instrumen ini adalah
kuesioner sederhana kelas, **bukan** klaim pengukuran SUS standar. Jangan menampilkan
data pribadi responden pada laporan.

---

## 8. Analisis Prioritas dan Rekomendasi (Praktik §10)

| No | Temuan | Dampak bagi pengguna | Prioritas | Rekomendasi / perbaikan | Status |
|---|---|---|---|---|---|
| 1 | Daftar artikel memuat seluruh 62 baris (HTML 50 KB) tanpa pagination | Halaman berat & lambat saat data tumbuh; menelusuri panjang | **Tinggi** | Pagination `LIMIT/OFFSET` 10 baris/halaman (Temuan 2) | ✅ Selesai — terukur −53% lalu −87,6% |
| 2 | Tidak ada pencarian data | Pengguna sulit menemukan data tertentu (usability) | **Sedang** | Pencarian AJAX + debounce 350 ms (AJ-01–AJ-09) | ✅ Selesai |
| 3 | Beranda mengambil seluruh baris hanya untuk menghitung jumlah | Responsik lebih berat dari yang perlu, pemborosan memori/IO | **Sedang** | `countArtikel()` dengan `COUNT(*)` (Temuan 1) | ✅ Selesai — TC-01 PASS |
| 4 | Tidak ada kompresi gzip (mod_deflate & mod_filter mati) | Transfer pemboros bandwidth, terasa lambat di jaringan lambat | **Sedang** | Aktifkan modul + `AddOutputFilterByType` (Temuan 3) | ✅ Selesai — −62% / −88% |
| 5 | Tidak ada autentikasi/role; semua halaman terbuka | Risiko perubahan data oleh pihak tidak berwenang | **Tinggi (risiko)** | Tambahkan login + sesi + pembatasan route pada praktikum autentikasi | ⏳ Belum (di luar lingkup P13) |
| 6 | TBT beranda 200 ms pada Lighthouse | Sedikit penundaan interaksi awal | **Rendah** | Audit resource render-blocking pada pengukuran berikutnya | ⏳ Rekomendasi |

---

## 9. Kesimpulan

1. **Pengujian fungsional** terhadap 13 test case fungsional (TC-01–TC-12 + TC-14) selesai
   dengan hasil **23 PASS, 0 FAIL**; satu kasus autentikasi (TC-13) ditandai **tidak relevan**
   karena fiturnya memang tidak ada pada aplikasi — sesuai aturan modul (tidak dinyatakan PASS
   tanpa pengujian).
2. **Fitur pagination & pencarian AJAX** (Materi Tambahan) terpasang dan **lulus seluruh
   pengujian AJ-01–AJ-09**, termasuk kasus data kosong, kata kunci khusus, halaman di luar
   rentang, kegagalan request, keamanan tampilan data (`textContent`), dan debounce.
3. **Regression test** pengujian lama (87 pemeriksaan) tetap **lulus 100%** setelah semua
   perubahan — tidak ada fungsi lama yang rusak.
4. **Debugging** berjalan dari gejala → pemeriksaan (console, network, log PHP, query manual)
   → perbaikan terkecil → pengujian ulang; 4 temuan konkret diperbaiki, 1 risiko (autentikasi)
   didokumentasikan.
5. **Performa membaik nyata dan terukur:** transfer halaman daftar artikel turun
   **50.336 → 6.218 byte (−87,6%)**, beranda **7.745 → 2.909 byte (−62,4%)**; skor Lighthouse
   Performance **97 (beranda)** dan **100 (daftar artikel)** pada kondisi akhir.
6. **Evaluasi usability** sudah berupa instrumen siap pakai (5 skenario + kuesioner 6
   pernyataan, tabel observasi 3 responden); pengisian hasilnya dilakukan saat praktik bersama
   responden. Kesimpulan usability tidak boleh ditarik sebelum data responden terkumpul.

**Rekomendasi perbaikan lanjutan:** (a) tambahkan autentikasi + otorisasi role; (b) audit
render-blocking untuk TBT beranda; (c) opsi jumlah data per halaman (5/10/20) pada UI —
endpoint sudah mendukung `per_page`; (d) pencarian multi-kolom (`judul` + `isi`); (e) tombol
pagination bernomor.

---

## 10. Lampiran

### 10.1 File bukti

| File | Isi |
|---|---|
| `hasil_pengujian_praktik13.txt` | Rekap otomatis 24 test case (TC + AJ): hasil aktual, status, waktu, lingkungan |
| `hasil_pengujian.txt` | Regression test 87 pemeriksaan (87 PASS) |
| `hasil_performa_sebelum.txt` | Ukur performa sebelum perubahan |
| `hasil_performa_setelah_pagination.txt` | Ukur performa setelah pagination |
| `hasil_performa_setelah_kompresi.txt` | Ukur performa kondisi akhir (setelah gzip) |
| `lighthouse_beranda.json`, `lighthouse_artikel.json` | Hasil audit Lighthouse (skor 97 & 100) |
| `database/data_uji_praktik13.sql` | Data uji 62 artikel (dapat dijalankan ulang) |
| `uji_praktik13.py`, `ukur_performa.py` | Skrip pengujian & pengukuran (dapat dijalankan ulang) |

### 10.2 Screenshot pengujian (`screenshots/`)

| Screenshot | Isi |
|---|---|
| `p13-tc01-beranda.png` | Beranda + ringkasan jumlah artikel |
| `p13-tc02-validasi.png` | Pesan validasi server pada form tambah |
| `p13-tc03-create.png`, `p13-tc04-update.png`, `p13-tc05-delete.png` | Alur CRUD artikel |
| `p13-tc06-get-ditolak.png` | Penolakan hapus lewat GET |
| `p13-tc07-404.png` | Halaman 404 route tak dikenal |
| `p13-tc09-xss.png` | Input `<script>` tampil sebagai teks |
| `p13-tc10-kategori.png` | Hasil CRUD kategori |
| `p13-tc11-api-ok.png`, `p13-tc12-api-invalid.png` | Respons JSON API (valid & input tidak valid) |
| `p13-aj01-halaman-1.png` … `p13-aj09-debounce.png` | Halaman 1, halaman 2, kembali, pencarian cocok/kosong, reset halaman, input kosong, request gagal, debounce |

*(Screenshot tab Network memakai bukti respons JSON `p13-tc11-api-ok.png` + log request pada
hasil aktual AJ-06 `q=Pagination+07&page=1`, karena sesi berjalan headless.)*

### 10.3 Cara menjalankan ulang pengujian

```powershell
# Apache + MySQL aktif, proyek ter-deploy di C:\xampp\htdocs\lab10_php_oop
cd "C:\apip\PERKULIAHAN DUNIAWI\TUGAS KULIAH\semester 3\lab10web\lab10_php_oop"
python uji_praktik13.py        # 24 test case TC + AJ  -> hasil_pengujian_praktik13.txt
python uji_otomatis.py         # regression 87 check    -> hasil_pengujian.txt
python ukur_performa.py hasil_performa_uji.txt         # audit performa 2 halaman
```

---

## 11. Pertanyaan Refleksi (§14)

1. **Perbedaan pengujian fungsional dan nonfungsional?**
   Fungsional memeriksa *apakah fitur menghasilkan keluaran yang benar*; nonfungsional
   memeriksa *karakteristik cara kerja* (performa, kemudahan pakai, keamanan, kompatibilitas).
   Contoh pada aplikasi ini: fungsional = TC-03 (tambah artikel tersimpan & muncul di daftar);
   nonfungsional = audit performa halaman daftar (ukuran 50 KB → 6 KB) dan pengamatan waktu
   responden menyelesaikan U-01–U-05.

2. **Mengapa test case perlu hasil yang diharapkan dan hasil aktual?**
   Hasil yang diharapkan adalah *patokan objektif* dari kebutuhan; hasil aktual adalah *fakta
   saat dijalankan*. Tanpa keduanya, pengujian hanya jadi "membuka halaman dan melihat ada
   tampil" — tidak ada dasar menyatakan PASS/FAIL dan tidak ada cara mengetahui regresi saat
   kode berubah. Selisih keduanya persis yang dianalisis pada debugging.

3. **Bagaimana membedakan masalah frontend, backend, database, dan API?**
   Dari *lokasi gejala* menggunakan tool: error di **Console** + tampilan tidak berubah =
   frontend; **Network** menunjukkan status/isi respons tidak sesuai (mis. 500, HTML alih-alih
   JSON) = backend/API; respons benar tapi data salah/tidak ada = **database** (periksa query,
   log); **log PHP** menunjukkan baris kode penyebab. Pada praktikum ini: kegagalan hapus user
   diisolasi dengan POST manual → server benar → masalah di skrip/sisi klien.

4. **Mengapa detail error tidak ditampilkan ke pengguna di produksi?**
   Pesan seperti `mysqli_sql_error ... SELECT ... FROM artikel` membocorkan struktur DB, nama
   kolom, dan bagian query — memudahkan serangan (SQL injection, enumeration). Pengguna juga
   tidak memahaminya. Solusinya: tampilkan pesan generik ("Terjadi kesalahan saat mengambil
   data."), catat detail ke `error_log` (diterapkan pada `api/artikel-list.php`).

5. **Indikator performa paling relevan untuk halaman yang diuji?**
   **Transferred size** dan **jumlah request** (halaman daftar & beranda berisi teks/JSON, bukan
   gambar besar) karena langsung mencerminkan beban jaringan; dilengkapi waktu DCL/load dan
   jumlah baris data yang dirender. Pada aplikasi ini indikator tersebut paling relevan karena
   temuan utamanya justru ukuran HTML yang membengkak (50 KB) ketika seluruh record dimuat.

6. **Temuan usability yang paling menghambat responden & rencana perbaikan?**
   *(Jawaban sementara — diperbarui setelah pengujian 3 responden.)* Kandidat terbesar dari
   pengamatan awal: menemukan dan menelusuri daftar artikel sebelum ada pencarian (harus
   menekan Berikutnya berkali-kali) — sudah diperbaiki dengan pencarian AJAX + debounce.
   Jika responden masih terhambat pada lokasi menu/label tombol, perbaikannya: penamaan menu
   yang lebih spesifik ("Daftar Artikel" vs "Tambah Artikel" sudah terpisah), umpan balik
   status "Memuat data…" yang sudah tersedia dipertahankan, dan menambahkan petunjuk ringkas
   pada halaman kosong.

7. **Mengapa pengujian ulang diperlukan setelah perbaikan kode?**
   Perbaikan pada satu bagian berpotensi merusak bagian lain (regresi). Bukti nyata pada
   praktikum ini: setelah menambahkan pagination/AJAX dan mengaktifkan kompresi, **87
   pemeriksaan lama dijalankan ulang dan seluruhnya lulus** — membuktikan CRUD, validasi,
   escaping, dan routing tetap berfungsi, sehingga perbaikan dinyatakan aman.

---

*Laporan disusun berdasarkan Modul Praktikum 13 — Pemrograman Web OBE, Universitas Pelita
Bangsa, 2026. Seluruh hasil pengujian pada laporan ini dihasilkan oleh skrip yang dapat
dijalankan ulang (lampiran 10.3).*
