# lab10_php_oop — Praktikum 10: PHP OOP & Framework Modular

**Mata Kuliah:** Pemrograman Web (OBE)
**Modul:** Praktikum 10 — *Class, Object, Class Library, Form, Database, dan Routing*
**Nama:** Rafif Mizanurohman
**NIM:** 312510377
**Kelas:** I252A

---

## 1. Deskripsi Project

Project ini adalah hasil integrasi materi **PHP OOP** dengan aplikasi CRUD dari
praktikum sebelumnya. Seluruh program disusun ulang menjadi aplikasi
**modular** yang memakai class library, front controller, dan routing whitelist.

Yang dikerjakan pada praktikum ini:

| No | Bagian modul | Hasil |
|----|--------------|-------|
| 1 | Latihan 1 — Class & Object | `class/Mahasiswa.php` (3 object independen) |
| 2 | Bagian 2 — Praktik `Mobil` | `class/Mobil.php` (constructor, method, visibility) |
| 3 | Bagian 4 — Class `Form` dinamis | `class/Form.php` (text, password, email, number, date, textarea, select, radio, checkbox + `required` + nilai default + old value) |
| 4 | Latihan 3 — Class `Database` | `class/Database.php` (MySQLi + prepared statement) |
| 5 | Bagian 6 — Integrasi Form + Database | modul `latihan/user` (tampil & simpan data user) |
| 6 | Bagian 7 & 8 — Framework modular + routing | `index.php` (front controller), `template/`, `module/`, `.htaccess`, halaman 404 |
| 7 | Tugas Integrasi Utama — CRUD | modul `artikel` (tambah/ubah/hapus) dengan class library |
| 8 | Latihan Pengayaan A | `class/Produk.php` (`ubahHarga()`, `tambahStok()`, `kurangiStok()`) |
| 9 | Latihan Pengayaan B | form artikel + validasi server-side (pesan error, data input tidak hilang) |
| 10 | Latihan Pengayaan C | operasi artikel `insert/update/delete` dengan prepared statement |
| 11 | Latihan Pengayaan D | modul `kategori` (index/tambah/ubah/hapus) + menu sidebar |

**Prinsip yang diterapkan:** satu file memiliki tanggung jawab yang jelas —
file `class/` hanya berisi deklarasi class (tidak menghasilkan output),
`template/` hanya layout, `module/` hanya halaman/fitur, dan
`config.php` hanya konfigurasi koneksi.

---

## 2. Kebutuhan Perangkat

| Komponen | Keterangan |
|---|---|
| Laptop/PC | Windows, browser Chrome/Edge |
| Editor | Visual Studio Code |
| Web server | Apache (XAMPP), modul `mod_rewrite` aktif |
| PHP | PHP 8.x (XAMPP), ekstensi `mysqli` |
| Database | MySQL/MariaDB (XAMPP), database `latihan_oop` |
| Pengelola database | phpMyAdmin (`http://localhost/phpmyadmin/`) |
| Pengelola versi | Git + GitHub |
| Pengujian | Playwright/Chromium headless — **87 pemeriksaan otomatis, semua PASS** |

---

## 3. Instalasi

1. Buka **XAMPP Control Panel**, klik **Start** pada layanan **Apache** dan **MySQL**.
2. Pastikan `mod_rewrite` aktif (biasanya sudah aktif di XAMPP) dengan memeriksa
   `C:\xampp\apache\conf\httpd.conf`: `LoadModule rewrite_module ...` tidak
   dikomentari, dan `<Directory "C:/xampp/htdocs">` memakai `AllowOverride All`.
3. Salin folder `lab10_php_oop` ke docroot web server:
   `C:\xampp\htdocs\lab10_php_oop`.
4. Buat database + tabel + data awal (langkah 4 di bawah).
5. Buka browser:
   - `http://localhost/lab10_php_oop/` → beranda (diteruskan oleh `.htaccess`),
   - atau `http://localhost/lab10_php_oop/index.php/beranda/index`.
