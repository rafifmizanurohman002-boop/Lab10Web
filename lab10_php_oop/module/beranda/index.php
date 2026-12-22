<?php
// module/beranda/index.php - halaman utama aplikasi modular
$pesanKoneksi = "";
try {
    $dbBeranda = new Database();
    // Praktikum 13: cukup COUNT(*) - tidak lagi mengambil seluruh baris
    // (termasuk kolom isi yang berat) hanya untuk menghitung jumlah.
    $jumlahArtikel = $dbBeranda->countArtikel();
    $jumlahKategori = count($dbBeranda->getAllKategori());
    $dbBeranda->close();
    $pesanKoneksi = "Koneksi database <code>latihan_oop</code> berhasil.";
} catch (Throwable $e) {
    error_log($e->getMessage());
    $pesanKoneksi = "Koneksi database gagal. Periksa config.php dan service MySQL.";
}
?>
<h2>Beranda</h2>
<p class="pesan-info"><?= $pesanKoneksi ?></p>

<div class="kartu">
    <h3>Ringkasan Data</h3>
    <table>
        <tr><th>Jumlah artikel</th><td><?= (int)$jumlahArtikel ?></td></tr>
        <tr><th>Jumlah kategori</th><td><?= (int)$jumlahKategori ?></td></tr>
    </table>
</div>

<div class="kartu">
    <h3>Alur Request Aplikasi</h3>
    <p>
        Browser &rarr; Apache + <code>.htaccess</code> (rewrite)
        &rarr; <code>index.php</code> (front controller / router)
        &rarr; template header &rarr; modul terpilih &rarr; template footer
        &rarr; response HTML.
    </p>
</div>

<div class="kartu">
    <h3>Struktur Aplikasi</h3>
    <table>
        <tr><th>index.php</th><td>Gerbang utama &amp; whitelist route</td></tr>
        <tr><th>config.php</th><td>Konfigurasi koneksi database</td></tr>
        <tr><th>class/</th><td>Class library: Form, Database, Mobil, Mahasiswa, Produk</td></tr>
        <tr><th>module/</th><td>Halaman/fitur: beranda, artikel, kategori, latihan</td></tr>
        <tr><th>template/</th><td>header, sidebar, footer (bersama)</td></tr>
        <tr><th>.htaccess</th><td>URL rewrite tanpa <code>index.php</code></td></tr>
    </table>
</div>
