<?php
// module/artikel/index.php - daftar artikel (Praktikum 13)
// Pagination & pencarian berbasis AJAX (Fetch API) sesuai Materi Tambahan.
// Server merender halaman 1 sebagai tampilan awal/fallback; setelah itu
// assets/js/artikel-list.js memperbarui daftar + navigasi tanpa reload penuh.
$perPage      = 10;
$daftar       = [];
$totalArtikel = 0;
$totalPages   = 0;
$errorArtikel = "";

try {
    $db = new Database();
    $totalArtikel = $db->countArtikel();
    $totalPages   = (int) ceil($totalArtikel / $perPage);
    $daftar       = $db->getArtikelPage("", $perPage, 0); // halaman 1, tanpa kata kunci
    $db->close();
} catch (Throwable $e) {
    error_log($e->getMessage());
    $errorArtikel = "Gagal membaca data artikel.";
}
?>
<h2>Daftar Artikel</h2>

<?php if ($errorArtikel !== ""): ?>
    <p class="pesan-error"><?= htmlspecialchars($errorArtikel, ENT_QUOTES, "UTF-8") ?></p>
<?php endif; ?>

<p>
    <a class="tombol" href="<?= BASE_URL ?>/artikel/tambah">Tambah Artikel</a>
    <a class="tombol" href="<?= BASE_URL ?>/kategori/index"
       style="background:#57606a">Daftar Kategori</a>
</p>

<div id="artikel-app"
     data-base-url="<?= htmlspecialchars(BASE_URL, ENT_QUOTES, "UTF-8") ?>">

    <label for="keyword">Cari artikel</label>
    <input
        type="search"
        id="keyword"
        placeholder="Ketik judul artikel..."
        autocomplete="off"
    >

    <p id="status" aria-live="polite">
        <?= (int)$totalArtikel ?> data tersimpan.
    </p>

    <table>
        <thead>
            <tr>
                <th>#</th><th>Judul</th><th>Kategori</th>
                <th>Status</th><th>Tag</th><th>Aksi</th>
            </tr>
        </thead>
        <tbody id="artikel-tbody">
        <?php foreach ($daftar as $row): ?>
            <tr>
                <td><?= (int)$row["id"] ?></td>
                <td><?= htmlspecialchars($row["judul"], ENT_QUOTES, "UTF-8") ?></td>
                <td><?= htmlspecialchars($row["kategori"], ENT_QUOTES, "UTF-8") ?></td>
                <td><?= htmlspecialchars($row["status"], ENT_QUOTES, "UTF-8") ?></td>
                <td><?= htmlspecialchars($row["tag"], ENT_QUOTES, "UTF-8") ?></td>
                <td>
                    <a class="tombol tombol-kecil"
                       href="<?= BASE_URL ?>/artikel/ubah?id=<?= (int)$row["id"] ?>">Ubah</a>
                    <form class="inline" method="post"
                          action="<?= BASE_URL ?>/artikel/hapus"
                          onsubmit="return confirm('Hapus artikel ini?');">
                        <input type="hidden" name="id" value="<?= (int)$row["id"] ?>">
                        <button class="hapus" type="submit">Hapus</button>
                    </form>
                </td>
            </tr>
        <?php endforeach; ?>
        <?php if (empty($daftar) && $errorArtikel === ""): ?>
            <tr><td colspan="6">Data tidak ditemukan.</td></tr>
        <?php endif; ?>
        </tbody>
    </table>

    <nav id="pagination" aria-label="Navigasi halaman">
        <?php if ($totalPages > 1): ?>
            <span> Halaman 1 dari <?= (int)$totalPages ?> (aktifkan JavaScript
            untuk navigasi &amp; pencarian AJAX) </span>
        <?php endif; ?>
    </nav>
</div>

<noscript>
    <p class="pesan-info">JavaScript nonaktif: daftar menampilkan halaman 1
    tanpa pencarian. Aktifkan JavaScript untuk pagination dan pencarian AJAX.</p>
</noscript>

<script src="<?= BASE_URL ?>/assets/js/artikel-list.js"></script>
