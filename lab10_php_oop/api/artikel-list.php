<?php
/**
 * api/artikel-list.php - Endpoint JSON pagination + pencarian artikel
 * (Praktikum 13 - Materi Tambahan: Pagination dan Pencarian Data Berbasis AJAX).
 *
 * Mengembalikan JSON, bukan halaman HTML:
 *   { success, data: [...], pagination: { current_page, per_page, total, total_pages } }
 *
 * Parameter: q (kata kunci), page (nomor halaman), per_page (5|10|20).
 * Semua divalidasi di sisi server; query memakai prepared statement.
 */
require_once __DIR__ . '/../class/Database.php';

header('Content-Type: application/json; charset=utf-8');

try {
    $keyword = trim($_GET['q'] ?? '');

    // Nomor halaman: wajib bilangan bulat positif, selain itu kembali ke 1.
    $page = filter_input(INPUT_GET, 'page', FILTER_VALIDATE_INT);
    $page = (is_int($page) && $page > 0) ? $page : 1;

    // Jumlah data per halaman divalidasi dengan whitelist, bukan nilai bebas browser.
    $perPage = filter_input(INPUT_GET, 'per_page', FILTER_VALIDATE_INT);
    $perPage = in_array($perPage, [5, 10, 20], true) ? $perPage : 10;

    $db = new Database();
    $total = $db->countArtikelByJudul($keyword);
    $totalPages = (int) ceil($total / $perPage);

    // Halaman di luar rentang (mis. page=999) dibatasi ke halaman terakhir.
    if ($totalPages > 0 && $page > $totalPages) {
        $page = $totalPages;
    }

    $offset = ($page - 1) * $perPage;
    $items = $db->getArtikelPage($keyword, $perPage, $offset);
    $db->close();

    echo json_encode([
        'success' => true,
        'data' => $items,
        'pagination' => [
            'current_page' => $page,
            'per_page' => $perPage,
            'total' => $total,
            'total_pages' => $totalPages,
        ],
    ], JSON_UNESCAPED_UNICODE);
} catch (Throwable $e) {
    // Detail kesalahan hanya dicatat ke log, tidak dikirim ke pengguna.
    error_log($e->getMessage());
    http_response_code(500);
    echo json_encode([
        'success' => false,
        'message' => 'Terjadi kesalahan saat mengambil data.',
    ]);
}
?>
