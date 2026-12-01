<?php
/**
 * index.php - FRONT CONTROLLER & ROUTER (whitelist route).
 * Semua permintaan masuk lewat file ini: membaca path URL,
 * menentukan modul + halaman, lalu menampilkan template & modulnya.
 */
require_once __DIR__ . "/class/Database.php";
require_once __DIR__ . "/class/Form.php";
require_once __DIR__ . "/class/Mobil.php";
require_once __DIR__ . "/class/Mahasiswa.php";
require_once __DIR__ . "/class/Produk.php";

if (session_status() === PHP_SESSION_NONE) {
    session_start();
}

// Dasar URL aplikasi, dipakai untuk redirect & tautan
define("BASE_URL", rtrim(dirname($_SERVER["SCRIPT_NAME"]), "/\\"));

// --- Pembacaan path URL --------------------------------------
$path = $_SERVER["PATH_INFO"] ?? "";
if ($path === "" || $path === "/") {
    $uri  = parse_url($_SERVER["REQUEST_URI"], PHP_URL_PATH);
    $path = substr($uri, strlen(BASE_URL));
}
$segments = array_values(array_filter(explode("/", trim($path, "/")), "strlen"));

$module = strtolower($segments[0] ?? "beranda");
$page   = strtolower($segments[1] ?? "index");

// --- Whitelist route (keamanan: tidak ada path file dari input URL)
$routes = [
    "beranda/index"   => __DIR__ . "/module/beranda/index.php",

    "artikel/index"   => __DIR__ . "/module/artikel/index.php",
    "artikel/tambah"  => __DIR__ . "/module/artikel/tambah.php",
    "artikel/ubah"    => __DIR__ . "/module/artikel/ubah.php",
    "artikel/hapus"   => __DIR__ . "/module/artikel/hapus.php",

    "kategori/index"  => __DIR__ . "/module/kategori/index.php",
    "kategori/tambah" => __DIR__ . "/module/kategori/tambah.php",
    "kategori/ubah"   => __DIR__ . "/module/kategori/ubah.php",
    "kategori/hapus"  => __DIR__ . "/module/kategori/hapus.php",

    "latihan/mobil"        => __DIR__ . "/module/latihan/mobil.php",
    "latihan/mahasiswa"    => __DIR__ . "/module/latihan/mahasiswa.php",
    "latihan/produk"       => __DIR__ . "/module/latihan/produk.php",
    "latihan/koneksi"      => __DIR__ . "/module/latihan/koneksi.php",
    "latihan/form"         => __DIR__ . "/module/latihan/form.php",
    "latihan/form-proses"  => __DIR__ . "/module/latihan/form-proses.php",
    "latihan/user"         => __DIR__ . "/module/latihan/user.php",
];

$routeKey = $module . "/" . $page;
$aktif    = isset($routes[$routeKey]) ? $routeKey : "";

include __DIR__ . "/template/header.php";

if ($aktif !== "") {
    require $routes[$routeKey];
} else {
    http_response_code(404);
    echo '<h2 class="judul-404">404 - Modul atau halaman tidak ditemukan</h2>';
    echo '<p>Route <code>' . htmlspecialchars($routeKey, ENT_QUOTES, "UTF-8")
        . '</code> tidak ada dalam whitelist router.</p>';
    echo '<p><a href="' . BASE_URL . '/beranda/index">Kembali ke beranda</a></p>';
}

include __DIR__ . "/template/footer.php";
?>