6. Jangan membuka file PHP dengan klik ganda — selalu akses lewat web server.

---

## 4. Konfigurasi Database

**config.php** (satu-satunya tempat kredensial):

```php
$config = [
    "host"     => "localhost",
    "username" => "root",
    "password" => "",
    "db_name"  => "latihan_oop"
];
```

**Membuat skema + data awal** (phpMyAdmin → Import, atau terminal):

```bash
C:\xampp\mysql\bin\mysql.exe -u root < database/latihan_oop.sql
```

Isi `database/latihan_oop.sql`:

```sql
CREATE DATABASE latihan_oop;
USE latihan_oop;

CREATE TABLE users (
    id    INT AUTO_INCREMENT PRIMARY KEY,
    nama  VARCHAR(100) NOT NULL,
    email VARCHAR(120) NOT NULL UNIQUE
);

CREATE TABLE kategori (
    id   INT AUTO_INCREMENT PRIMARY KEY,
    nama VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE artikel (
    id       INT AUTO_INCREMENT PRIMARY KEY,
    judul    VARCHAR(200) NOT NULL,
    kategori VARCHAR(50)  NOT NULL,
    status   ENUM('draft','terbit') NOT NULL DEFAULT 'draft',
    tag      VARCHAR(150) DEFAULT '',
    isi      TEXT NOT NULL
);
```

> Jangan mengunggah kredensial database produksi ke repository publik.

---

## 5. Struktur Direktori

```
lab10_php_oop/
|-- .htaccess                     # URL rewrite menuju index.php
|-- config.php                    # konfigurasi koneksi database
|-- index.php                     # FRONT CONTROLLER + router (whitelist route)
|-- assets/
|   `-- css/style.css             # gaya bersama seluruh template
|-- class/                        # class library (hanya deklarasi class)
|   |-- Database.php              # koneksi & operasi data (prepared statement)
|   |-- Form.php                  # pembangkit form dinamis
|   |-- Mahasiswa.php             # Latihan 1
|   |-- Mobil.php                 # praktik class & object
|   `-- Produk.php                # Latihan Pengayaan A
|-- database/
|   `-- latihan_oop.sql           # skema + data awal
|-- module/                       # halaman/fitur per modul
|   |-- beranda/index.php
|   |-- artikel/{index,tambah,ubah,hapus}.php
|   |-- kategori/{index,tambah,ubah,hapus}.php
|   `-- latihan/{mobil,mahasiswa,produk,koneksi,form,form-proses,user}.php
|-- template/                     # layout bersama
|   |-- header.php
|   |-- sidebar.php
|   `-- footer.php
|-- screenshots/                  # 22 screenshot pengujian
|-- uji_otomatis.py               # skrip pengujian Playwright (87 check)
|-- hasil_pengujian.txt           # rekapan hasil pengujian
`-- README.md
```

---

## 6. Daftar Route (whitelist router)

Routing dibaca dari path URL oleh `index.php` (setelah `.htaccess`
meneruskan request yang bukan file nyata).

| Route | File modul | Keterangan |
|---|---|---|
| `/beranda/index` | `module/beranda/index.php` | beranda + ringkasan data |
| `/artikel/index` | `module/artikel/index.php` | daftar artikel |
| `/artikel/tambah` | `module/artikel/tambah.php` | form tambah + validasi |
| `/artikel/ubah?id=N` | `module/artikel/ubah.php` | form ubah + update |
| `/artikel/hapus` (POST) | `module/artikel/hapus.php` | hapus artikel |
| `/kategori/index` | `module/kategori/index.php` | daftar kategori |
| `/kategori/tambah` | `module/kategori/tambah.php` | tambah kategori |
| `/kategori/ubah?id=N` | `module/kategori/ubah.php` | ubah kategori |
| `/kategori/hapus` (POST) | `module/kategori/hapus.php` | hapus kategori |
| `/latihan/mobil` | `module/latihan/mobil.php` | class Mobil |
| `/latihan/mahasiswa` | `module/latihan/mahasiswa.php` | class Mahasiswa |
| `/latihan/produk` | `module/latihan/produk.php` | class Produk |
| `/latihan/koneksi` | `module/latihan/koneksi.php` | uji koneksi Database |
| `/latihan/form` | `module/latihan/form.php` | form dinamis (semua tipe input) |
| `/latihan/form-proses` | `module/latihan/form-proses.php` | penerima POST + escaping |
| `/latihan/user` | `module/latihan/user.php` | integrasi Form + Database |

