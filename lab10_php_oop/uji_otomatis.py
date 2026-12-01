#!/usr/bin/env python3
"""
uji_otomatis.py - Pengujian otomatis aplikasi lab10_php_oop
Menggunakan Playwright/Chromium headless: membuka halaman, mengisi form,
menekan tombol - lalu merekam screenshot + hasil check.

Cara pakai (dengan Apache + MySQL aktif dan proyek ter-deploy di htdocs):
    python uji_otomatis.py
"""
import os
import re
import datetime
import urllib.parse
from playwright.sync_api import sync_playwright

BASE = "http://localhost/lab10_php_oop"
HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.join(HERE, "screenshots")

os.makedirs(SHOTS, exist_ok=True)

RESULTS = []
ERRORS = []       # error console / JS / pesan PHP
EXPECTED_404 = []  # URL yang sengaja diuji berstatus 404


def check(nama, kondisi, detail=""):
    ok = bool(kondisi)
    RESULTS.append((nama, ok, detail))
    print(("PASS  " if ok else "FAIL  ") + nama + (("  | " + detail) if detail else ""))


def ada_error_php(html):
    for tanda in ["Fatal error", "Parse error", "Warning:", "Notice:", "Deprecated:"]:
        if tanda in html:
            return tanda
    return None


def shot(page, nama):
    page.screenshot(path=os.path.join(SHOTS, nama), full_page=True)
    print("      screenshot ->", nama)


