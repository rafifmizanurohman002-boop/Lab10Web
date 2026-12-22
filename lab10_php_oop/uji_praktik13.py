#!/usr/bin/env python3
"""
uji_praktik13.py - Pengujian Praktikum 13:
Testing, Debugging, Evaluasi Performa dan Usability
(+ Materi Tambahan: Pagination & Pencarian Data Berbasis AJAX)

Mencakup:
  A. Test case fungsional TC-01 s.d. TC-13  (hasil aktual + status + bukti)
  B. Pengujian fitur AJAX  AJ-01 s.d. AJ-09 (pagination, pencarian, debounce,
     request gagal, input tidak valid / di luar rentang)
  C. Rekaman environment pengujian

Cara pakai (Apache + MySQL aktif, proyek ter-deploy di htdocs):
    python uji_praktik13.py
"""
import os
import re
import platform
import datetime
import urllib.parse
from playwright.sync_api import sync_playwright

BASE = "http://localhost/lab10_php_oop"
HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.join(HERE, "screenshots")
os.makedirs(SHOTS, exist_ok=True)

RESULTS = []          # (id, nama, hasil_aktual, status, bukti)
CONSOLE_ERRORS = []   # error JS di luar yang diharapkan
EXPECTED_CONSOLE = [] # pola error yang memang disengaja (AJ-08)
EXPECTED_URL_ERR = [  # URL yang memang sengaja dibuat gagal (404/abort)
    "favicon", "admin/rahasia", "%2e%2e",
]
EXPECT_AJ08_ERR = [False]  # True selama pengujian request gagal (AJ-08)


def check(id_tc, nama, kondisi, hasil, bukti="-", status_fail="FAIL"):
    ok = bool(kondisi)
    status = "PASS" if ok else status_fail
    RESULTS.append((id_tc, nama, hasil, status, bukti))
    print(f"{status:13s} {id_tc} {nama} | {hasil}")
    return ok


def skip(id_tc, nama, alasan):
    RESULTS.append((id_tc, nama, alasan, "TIDAK RELEVAN", "-"))
    print(f"TIDAK RELEVAN {id_tc} {nama} | {alasan}")


def shot(page, nama):
    page.screenshot(path=os.path.join(SHOTS, nama), full_page=True)
    print("      screenshot ->", nama)


def jumlah_data_api(request):
    """Jumlah total artikel lewat endpoint JSON (untuk pembanding)."""
    resp = request.get(f"{BASE}/api/artikel-list.php?page=1")
    return resp.json()["pagination"]["total"]