Route yang **tidak** ada pada whitelist (mis. `/admin/rahasia`,
`/artikel/../../config`) selalu menampilkan **404**.
Router tidak pernah membentuk path file langsung dari input URL.

---

## 7. Langkah Pengujian

### 7.1 Pengujian otomatis (87 pemeriksaan)

Dengan Apache + MySQL menyala dan proyek ter-deploy di `htdocs`:

```bash
cd lab10_php_oop
python uji_otomatis.py
```

Skrip membuka aplikasi di Chromium headless, mengisi form, menekan tombol,
mengirim POST, lalu menyimpan screenshot ke `screenshots/` dan menulis ulang
`hasil_pengujian.txt`.

**Hasil: `87 pemeriksaan | 87 PASS | 0 FAIL`** (lihat `hasil_pengujian.txt`).

### 7.2 Pengujian manual

1. Buka `http://localhost/lab10_php_oop/beranda/index` → koneksi DB & ringkasan tampil.
2. Buka menu **Latihan OOP** → `Mobil`, `Mahasiswa`, `Produk`, `Koneksi Database`.
3. Buka **Form Dinamis** → periksa text, email, password, date, radio, select,
   checkbox (boleh banyak nilai), textarea, atribut `required`, dan nilai default.
4. Kirim form dengan email salah → muncul pesan error dan isian tidak hilang.
5. **Form + Database** → tambah user valid, lalu hapus dari tabel.
6. **Daftar Artikel** → tambah artikel (uji kolom kosong, lalu uji judul
   berisi `"` `<b>` `&`), ubah, dan hapus. Periksa karakter khusus tampil sebagai teks.
7. **Daftar Kategori** → tambah, ubah, hapus kategori.
8. Uji URL yang bukan route: `http://localhost/lab10_php_oop/admin/rahasia`
   → tampil halaman **404**.
9. Uji URL tanpa `index.php` (`/artikel/tambah`) → tetap tampil (`.htaccess`).

---

## 8. Kendala dan Solusi

| No | Kendala | Solusi |
|----|---------|--------|
| 1 | `Undefined variable $config` saat class `Database` dibuat lebih dari satu kali dalam satu request | `config.php` diakhiri `return $config;`, lalu constructor memakai `$config = require __DIR__ . '/../config.php';` sehingga nilai konfigurasi selalu terbaca |
| 2 | Halaman routing selalu 404 | `RewriteBase /lab10_php_oop/` pada `.htaccess` harus sama dengan nama folder project; `AllowOverride All` dan `mod_rewrite` harus aktif |
| 3 | `Class not found` pada class library | Gunakan `require_once __DIR__ . '/class/...'` — `__DIR__` membuat path tidak bergantung pada working directory |
| 4 | Risiko SQL injection bila input digabung ke string SQL | Semua operasi yang menerima input memakai **prepared statement** + `bind_param` (tabel/kolom tetap konstanta karena identifier tidak bisa diparameterkan) |
| 5 | Data input hilang saat validasi gagal | `Form::setOld($_POST)` menyimpan nilai lama, `setErrors()` menampilkan pesan error di atas form |
| 6 | XSS pada data pengguna | Semua output melewati `htmlspecialchars(..., ENT_QUOTES, "UTF-8")` (dibuktikan pada pengujian input `<script>`) |
| 7 | `Cannot redeclare class` | Deklarasi class hanya ada di `class/*.php` dan dimuat dengan `require_once` oleh `index.php` |
| 8 | Penghapusan lewat GET bisa disalahgunakan | Route `hapus` hanya memproses `POST`; GET dialihkan kembali ke daftar dengan pesan |