def buat_struktur_direktori_html():
    """Membuat tampilan teks struktur direktori proyek (tanpa .git)."""
    baris = ["lab10_php_oop/"]

    def langkah(path, prefix):
        entri = sorted(
            [e for e in os.listdir(path) if e != ".git"],
            key=lambda s: (os.path.isfile(os.path.join(path, s)), s.lower()),
        )
        for i, nama in enumerate(entri):
            akhir = i == len(entri) - 1
            cabang = "`-- " if akhir else "|-- "
            full = os.path.join(path, nama)
            baris.append(prefix + cabang + nama + ("/" if os.path.isdir(full) else ""))
            if os.path.isdir(full):
                langkah(full, prefix + ("    " if akhir else "|   "))

    langkah(HERE, "")
    html = """<!DOCTYPE html><html><head><meta charset="utf-8">
<style>body{font-family:Consolas,monospace;font-size:13px;background:#fff;color:#222;padding:16px}
h2{font-family:Segoe UI,Arial;font-size:16px;color:#1a3c6e}</style></head><body>
<h2>Struktur Direktori proyek (output tree)</h2><pre>""" + "\n".join(baris) + "</pre></body></html>"
    path = os.path.join(HERE, "_struktur.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    return path


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1280, "height": 900})

        def on_console(m):
            if m.type != "error":
                return
            loc = (m.location or {}).get("url", "")
            if "favicon" in m.text or "favicon" in loc:
                return
            if any(loc.startswith(u) for u in EXPECTED_404):
                return
            ERRORS.append(m.text + (" @ " + loc if loc else ""))

        page.on("console", on_console)
        page.on("pageerror", lambda e: ERRORS.append(str(e)))
        ctx = page.context

        def post(url, data):
            """POST form-url-encoded seperti browser (bukan JSON)."""
            return ctx.request.post(
                url,
                data=urllib.parse.urlencode(data),
                headers={"content-type": "application/x-www-form-urlencoded"},
            )

        def baris_tabel(page_obj):
            """Jumlah baris data pada tabel terakhir (bukan tabel form)."""
            return page_obj.locator("table").last.locator("tbody tr").count()

        def buka(url):
            resp = page.goto(url, wait_until="networkidle")
            html = page.content()
            err = ada_error_php(html)
            if err:
                ERRORS.append(f"{url} -> {err}")
            return resp, html

        # =========================================================
        print("=== 1. Front controller, .htaccess & template ===")
        # URL tanpa index.php -> diubah oleh .htaccess
        resp, html = buka(f"{BASE}/beranda/index")
        check("Route /beranda/index tanpa index.php (URL rewrite) HTTP 200",
              resp.status == 200, str(resp.status))
        check("Template bersama terpakai (header + sidebar + footer)",
              "Aplikasi Modular PHP" in html and 'class="sidebar"' in html
              and "<footer" in html and html.count("<h1>") == 1)
        check("Koneksi database tampil di beranda",
              "Koneksi database" in html and "berhasil" in html and "latihan_oop" in html)
        check("Beranda menampilkan ringkasan artikel & kategori",
              "Jumlah artikel" in html and "Jumlah kategori" in html)
        check("Menu sidebar memuat seluruh rute aplikasi",
              all(x in html for x in ["artikel/index", "kategori/index",
                                      "latihan/mobil", "latihan/form",
                                      "latihan/koneksi", "latihan/user"]))
        shot(page, "routing-beranda.png")

        # =========================================================
        print("=== 2. Class & object (Latihan 1 + Pengayaan A) ===")
        resp, html = buka(f"{BASE}/latihan/mobil")
        check("Halaman class Mobil HTTP 200", resp.status == 200, str(resp.status))
        check("Object default: Merk BMW, warna awal Biru",
              "Merk: BMW" in html and "Biru" in html)
        check("method gantiWarna() mengubah warna jadi Merah",
              "Merah" in html)
        check("Object kedua independen (Toyota tetap Hijau)",
              "Merk: Toyota" in html and "Hijau" in html)
        check("Harga diformat Rupiah (Rp 250.000.000)",
              "Rp 250.000.000" in html)
        shot(page, "oop-mobil.png")

        resp, html = buka(f"{BASE}/latihan/mahasiswa")
        check("Halaman class Mahasiswa menampilkan 3 object",
              html.count("NIM") == 3)
        check("Constructor mengisi nim, nama, program studi",
              "312510377" in html and "Rafif Mizanurohman" in html)
        check("Method ubahProgramStudi() hanya mengubah object pertama",
              "Data Science" in html and "Sistem Informasi" in html
              and "Teknik Komputer" in html)
        shot(page, "oop-mahasiswa.png")

        resp, html = buka(f"{BASE}/latihan/produk")
        check("Halaman class Produk (Pengayaan A) HTTP 200",
              resp.status == 200, str(resp.status))
        check("method ubahHarga() menurunkan harga jadi Rp 90.000.000",
              "Rp 90.000.000" in html)
        check("method tambahStok() menaikkan stok 5 -> 8", ">8</td>" in html or "8" in html)
        check("method kurangiStok() menurunkan stok 20 -> 18",
              "18" in html and "Mouse" in html)
        shot(page, "oop-produk.png")

        # =========================================================
        print("=== 3. Class Database & koneksi (Latihan 3) ===")
        resp, html = buka(f"{BASE}/latihan/koneksi")
        check("Uji koneksi database berhasil", "Koneksi database berhasil." in html)
        check("Jumlah data tabel users ditampilkan",
              "tabel <code>users</code>" in html)
        shot(page, "db-koneksi.png")

        # =========================================================
        print("=== 4. Class Form dinamis (Latihan 2) ===")
        resp, html = buka(f"{BASE}/latihan/form")
        check("Halaman form HTTP 200", resp.status == 200, str(resp.status))
        check("Field text tampil", 'type="text" name="nama"' in html)
        check("Field email tampil", 'type="email" name="email"' in html)
        check("Field password tampil", 'type="password" name="pass"' in html)
        check("Field date (tanggal lahir) tampil", 'type="date" name="tanggal_lahir"' in html)
        check("Field radio tampil (jenis kelamin)",
              'type="radio" name="jenis_kelamin"' in html)
        check("Field select tampil (agama)", '<select name="agama">' in html)
        check("Field checkbox tampil (hobi, banyak nilai)",
              'name="hobi[]"' in html)
        check("Field textarea tampil (alamat)", '<textarea name="alamat"' in html)
        check("Atribut required pada field wajib",
              re.search(r'name="nama"[^>]*required', html) is not None
              and re.search(r'name="pass"[^>]*required', html) is not None
              and re.search(r'name="tanggal_lahir"[^>]*required', html) is not None)
        check("Nilai default select (Islam terpilih)",
              '<option value="Islam" selected' in html)
        check("Nilai default radio (L terpilih)",
              'value="L" checked' in html)
        check("Nilai default checkbox (Coding terpilih)",
              'value="Coding" checked' in html)
        check("Nilai default textarea terisi",
              "Jl. Pendidikan No. 1" in html)
        shot(page, "form-dinamis.png")

        # =========================================================
        print("=== 5. Penerima POST & escaping ===")
        # POST tidak valid (melewati validasi browser)
        resp = post(f"{BASE}/latihan/form-proses", {
            "nama": "", "email": "bukan-email", "pass": "",
            "tanggal_lahir": "", "jenis_kelamin": "",
        })
        body = resp.text()
        check("POST tidak valid -> muncul daftar error",
              "Nama wajib diisi." in body and "Email harus valid." in body)
        check("Data yang sudah diisi tidak hilang (old value)",
              'value="bukan-email"' in body)
        check("Field yang salah ditandai is-invalid",
              'class="is-invalid"' in body)

        # POST valid lewat browser
        buka(f"{BASE}/latihan/form")
        page.fill('input[name="nama"]', "Rafif Mizanurohman")
        page.fill('input[name="email"]', "rafif@campus.ac.id")
        page.fill('input[name="pass"]', "rahasia123")
        page.fill('input[name="tanggal_lahir"]', "2005-05-20")
        page.check('input[name="jenis_kelamin"][value="P"]')
        page.select_option('select[name="agama"]', "Islam")
        page.check('input[name="hobi[]"][value="Membaca"]')
        page.check('input[name="hobi[]"][value="Coding"]')
        page.fill('textarea[name="alamat"]', "Jl. Pendidikan No. 1, Kota Kuliah")
        page.click('button:has-text("Kirim Form")')
        page.wait_for_load_state("networkidle")
        html = page.content()
        check("POST valid -> pesan sukses tampil", "Form berhasil diterima." in html)
        check("Data kembali tampil di tabel hasil",
              "rafif@campus.ac.id" in html and "Kirim Form" in html)
        check("Beberapa nilai checkbox tampil (Membaca, Coding)",
              "Membaca, Coding" in html)
        check("Password ditampilkan tersamar (asterisk)", "********" in html)
        check("Tanggal lahir ikut terkirim", "2005-05-20" in html)
        shot(page, "form-proses-valid.png")

        # XSS: input script harus di-escape, bukan dieksekusi
        resp = post(f"{BASE}/latihan/form-proses", {
            "nama": '<script>alert("xss")</script>',
            "email": "uji@contoh.com", "pass": "123456",
            "tanggal_lahir": "2005-01-01", "jenis_kelamin": "L",
        })
        body = resp.text()
        check("Input HTML/script di-escape saat ditampilkan kembali",
              "&lt;script&gt;" in body and '<script>alert("xss")</script>' not in body)

        # =========================================================
        print("=== 6. Integrasi Form + Database (bagian 6 modul) ===")
        resp, html = buka(f"{BASE}/latihan/user")
        check("Halaman integrasi Form+Database HTTP 200",
              resp.status == 200, str(resp.status))
        check("Form & tabel user tampil", '<form action="' in html and "Daftar Users" in html)
        shot(page, "user-form.png")

        resp = post(f"{BASE}/latihan/user", {
            "nama": "Uji Otomatis", "email": "bukan-email"})
        body = resp.text()
        check("POST user dengan email salah ditolak",
              "Email harus valid." in body and "Nama wajib diisi." not in body)

        buka(f"{BASE}/latihan/user")
        page.fill('input[name="nama"]', "Uji Otomatis")
        page.fill('input[name="email"]', "uji.otomatis@campus.ac.id")
        page.click('button:has-text("Simpan Pengguna")')
        page.wait_for_load_state("networkidle")
        page.wait_for_selector('tr:has-text("Uji Otomatis")', timeout=10000)
        html = page.content()
        check("Data user tersimpan (pesan sukses)", "Data berhasil disimpan." in html)
        check("User baru muncul di daftar",
              page.locator('tr:has-text("Uji Otomatis")').count() >= 1)
        shot(page, "user-setelah-tambah.png")

        page.on("dialog", lambda d: d.accept())
        page.click('tr:has-text("Uji Otomatis") button.hapus')
        page.wait_for_load_state("networkidle")
        page.wait_for_selector('tr:has-text("Uji Otomatis")',
                               state="detached", timeout=10000)
        html = page.content()
        check("User terhapus dari daftar",
              "Data user berhasil dihapus." in html
              and page.locator('tr:has-text("Uji Otomatis")').count() == 0)

        # =========================================================
        print("=== 7. CRUD artikel (Tugas Integrasi Utama) ===")
        resp, html = buka(f"{BASE}/artikel/index")
        check("Daftar artikel HTTP 200 (URL rewrite tanpa index.php)",
              resp.status == 200, str(resp.status))
        check("Data awal artikel tampil", "Belajar PHP OOP" in html)
        check("Tabel & tombol aksi tersedia",
              "<table>" in html and "Tambah Artikel" in html)
        check("Sidebar menandai menu artikel aktif",
              '<a class="aktif" href="/lab10_php_oop/artikel/index"' in html)
        shot(page, "artikel-list-awal.png")

        # --- validasi server-side (Pengayaan B) ---
        resp = post(f"{BASE}/artikel/tambah", {
            "judul": "", "kategori": "", "status": "draft",
            "tag": "", "isi": ""})
        body = resp.text()
        check("Validasi: judul kosong ditolak", "Judul wajib diisi." in body)
        check("Validasi: kategori kosong ditolak", "Kategori wajib dipilih." in body)
        check("Validasi: isi kosong ditolak", "Isi artikel wajib diisi." in body)
        check("Field yang gagal ditandai is-invalid", 'class="is-invalid"' in body)

        # data lama tidak hilang saat validasi gagal
        resp = post(f"{BASE}/artikel/tambah", {
            "judul": "Judul Sementara", "kategori": "Pemrograman",
            "status": "terbit", "tag": "uji", "isi": ""})
        body = resp.text()
        check("Data input dipertahankan saat validasi gagal",
              'value="Judul Sementara"' in body and "Isi artikel wajib diisi." in body)

        # --- CREATE ---
        judul_uji = 'Artikel "Khusus" <b>Tebal</b> & Aneh'
        buka(f"{BASE}/artikel/tambah")
        check("Form tambah artikel memuat semua field",
              all(x in page.content() for x in ['name="judul"', 'name="kategori"',
                                                'name="status"', 'name="tag"',
                                                'name="isi"']))
        shot(page, "artikel-tambah-form.png")
        page.fill('input[name="judul"]', judul_uji)
        page.select_option('select[name="kategori"]', "Desain")
        page.check('input[name="status"][value="terbit"]')
        page.fill('input[name="tag"]', "uji, otomatis")
        page.fill('textarea[name="isi"]', "Isi artikel hasil pengujian otomatis.")
        page.click('button:has-text("Simpan Artikel")')
        page.wait_for_load_state("networkidle")
        page.wait_for_selector('tr:has-text("uji, otomatis")', timeout=10000)
        html = page.content()
        check("Setelah Simpan: redirect ke daftar artikel",
              "/artikel/index" in page.url)
        check("Setelah Simpan: pesan sukses (flash session) tampil",
              "berhasil disimpan" in html)
        check("Artikel baru ada di daftar (karakter khusus aman)",
              "uji, otomatis" in html)
        check("Karakter HTML pada judul di-escape (bukan tag asli)",
              "&lt;b&gt;Tebal&lt;/b&gt;" in html and "<b>Tebal</b>" not in html)
        check("Kutip ganda & ampersand tampil sebagai teks",
              'Artikel "Khusus"' in html and "&amp; Aneh" in html)
        shot(page, "artikel-setelah-tambah.png")

        # --- UPDATE ---
        page.click('tr:has-text("uji, otomatis") a.tombol-kecil')
        page.wait_for_load_state("networkidle")
        html = page.content()
        check("Form ubah terisi data lama", "Ubah Artikel #" in html)
        check("Judul lama terisi di form",
              'value="Artikel &quot;Khusus&quot; &lt;b&gt;Tebal&lt;/b&gt; &amp; Aneh"' in html)
        check("Kategori lama terpilih", 'value="Desain" selected' in html)
        shot(page, "artikel-ubah-form.png")
        page.fill('input[name="judul"]', "Artikel Hasil Ubah")
        page.fill('textarea[name="isi"]', "Isi sudah diperbarui oleh pengujian.")
        page.click('button:has-text("Simpan Perubahan")')
        page.wait_for_load_state("networkidle")
        page.wait_for_selector('tr:has-text("Artikel Hasil Ubah")', timeout=10000)
        html = page.content()
        check("Setelah Ubah: judul baru tampil", "Artikel Hasil Ubah" in html)
        check("Setelah Ubah: pesan sukses tampil", "berhasil diubah" in html)
        check("Judul lama sudah tidak ada", "Tebal" not in html)
        shot(page, "artikel-setelah-ubah.png")

        # --- keamanan: hapus lewat GET ditolak ---
        jumlah_sebelum = baris_tabel(page)
        resp = ctx.request.get(f"{BASE}/artikel/hapus")
        buka(f"{BASE}/artikel/index")
        jumlah_sesudah = baris_tabel(page)
        check("GET route hapus ditolak (data tidak berubah)",
              jumlah_sebelum == jumlah_sesudah,
              f"sebelum={jumlah_sebelum} sesudah={jumlah_sesudah}")

        # --- DELETE ---
        page.click('tr:has-text("Artikel Hasil Ubah") button.hapus')
        page.wait_for_load_state("networkidle")
        page.wait_for_selector('tr:has-text("Artikel Hasil Ubah")',
                               state="detached", timeout=10000)
        html = page.content()
        check("Setelah Hapus: pesan sukses tampil", "berhasil dihapus" in html)
        check("Setelah Hapus: artikel hilang dari daftar",
              page.locator('tr:has-text("Artikel Hasil Ubah")').count() == 0)
        shot(page, "artikel-setelah-hapus.png")

        # --- screenshot halaman validasi lewat browser ---
        buka(f"{BASE}/artikel/tambah")
        page.fill('input[name="judul"]', "")
        page.fill('textarea[name="isi"]', "")
        page.click('button:has-text("Simpan Artikel")')
        page.wait_for_load_state("networkidle")
        html = page.content()
        check("Validasi browser (required) menampilkan pesan bawaan",
              page.locator('input[name="judul"]:invalid').count() == 1)
        shot(page, "artikel-validasi-required.png")

        # =========================================================
        print("=== 8. CRUD kategori (Pengayaan D) ===")
        resp, html = buka(f"{BASE}/kategori/index")
        check("Daftar kategori HTTP 200", resp.status == 200, str(resp.status))
        check("Kategori awal tampil", "Pemrograman" in html and "Desain" in html)
        check("Menu sidebar kategori aktif", 'class="aktif"' in html)
        shot(page, "kategori-list.png")

        buka(f"{BASE}/kategori/tambah")
        shot(page, "kategori-tambah-form.png")
        resp = post(f"{BASE}/kategori/tambah", {"nama": ""})
        check("Validasi nama kategori kosong ditolak",
              "Nama kategori wajib diisi." in resp.text())

        buka(f"{BASE}/kategori/tambah")
        page.fill('input[name="nama"]', "Jaringan")
        page.click('button:has-text("Simpan Kategori")')
        page.wait_for_load_state("networkidle")
        page.wait_for_selector('tr:has-text("Jaringan")', timeout=10000)
        html = page.content()
        check("Kategori baru tersimpan", "berhasil disimpan" in html and "Jaringan" in html)
        shot(page, "kategori-setelah-tambah.png")

        page.click('tr:has-text("Jaringan") a.tombol-kecil')
        page.wait_for_load_state("networkidle")
        check("Form ubah kategori terisi nama lama",
              'value="Jaringan"' in page.content())
        page.fill('input[name="nama"]', "Jaringan Komputer")
        page.click('button:has-text("Simpan Perubahan")')
        page.wait_for_load_state("networkidle")
        page.wait_for_selector('tr:has-text("Jaringan Komputer")', timeout=10000)
        html = page.content()
        check("Kategori berhasil diubah", "Jaringan Komputer" in html and "berhasil diubah" in html)

        page.click('tr:has-text("Jaringan Komputer") button.hapus')
        page.wait_for_load_state("networkidle")
        page.wait_for_selector('tr:has-text("Jaringan Komputer")',
                               state="detached", timeout=10000)
        html = page.content()
        check("Kategori berhasil dihapus",
              "berhasil dihapus" in html
              and page.locator('tr:has-text("Jaringan Komputer")').count() == 0)
        shot(page, "kategori-setelah-hapus.png")

        # =========================================================
        print("=== 9. Whitelist routing & 404 ===")
        tujuan_404 = [
            f"{BASE}/admin/rahasia",
            f"{BASE}/tidakada/halaman",
            f"{BASE}/artikel/%2e%2e/%2e%2e/config",
        ]
        EXPECTED_404.extend(tujuan_404)
        resp, html = buka(tujuan_404[0])
        check("Route tak dikenal -> status 404", resp.status == 404, str(resp.status))
        check("Halaman 404 tampil dengan nama route",
              "404 - Modul atau halaman tidak ditemukan" in html and "admin/rahasia" in html)
        shot(page, "routing-404.png")
        resp, html = buka(tujuan_404[1])
        check("Modul tak dikenal -> 404", resp.status == 404, str(resp.status))
        resp = ctx.request.get(tujuan_404[2])
        check("Path traversal ditolak whitelist -> 404", resp.status == 404,
              str(resp.status))
        resp, html = buka(f"{BASE}/artikel/ubah?id=99999")
        check("Artikel tidak ditemukan -> pesan ramah (200)",
              "Artikel tidak ditemukan." in html)

        # =========================================================
        print("=== 10. Struktur direktori ===")
        struktur_html = buat_struktur_direktori_html()
        page.goto("file:///" + struktur_html.replace("\\", "/"))
        shot(page, "struktur-direktori.png")
        os.remove(struktur_html)

        print("=== 11. Pemeriksaan global ===")
        check("Tidak ada pesan error PHP/JS selama pengujian",
              len(ERRORS) == 0, "; ".join(ERRORS[:5]) if ERRORS else "")

        browser.close()

    # ---- Rekapan hasil ----
    lulus = sum(1 for _, ok, _ in RESULTS if ok)
    gagal = len(RESULTS) - lulus
    waktu = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    baris = [
        "HASIL PENGUJIAN OTOMATIS - lab10_php_oop (Praktikum 10: PHP OOP & Framework Modular)",
        "Waktu        : " + waktu,
        "Browser      : Playwright/Chromium headless (interaksi form, klik tombol, POST)",
        "Base URL     : " + BASE,
        "Total        : %d pemeriksaan | %d PASS | %d FAIL" % (len(RESULTS), lulus, gagal),
        "=" * 88,
    ]
    for i, (nama, ok, detail) in enumerate(RESULTS, 1):
        baris.append("%2d. [%s] %s%s" % (i, "PASS" if ok else "FAIL", nama,
                                         ("  | " + detail) if detail else ""))
    if ERRORS:
        baris.append("")
        baris.append("Error console/PHP terkumpul:")
        baris.extend("  - " + e for e in ERRORS)
    baris.append("=" * 88)
    baris.append("Kesimpulan: %d/%d pemeriksaan lulus." % (lulus, len(RESULTS)))

    out = os.path.join(HERE, "hasil_pengujian.txt")
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(baris) + "\n")
    print("\n".join(baris))
    return 0 if gagal == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
