#!/usr/bin/env python3
"""
ukur_performa.py - Pengukuran performa halaman aplikasi lab10_php_oop
(Praktikum 13 Praktik D - audit performa sebelum/sesudah optimasi).

Mengukur: jumlah request, total transferred size, resource terbesar,
request paling lambat, waktu DOMContentLoaded & load (3 kali, median).

Cara pakai (Apache + MySQL aktif, proyek ter-deploy di htdocs):
    python ukur_performa.py <nama_file_hasil.txt>
"""
import os
import sys
import statistics
from playwright.sync_api import sync_playwright

BASE = "http://localhost/lab10_php_oop"
HALAMAN = [
    ("Halaman 1 - Beranda (beranda/index)", f"{BASE}/beranda/index"),
    ("Halaman 2 - Daftar Artikel (artikel/index)", f"{BASE}/artikel/index"),
]
ULANG = 3


def ukur_satu(page, url):
    """Buka halaman sekali, kembalikan metrik."""
    info = {"encoding": [], "count": 0}

    def on_response(r):
        info["count"] += 1
        ce = r.headers.get("content-encoding", "")
        if ce:
            info["encoding"].append(ce)

    page.on("response", on_response)
    resp = page.goto(url, wait_until="networkidle")
    page.wait_for_timeout(300)

    data = page.evaluate("""() => {
        const nav = performance.getEntriesByType('navigation')[0] || {};
        const res = performance.getEntriesByType('resource').map(r => ({
            name: r.name.split('/').pop().split('?')[0],
            transfer: r.transferSize || 0,
            durasi: Math.round(r.responseEnd)
        }));
        return {
            dcl: Math.round(nav.domContentLoadedEventEnd || 0),
            load: Math.round(nav.loadEventEnd || 0),
            navTransfer: nav.transferSize || 0,
            res
        };
    }""")
    page.remove_listener("response", on_response)

    semua = res = data["res"]
    total_transfer = data["navTransfer"] + sum(r["transfer"] for r in semua)
    terbesar = max(semua, key=lambda r: r["transfer"], default={"name": "-", "transfer": 0})
    terlambat = max(semua, key=lambda r: r["durasi"], default={"name": "-", "durasi": 0})
    return {
        "status": resp.status,
        "jumlah_request": info["count"],
        "total_transfer": total_transfer,
        "resource_terbesar": terbesar,
        "resource_terlambat": terlambat,
        "dcl": data["dcl"],
        "load": data["load"],
        "gzip": bool(info["encoding"]),
    }


def main():
    hasil_nama = sys.argv[1] if len(sys.argv) > 1 else "hasil_performa.txt"
    keluaran = os.path.join(os.path.dirname(os.path.abspath(__file__)), hasil_nama)
    baris = []

    with sync_playwright() as p:
        browser = p.chromium.launch()
        for judul, url in HALAMAN:
            runs = []
            for _ in range(ULANG):
                ctx = browser.new_context()          # konteks baru = tanpa cache
                pg = ctx.new_page()
                runs.append(ukur_satu(pg, url))
                ctx.close()

            med = lambda key: int(statistics.median(r[key] for r in runs))
            gzip_ada = any(r["gzip"] for r in runs)
            terbesar = max(runs, key=lambda r: r["resource_terbesar"]["transfer"])["resource_terbesar"]
            terlambat = max(runs, key=lambda r: r["resource_terlambat"]["durasi"])["resource_terlambat"]

            baris.append(judul)
            baris.append(f"  URL                     : {url}")
            baris.append(f"  Jumlah request          : {med('jumlah_request')}")
            baris.append(f"  Transferred size (total): {med('total_transfer'):,} bytes".replace(",", "."))
            baris.append(f"  Resource paling besar   : {terbesar['name']} ({terbesar['transfer']:,} bytes)".replace(",", "."))
            baris.append(f"  Request paling lambat   : {terlambat['name']} ({terlambat['durasi']} ms)")
            baris.append(f"  DOMContentLoaded        : {med('dcl')} ms")
            baris.append(f"  Load event              : {med('load')} ms")
            baris.append(f"  Kompresi (gzip/br)      : {'YA' if gzip_ada else 'TIDAK'}")
            baris.append(f"  Status HTTP             : {runs[0]['status']}")
            baris.append("")

    teks = "\n".join(baris)
    with open(keluaran, "w", encoding="utf-8") as f:
        f.write(teks + "\n")
    print(teks)
    print(f"\nHasil disimpan ke {hasil_nama} (median dari {ULANG} kali pengukuran).")


if __name__ == "__main__":
    main()