---

## 9. Dokumentasi Pengujian (Screenshot)

| Screenshot | Isi |
|---|---|
| `routing-beranda.png` | Front controller + template + routing |
| `routing-404.png` | Halaman 404 untuk route tak terdaftar |
| `oop-mobil.png` | Class Mobil, constructor, `gantiWarna()` |
| `oop-mahasiswa.png` | 3 object Mahasiswa yang independen |
| `oop-produk.png` | Class Produk (Pengayaan A) |
| `db-koneksi.png` | Uji koneksi class Database |
| `form-dinamis.png` | Class Form: semua tipe field, `required`, nilai default |
| `form-proses-valid.png` | Penerima POST menampilkan data kembali |
| `user-form.png`, `user-setelah-tambah.png` | Integrasi Form + Database |
| `artikel-list-awal.png` … `artikel-setelah-hapus.png` | Hasil pengujian CRUD artikel |
| `artikel-tambah-form.png`, `artikel-ubah-form.png` | Form tambah/ubah dari class Form |
| `kategori-*.png` | CRUD kategori (Pengayaan D) |
| `struktur-direktori.png` | Struktur direktori project |

---

## 10. Alur Kerja Aplikasi

```
Browser
   |  Request: /artikel/tambah
   v
Apache + .htaccess  (RewriteRule -> index.php/artikel/tambah)
   |
   v
index.php (Front Controller / Router)
   |  +--> require class library (Database, Form, Mobil, Mahasiswa, Produk)
   |  +--> membaca PATH_INFO -> modul "artikel", halaman "tambah"
   |  +--> mencocokkan whitelist route
   |  +--> template/header.php (+ sidebar)
   |  +--> module/artikel/tambah.php  (Form.php & Database.php)
   |  +--> template/footer.php
   v
Response HTML ke Browser
```

---

## 11. Praktikum 13 — Testing, Debugging, Evaluasi Performa & Usability

Dokumentasi lengkap: **`LAPORAN_PRAKTIKUM_13.md`**. Ringkasan perubahan & bukti:

| Bagian | File |
|---|---|
| Endpoint JSON pagination + pencarian | `api/artikel-list.php` (baru) |
| Fetch API + debounce 350 ms + `textContent` | `assets/js/artikel-list.js` (baru) |
| Daftar artikel dengan pencarian & navigasi halaman | `module/artikel/index.php` |
| `countArtikel()`, `countArtikelByJudul()`, `getArtikelPage()` | `class/Database.php` |
| Perbaikan: beranda memakai `COUNT(*)` | `module/beranda/index.php` |
| Kompresi gzip (`AddOutputFilterByType DEFLATE`) | `.htaccess` (+ aktifkan `deflate_module` & `filter_module` di `httpd.conf`, restart Apache) |
| Data uji 62 artikel | `database/data_uji_praktik13.sql` |
| Pengujian 24 test case (TC + AJ) | `uji_praktik13.py` → `hasil_pengujian_praktik13.txt` |
| Regression test 87 pemeriksaan | `uji_otomatis.py` → `hasil_pengujian.txt` |
| Audit performa sebelum/sesudah | `ukur_performa.py` → `hasil_performa_*.txt` |
| Lighthouse (skor 97 beranda, 100 artikel) | `lighthouse_*.json` |
| Screenshot pengujian | `screenshots/p13-*.png` (20 file) |

**Hasil pengujian:** `24 test case | 23 PASS | 0 FAIL | 1 TIDAK RELEVAN (autentikasi tidak
tersedia)` dan regression `87/87 PASS`. Transfer halaman daftar artikel turun
**50.336 → 6.218 byte (−87,6%)** setelah pagination + kompresi.