def main():
    waktu_mulai = datetime.datetime.now()
    browser_info = ""

    with sync_playwright() as p:
        browser = p.chromium.launch()
        browser_info = f"Playwright/Chromium {browser.version}"
        page = browser.new_page(viewport={"width": 1280, "height": 900})
        ctx = page.context

        # ---- pemantau console --------------------------------------
        def on_console(m):
            if m.type != "error":
                return
            teks = m.text
            lokasi = (m.location or {}).get("url", "")
            if any(re.search(pol, teks) for pol in EXPECTED_CONSOLE):
                return
            if any(x in teks or x in lokasi for x in EXPECTED_URL_ERR):
                return
            if EXPECT_AJ08_ERR[0] and "artikel-list.php" in lokasi:
                return  # AJ-08: endpoint sengaja di-abort
            CONSOLE_ERRORS.append(teks + (" @ " + lokasi if lokasi else ""))

        page.on("console", on_console)
        page.on("pageerror", lambda e: CONSOLE_ERRORS.append(str(e)))

        page.on("dialog", lambda d: d.accept())  # konfirmasi hapus selalu diterima

        def post(url, data):
            return ctx.request.post(
                url,
                data=urllib.parse.urlencode(data),
                headers={"content-type": "application/x-www-form-urlencoded"},
            )

        def buka(url, tunggu_status=False):
            resp = page.goto(url, wait_until="networkidle")
            if tunggu_status:
                page.wait_for_function(
                    "() => { const s = document.getElementById('status');"
                    " return s && s.textContent.indexOf('Memuat') === -1; }",
                    timeout=10000)
            return resp

        def baris_daftar():
            return page.locator("#artikel-tbody tr").count()

        def teks_status():
            el = page.locator("#status")
            return el.text_content().strip() if el.count() else ""

        def label_halaman():
            nav = page.locator("#pagination")
            if nav.count() == 0:
                return ""
            txt = nav.text_content().strip()
            return txt

        def id_pertama():
            return page.locator("#artikel-tbody tr").first.locator("td").first.text_content().strip()

        # =========================================================
        print("=== A. TEST CASE FUNGSIONAL (TC-01 s.d. TC-13) ===")

        # --- TC-01: halaman beranda + ringkasan data konsisten ---
        resp = buka(f"{BASE}/beranda/index")
        html = page.content()
        m = re.search(r"Jumlah artikel</th><td>(\d+)</td>", html)
        jumlah_beranda = int(m.group(1)) if m else -1
        jumlah_api = jumlah_data_api(ctx.request)
        check("TC-01", "Beranda tampil & ringkasan jumlah artikel konsisten",
              resp.status == 200 and "Koneksi database" in html
              and "berhasil" in html and jumlah_beranda == jumlah_api,
              f"HTTP {resp.status}; jumlah artikel di beranda={jumlah_beranda}, "
              f"di API={jumlah_api}",
              "p13-tc01-beranda.png")
        shot(page, "p13-tc01-beranda.png")

        # --- TC-02: validasi form (field wajib kosong) ---
        sebelum = jumlah_data_api(ctx.request)
        resp = post(f"{BASE}/artikel/tambah", {
            "judul": "", "kategori": "", "status": "draft", "tag": "", "isi": ""})
        body = resp.text()
        sesudah = jumlah_data_api(ctx.request)
        check("TC-02", "Validasi form menolak field wajib kosong",
              "Judul wajib diisi." in body and "Kategori wajib dipilih." in body
              and "Isi artikel wajib diisi." in body and sebelum == sesudah,
              f"3 pesan validasi tampil; data tidak tersimpan "
              f"(sebelum={sebelum}, sesudah={sesudah})",
              "p13-tc02-validasi.png")
        # bukti tampilan pesan validasi di browser (melewati validasi required)
        buka(f"{BASE}/artikel/tambah")
        try:
            with page.expect_navigation(wait_until="networkidle"):
                page.evaluate("""() => {
                    const f = document.querySelector('form');
                    f.noValidate = true;
                    f.requestSubmit();
                }""")
        except Exception:
            page.wait_for_load_state("networkidle")
        check("TC-02b", "Pesan validasi server tampil di halaman form",
              "Judul wajib diisi." in page.content(),
              "error-list tampil di atas form", "p13-tc02-validasi.png")
        shot(page, "p13-tc02-validasi.png")

        # --- TC-03: CREATE artikel valid ---
        buka(f"{BASE}/artikel/tambah")
        page.fill('input[name="judul"]', "TC03 Artikel Uji Praktikum 13")
        page.select_option('select[name="kategori"]', "Pemrograman")
        page.check('input[name="status"][value="terbit"]')
        page.fill('input[name="tag"]', "tc03, uji")
        page.fill('textarea[name="isi"]', "Isi artikel hasil test case TC-03.")
        page.click('button:has-text("Simpan Artikel")')
        page.wait_for_load_state("networkidle")
        page.wait_for_selector('tr:has-text("TC03 Artikel Uji Praktikum 13")',
                               timeout=10000)
        html = page.content()
        check("TC-03", "Create: artikel baru tersimpan & muncul di daftar",
              "/artikel/index" in page.url and "berhasil disimpan" in html,
              "redirect ke daftar + pesan sukses + baris baru tampil",
              "p13-tc03-create.png")
        shot(page, "p13-tc03-create.png")

        # --- TC-04: UPDATE artikel ---
        page.click('tr:has-text("TC03 Artikel Uji Praktikum 13") a.tombol-kecil')
        page.wait_for_load_state("networkidle")
        page.fill('input[name="judul"]', "TC03 Hasil Ubah Praktikum 13")
        page.fill('textarea[name="isi"]', "Isi sudah diubah oleh TC-04.")
        page.click('button:has-text("Simpan Perubahan")')
        page.wait_for_load_state("networkidle")
        page.wait_for_selector('tr:has-text("TC03 Hasil Ubah Praktikum 13")',
                               timeout=10000)
        html = page.content()
        check("TC-04", "Update: perubahan tersimpan & ditampilkan",
              "berhasil diubah" in html
              and "TC03 Artikel Uji Praktikum 13" not in html,
              "judul lama tergantikan, pesan sukses tampil",
              "p13-tc04-update.png")
        shot(page, "p13-tc04-update.png")

        # --- TC-05: DELETE artikel (dengan konfirmasi) ---
        page.click('tr:has-text("TC03 Hasil Ubah Praktikum 13") button.hapus')
        page.wait_for_load_state("networkidle")
        page.wait_for_selector('tr:has-text("TC03 Hasil Ubah Praktikum 13")',
                               state="detached", timeout=10000)
        html = page.content()
        check("TC-05", "Delete: artikel terhapus dari daftar",
              "berhasil dihapus" in html
              and page.locator('tr:has-text("TC03 Hasil Ubah Praktikum 13")').count() == 0,
              "konfirmasi diterima, baris hilang, pesan sukses tampil",
              "p13-tc05-delete.png")
        shot(page, "p13-tc05-delete.png")

        # --- TC-06: hapus lewat GET ditolak (keamanan) ---
        sebelum = jumlah_data_api(ctx.request)
        resp = ctx.request.get(f"{BASE}/artikel/hapus")
        sesudah = jumlah_data_api(ctx.request)
        buka(f"{BASE}/artikel/hapus")
        html = page.content()
        check("TC-06", "Keamanan: route hapus menolak GET",
              sebelum == sesudah and sebelum > 0
              and "harus melalui tombol hapus" in html,
              f"data tidak berubah (sebelum={sebelum}, sesudah={sesudah}); "
              f"GET dialihkan dengan pesan penolakan",
              "p13-tc06-get-ditolak.png")
        shot(page, "p13-tc06-get-ditolak.png")

        # --- TC-07: route tak dikenal -> 404 ---
        resp = page.goto(f"{BASE}/admin/rahasia", wait_until="networkidle")
        html = page.content()
        check("TC-07", "Routing whitelist: route tak dikenal -> 404",
              resp.status == 404
              and "404 - Modul atau halaman tidak ditemukan" in html,
              f"HTTP {resp.status} + halaman 404 tampil",
              "p13-tc07-404.png")
        shot(page, "p13-tc07-404.png")

        # --- TC-08: path traversal ditolak ---
        resp = ctx.request.get(f"{BASE}/artikel/%2e%2e/%2e%2e/config")
        check("TC-08", "Keamanan: path traversal ditolak whitelist",
              resp.status == 404,
              f"HTTP {resp.status} untuk path traversal",
              "catatan pada laporan")

        # --- TC-09: XSS - input script di-escape ---
        buka(f"{BASE}/artikel/tambah")
        script_judul = '<script>alert("xss")</script>'
        page.fill('input[name="judul"]', script_judul)
        page.select_option('select[name="kategori"]', "Desain")
        page.fill('textarea[name="isi"]', "Isi uji XSS TC-09.")
        page.click('button:has-text("Simpan Artikel")')
        page.wait_for_load_state("networkidle")
        page.wait_for_selector("td:has-text('alert')", timeout=10000)
        html = page.content()
        aman = ("&lt;script&gt;" in html
                and '<script>alert("xss")</script>' not in html
                and page.locator("script:has-text('alert(\"xss\")')").count() == 0)
        check("TC-09", "Keamanan: input <script> di-escape saat ditampilkan",
              aman,
              "script tampil sebagai teks, tidak dieksekusi",
              "p13-tc09-xss.png")
        shot(page, "p13-tc09-xss.png")
        # bersihkan data uji XSS
        page.click('tr:has-text("alert") button.hapus')
        page.wait_for_load_state("networkidle")
        page.wait_for_selector('tr:has-text("alert")', state="detached", timeout=10000)

        # --- TC-10: CRUD kategori ---
        sebelum = jumlah_data_api(ctx.request)  # koneksi tetap teruji via beranda
        buka(f"{BASE}/kategori/tambah")
        page.fill('input[name="nama"]', "Kategori Uji P13")
        page.click('button:has-text("Simpan Kategori")')
        page.wait_for_load_state("networkidle")
        page.wait_for_selector('tr:has-text("Kategori Uji P13")', timeout=10000)
        ok1 = "berhasil disimpan" in page.content()
        page.click('tr:has-text("Kategori Uji P13") a.tombol-kecil')
        page.wait_for_load_state("networkidle")
        page.fill('input[name="nama"]', "Kategori Uji P13 Diubah")
        page.click('button:has-text("Simpan Perubahan")')
        page.wait_for_load_state("networkidle")
        page.wait_for_selector('tr:has-text("Kategori Uji P13 Diubah")', timeout=10000)
        ok2 = "berhasil diubah" in page.content()
        resp = post(f"{BASE}/kategori/tambah", {"nama": ""})
        ok3 = "Nama kategori wajib diisi." in resp.text()
        page.click('tr:has-text("Kategori Uji P13 Diubah") button.hapus')
        page.wait_for_load_state("networkidle")
        page.wait_for_selector('tr:has-text("Kategori Uji P13 Diubah")',
                               state="detached", timeout=10000)
        ok4 = "berhasil dihapus" in page.content()
        check("TC-10", "CRUD kategori + validasi nama kosong",
              ok1 and ok2 and ok3 and ok4,
              "tambah/ubah/hapus berhasil; nama kosong ditolak",
              "p13-tc10-kategori.png")
        shot(page, "p13-tc10-kategori.png")

        # --- TC-11: API berhasil (parameter valid) ---
        resp = ctx.request.get(f"{BASE}/api/artikel-list.php?q=&page=1")
        data = resp.json()
        ct = resp.headers.get("content-type", "")
        ok = (resp.status == 200 and "application/json" in ct
              and data.get("success") is True
              and isinstance(data.get("data"), list)
              and len(data["data"]) == 10
              and set(data["pagination"]) == {"current_page", "per_page",
                                              "total", "total_pages"})
        check("TC-11", "API berhasil: status & format JSON sesuai",
              ok,
              f"HTTP {resp.status}, content-type={ct.split(';')[0]}, "
              f"{len(data['data'])} data/halaman",
              "p13-tc11-api-ok.png")
        buka(f"{BASE}/api/artikel-list.php?q=&page=1")
        shot(page, "p13-tc11-api-ok.png")

        # --- TC-12: API gagal / input tidak valid ---
        r1 = ctx.request.get(f"{BASE}/api/artikel-list.php?page=abc").json()
        r2 = ctx.request.get(f"{BASE}/api/artikel-list.php?page=999").json()
        r3 = ctx.request.get(f"{BASE}/api/artikel-list.php?per_page=999").json()
        teks_gabung = str(r1) + str(r2) + str(r3)
        bocor = any(x in teks_gabung.lower()
                    for x in ["fatal error", "stack trace", "mysqli", "select "])
        ok = (r1["success"] and r1["pagination"]["current_page"] == 1
              and r2["success"]
              and r2["pagination"]["current_page"] == r2["pagination"]["total_pages"]
              and r3["pagination"]["per_page"] == 10
              and not bocor)
        check("TC-12", "API gagal/input tidak valid ditangani tanpa bocor detail",
              ok,
              "page=abc -> 1; page=999 -> di-clamp ke halaman terakhir; "
              "per_page=999 -> 10; tidak ada detail internal",
              "p13-tc12-api-invalid.png")
        buka(f"{BASE}/api/artikel-list.php?page=999")
        shot(page, "p13-tc12-api-invalid.png")

        # --- TC-13: autentikasi (fitur tidak ada di proyek) ---
        skip("TC-13", "Login valid / tidak valid / akses tanpa sesi / logout",
             "Aplikasi Lab10Web (Praktikum 10) tidak memiliki fitur "
             "autentikasi/sesi/login; seluruh halaman terbuka untuk semua "
             "pengunjung. Tidak diuji agar tidak dinyatakan PASS tanpa fitur.")

        # =========================================================
        print("=== B. PENGUJIAN FITUR AJAX - PAGINATION & PENCARIAN (AJ-01 s.d. AJ-09) ===")

        # --- AJ-01: halaman pertama ---
        buka(f"{BASE}/artikel/index", tunggu_status=True)
        rows = baris_daftar()
        label = label_halaman()
        check("AJ-01", "Halaman pertama: maks 10 data + info halaman benar",
              rows == 10 and "Halaman 1 dari 7" in label
              and teks_status().endswith("data ditemukan."),
              f"{rows} baris; label='{label}'; status='{teks_status()}'",
              "p13-aj01-halaman-1.png")
        shot(page, "p13-aj01-halaman-1.png")

        # --- AJ-02: halaman berikutnya tanpa reload penuh ---
        page.evaluate("window.__tandaUjiNoReload = 1")
        id_sebelum = id_pertama()
        page.click('#pagination button:has-text("Berikutnya")')
        page.wait_for_function(
            "() => document.getElementById('pagination').textContent"
            ".indexOf('Halaman 2 ') !== -1", timeout=10000)
        id_sesudah = id_pertama()
        no_reload = page.evaluate("window.__tandaUjiNoReload === 1")
        check("AJ-02", "Tombol Berikutnya: pindah halaman tanpa reload penuh",
              id_sebelum != id_sesudah and no_reload and baris_daftar() == 10,
              f"id {id_sebelum} -> {id_sesudah}; penanda halaman tetap ada "
              f"(tidak ada reload)",
              "p13-aj02-halaman-2.png")
        shot(page, "p13-aj02-halaman-2.png")

        # --- AJ-03: halaman sebelumnya ---
        page.click('#pagination button:has-text("Sebelumnya")')
        page.wait_for_function(
            "() => document.getElementById('pagination').textContent"
            ".indexOf('Halaman 1 ') !== -1", timeout=10000)
        check("AJ-03", "Tombol Sebelumnya: kembali ke halaman awal",
              id_pertama() == id_sebelum,
              f"kembali ke id {id_pertama()}", "p13-aj03-kembali.png")
        shot(page, "p13-aj03-kembali.png")

        # --- AJ-04: pencarian cocok ---
        page.fill("#keyword", "Pagination 07")
        page.wait_for_function(
            "() => document.getElementById('status').textContent"
            ".indexOf('Memuat') === -1 && document.getElementById('status')"
            ".textContent.indexOf('1 data') !== -1", timeout=10000)
        isi_baris = page.locator("#artikel-tbody tr").first.text_content()
        check("AJ-04", "Pencarian cocok: hanya data yang sesuai ditampilkan",
              baris_daftar() == 1 and "Pagination 07" in isi_baris
              and "1 data ditemukan." in teks_status(),
              f"{baris_daftar()} baris; status='{teks_status()}'",
              "p13-aj04-pencarian-cocok.png")
        shot(page, "p13-aj04-pencarian-cocok.png")

        # --- AJ-05: pencarian tidak cocok ---
        page.fill("#keyword", "zzqqxx99")
        page.wait_for_function(
            "() => document.getElementById('status').textContent"
            ".indexOf('0 data') !== -1", timeout=10000)
        html = page.content()
        check("AJ-05", "Pencarian tidak cocok: pesan 'Data tidak ditemukan'",
              "Data tidak ditemukan." in html and "0 data ditemukan." in teks_status(),
              f"status='{teks_status()}'", "p13-aj05-pencarian-kosong.png")
        shot(page, "p13-aj05-pencarian-kosong.png")

        # --- AJ-06: pencarian dari halaman akhir -> reset ke halaman 1 ---
        page.fill("#keyword", "")
        page.wait_for_function(
            "() => document.getElementById('pagination').textContent"
            ".indexOf('Halaman 1 ') !== -1", timeout=10000)
        for hal in range(2, 8):  # maju sampai halaman 7 (halaman terakhir)
            page.click('#pagination button:has-text("Berikutnya")')
            page.wait_for_function(
                "(h) => document.getElementById('pagination').textContent"
                ".indexOf('Halaman ' + h + ' ') !== -1",
                arg=hal, timeout=10000)
        di_halaman_akhir = label_halaman()

        permintaan = []
        page.on("request", lambda r: permintaan.append(r.url)
                if "artikel-list.php" in r.url else None)
        page.fill("#keyword", "Pagination 07")
        page.wait_for_function(
            "() => document.getElementById('status').textContent"
            ".indexOf('1 data') !== -1", timeout=10000)
        label_akhir = label_halaman()
        url_req = permintaan[-1] if permintaan else ""
        check("AJ-06", "Kata kunci berubah di halaman akhir -> request halaman 1",
              "Halaman 7 dari 7" in di_halaman_akhir
              and "Halaman 7" not in label_akhir
              and "page=1" in url_req and "q=Pagination" in url_req
              and baris_daftar() == 1,
              f"sebelum='{di_halaman_akhir.strip()}'; sesudah label="
              f"'{label_akhir.strip() or '(kosong - hanya 1 halaman)'}'; "
              f"request terakhir = ...{url_req.split('?')[-1]}",
              "p13-aj06-reset-halaman.png")
        shot(page, "p13-aj06-reset-halaman.png")

        # --- AJ-07: kata kunci dihapus -> seluruh data kembali ---
        page.fill("#keyword", "")
        page.wait_for_function(
            "() => document.getElementById('pagination').textContent"
            ".indexOf('Halaman 1 ') !== -1", timeout=10000)
        check("AJ-07", "Input kosong: seluruh data tampil kembali + pagination",
              baris_daftar() == 10 and "62 data ditemukan." in teks_status()
              and "Halaman 1 dari 7" in label_halaman(),
              f"{baris_daftar()} baris; status='{teks_status()}'",
              "p13-aj07-input-kosong.png")
        shot(page, "p13-aj07-input-kosong.png")

        # --- AJ-08: request gagal (server/endpoint tidak terjangkau) ---
        EXPECTED_CONSOLE.append("Failed to fetch")
        EXPECT_AJ08_ERR[0] = True
        page.route("**/api/artikel-list.php*", lambda route: route.abort())
        page.fill("#keyword", "gagal")
        page.wait_for_function(
            "() => document.getElementById('status').textContent"
            ".indexOf('kesalahan') !== -1", timeout=10000)
        ok1 = "Data gagal dimuat." in page.content()
        ok2 = page.locator("#pagination button").count() == 0
        # aplikasi tetap dapat dipakai setelah jaringan pulih
        page.unroute("**/api/artikel-list.php*")
        page.fill("#keyword", "Pagination 07")
        page.wait_for_function(
            "() => document.getElementById('status').textContent"
            ".indexOf('1 data') !== -1", timeout=10000)
        ok3 = baris_daftar() == 1
        check("AJ-08", "Request gagal: pesan ramah, aplikasi tidak crash & pulih",
              ok1 and ok2 and ok3,
              f"pesan error tampil={ok1}, pagination dikosongkan={ok2}, "
              f"pulih setelah request berhasil={ok3}",
              "p13-aj08-request-gagal.png")
        shot(page, "p13-aj08-request-gagal.png")
        EXPECTED_CONSOLE.clear()
        EXPECT_AJ08_ERR[0] = False

        # --- AJ-09: debounce membatasi jumlah request ---
        page.fill("#keyword", "")
        page.wait_for_timeout(800)  # biarkan permintaan awal selesai
        hitung = {"n": 0}

        def hitung_request(r):
            if "artikel-list.php" in r.url:
                hitung["n"] += 1

        page.on("request", hitung_request)
        page.type("#keyword", "pagination", delay=30)   # ketik cepat
        page.wait_for_timeout(1200)                      # tunggu jeda debounce
        page.remove_listener("request", hitung_request)
        check("AJ-09", "Debounce 350 ms: ketik cepat hanya memicu 1 request",
              hitung["n"] == 1,
              f"{hitung['n']} request untuk 10 huruf (tanpa debounce ~10 request)",
              "p13-aj09-debounce.png")
        shot(page, "p13-aj09-debounce.png")

        # =========================================================
        print("=== C. LINGKUNGAN & KESELURUHAN ===")

        err_bersih = len(CONSOLE_ERRORS) == 0
        check("TC-14", "Tidak ada error JavaScript/PHP selama pengujian",
              err_bersih,
              "console bersih" if err_bersih else "; ".join(CONSOLE_ERRORS[:3]),
              "catatan pada laporan")

        browser.close()

    # ---- Rekapan hasil ----
    lulus = sum(1 for r in RESULTS if r[3] == "PASS")
    gagal = sum(1 for r in RESULTS if r[3] == "FAIL")
    tidak_relevan = sum(1 for r in RESULTS if r[3] == "TIDAK RELEVAN")
    selesai = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    baris = [
        "HASIL PENGUJIAN PRAKTIKUM 13 - lab10_php_oop",
        "Testing, Debugging, Evaluasi Performa dan Usability",
        "+ Materi Tambahan: Pagination & Pencarian Data Berbasis AJAX",
        "=" * 96,
        f"Waktu mulai   : {waktu_mulai.strftime('%Y-%m-%d %H:%M:%S')}",
        f"Waktu selesai : {selesai}",
        f"Browser       : {browser_info} (headless)",
        f"Sistem        : {platform.platform()}",
        f"Server        : Apache (XAMPP) + MySQL/MariaDB, base URL {BASE}",
        f"Total         : {len(RESULTS)} test case | {lulus} PASS | "
        f"{gagal} FAIL | {tidak_relevan} TIDAK RELEVAN",
        "=" * 96,
        f"{'ID':8s}{'Status':16s}{'Nama test case':58s}Hasil aktual / bukti",
        "-" * 96,
    ]
    for id_tc, nama, hasil, status, bukti in RESULTS:
        baris.append(f"{id_tc:8s}{status:16s}{nama:58s}{hasil}  [bukti: {bukti}]")
    if CONSOLE_ERRORS:
        baris.append("")
        baris.append("Error console:")
        baris.extend("  - " + e for e in CONSOLE_ERRORS)
    baris.append("=" * 96)
    baris.append(f"Kesimpulan: {lulus}/{len(RESULTS) - tidak_relevan} test case lulus, "
                 f"{tidak_relevan} tidak relevan (fitur tidak tersedia).")

    out = os.path.join(HERE, "hasil_pengujian_praktik13.txt")
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(baris) + "\n")
    print("\n".join(baris))
    return 0 if gagal == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
