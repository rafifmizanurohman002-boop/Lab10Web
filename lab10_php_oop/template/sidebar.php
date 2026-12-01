<!-- template/sidebar.php -->
<nav class="sidebar">
    <h3>Menu</h3>
    <ul>
        <li><a class="<?= $aktif === 'beranda/index' ? 'aktif' : '' ?>"
               href="<?= BASE_URL ?>/beranda/index">Beranda</a></li>
    </ul>

    <h3>CRUD (Modul)</h3>
    <ul>
        <li><a class="<?= $aktif === 'artikel/index' ? 'aktif' : '' ?>"
               href="<?= BASE_URL ?>/artikel/index">Daftar Artikel</a></li>
        <li><a class="<?= $aktif === 'artikel/tambah' ? 'aktif' : '' ?>"
               href="<?= BASE_URL ?>/artikel/tambah">Tambah Artikel</a></li>
        <li><a class="<?= $aktif === 'kategori/index' ? 'aktif' : '' ?>"
               href="<?= BASE_URL ?>/kategori/index">Daftar Kategori</a></li>
        <li><a class="<?= $aktif === 'kategori/tambah' ? 'aktif' : '' ?>"
               href="<?= BASE_URL ?>/kategori/tambah">Tambah Kategori</a></li>
    </ul>

    <h3>Latihan OOP</h3>
    <ul>
        <li><a class="<?= $aktif === 'latihan/mobil' ? 'aktif' : '' ?>"
               href="<?= BASE_URL ?>/latihan/mobil">Class Mobil</a></li>
        <li><a class="<?= $aktif === 'latihan/mahasiswa' ? 'aktif' : '' ?>"
               href="<?= BASE_URL ?>/latihan/mahasiswa">Class Mahasiswa</a></li>
        <li><a class="<?= $aktif === 'latihan/produk' ? 'aktif' : '' ?>"
               href="<?= BASE_URL ?>/latihan/produk">Class Produk</a></li>
        <li><a class="<?= $aktif === 'latihan/form' ? 'aktif' : '' ?>"
               href="<?= BASE_URL ?>/latihan/form">Form Dinamis</a></li>
        <li><a class="<?= $aktif === 'latihan/form-proses' ? 'aktif' : '' ?>"
               href="<?= BASE_URL ?>/latihan/form-proses">Hasil Form (POST)</a></li>
        <li><a class="<?= $aktif === 'latihan/koneksi' ? 'aktif' : '' ?>"
               href="<?= BASE_URL ?>/latihan/koneksi">Koneksi Database</a></li>
        <li><a class="<?= $aktif === 'latihan/user' ? 'aktif' : '' ?>"
               href="<?= BASE_URL ?>/latihan/user">Form + Database</a></li>
    </ul>
</nav>
