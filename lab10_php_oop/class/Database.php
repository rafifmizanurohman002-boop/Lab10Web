<?php
/**
 * class/Database.php - class library koneksi & operasi data (MySQLi).
 * Konfigurasi diambil dari config.php; semua operasi yang menerima
 * input pengguna memakai prepared statement agar aman dari SQL injection.
 */
class Database
{
    protected $conn;

    public function __construct()
    {
        // require biasa (bukan once): nilai $config diambil sebagai kembalian,
        // sehingga aman dipanggil berkali-kali dalam satu request.
        $config = require __DIR__ . '/../config.php';
        $this->conn = new mysqli(
            $config["host"], $config["username"],
            $config["password"], $config["db_name"]
        );

        if ($this->conn->connect_error) {
            error_log($this->conn->connect_error);
            throw new RuntimeException("Koneksi database gagal.");
        }
        $this->conn->set_charset("utf8mb4");
    }

    /** Jalankan SQL mentah (hanya untuk query tanpa input pengguna). */
    public function query($sql)
    {
        return $this->conn->query($sql);
    }

    /* ---------------------------------------------------------
     * Tabel users
     * ------------------------------------------------------ */
    public function getAllUsers()
    {
        $result = $this->conn->query("SELECT id, nama, email FROM users ORDER BY id");
        return $result->fetch_all(MYSQLI_ASSOC);
    }

    public function insertUser($nama, $email)
    {
        $stmt = $this->conn->prepare(
            "INSERT INTO users (nama, email) VALUES (?, ?)"
        );
        $stmt->bind_param("ss", $nama, $email);
        return $stmt->execute();
    }

    public function deleteUser($id)
    {
        $stmt = $this->conn->prepare("DELETE FROM users WHERE id = ?");
        $stmt->bind_param("i", $id);
        return $stmt->execute();
    }

    /* ---------------------------------------------------------
     * Tabel artikel
     * ------------------------------------------------------ */
    public function getAllArtikel()
    {
        $result = $this->conn->query(
            "SELECT id, judul, kategori, status, tag, isi
             FROM artikel ORDER BY id DESC"
        );
        return $result->fetch_all(MYSQLI_ASSOC);
    }

    /** Jumlah seluruh artikel (tanpa mengambil barisnya). */
    public function countArtikel()
    {
        $result = $this->conn->query("SELECT COUNT(*) AS total FROM artikel");
        return (int) $result->fetch_assoc()["total"];
    }

    /**
     * Jumlah artikel yang judulnya mengandung kata kunci (pagination AJAX).
     * Prepared statement: kata kunci tidak pernah digabung ke string SQL.
     */
    public function countArtikelByJudul($keyword)
    {
        $like = "%" . $keyword . "%";
        $stmt = $this->conn->prepare(
            "SELECT COUNT(*) AS total FROM artikel WHERE judul LIKE ?"
        );
        $stmt->bind_param("s", $like);
        $stmt->execute();
        $total = (int) $stmt->get_result()->fetch_assoc()["total"];
        $stmt->close();
        return $total;
    }

    /**
     * Ambil satu halaman artikel (LIMIT/OFFSET) untuk pagination AJAX.
     * $limit dan $offset diikat sebagai integer agar tetap aman.
     */
    public function getArtikelPage($keyword, $limit, $offset)
    {
        $like = "%" . $keyword . "%";
        $stmt = $this->conn->prepare(
            "SELECT id, judul, kategori, status, tag, isi
             FROM artikel WHERE judul LIKE ?
             ORDER BY id DESC LIMIT ? OFFSET ?"
        );
        $stmt->bind_param("sii", $like, $limit, $offset);
        $stmt->execute();
        $rows = $stmt->get_result()->fetch_all(MYSQLI_ASSOC);
        $stmt->close();
        return $rows;
    }

    public function getArtikelById($id)
    {
        $stmt = $this->conn->prepare(
            "SELECT id, judul, kategori, status, tag, isi FROM artikel WHERE id = ?"
        );
        $stmt->bind_param("i", $id);
        $stmt->execute();
        return $stmt->get_result()->fetch_assoc();
    }

    public function insertArtikel($judul, $kategori, $status, $tag, $isi)
    {
        $stmt = $this->conn->prepare(
            "INSERT INTO artikel (judul, kategori, status, tag, isi)
             VALUES (?, ?, ?, ?, ?)"
        );
        $stmt->bind_param("sssss", $judul, $kategori, $status, $tag, $isi);
        return $stmt->execute();
    }

    public function updateArtikel($id, $judul, $kategori, $status, $tag, $isi)
    {
        $stmt = $this->conn->prepare(
            "UPDATE artikel SET judul = ?, kategori = ?, status = ?,
             tag = ?, isi = ? WHERE id = ?"
        );
        $stmt->bind_param("sssssi", $judul, $kategori, $status, $tag, $isi, $id);
        return $stmt->execute();
    }

    public function deleteArtikel($id)
    {
        $stmt = $this->conn->prepare("DELETE FROM artikel WHERE id = ?");
        $stmt->bind_param("i", $id);
        return $stmt->execute();
    }

    /* ---------------------------------------------------------
     * Tabel kategori (Latihan Pengayaan D)
     * ------------------------------------------------------ */
    public function getAllKategori()
    {
        $result = $this->conn->query(
            "SELECT id, nama FROM kategori ORDER BY nama"
        );
        return $result->fetch_all(MYSQLI_ASSOC);
    }

    public function getKategoriById($id)
    {
        $stmt = $this->conn->prepare("SELECT id, nama FROM kategori WHERE id = ?");
        $stmt->bind_param("i", $id);
        $stmt->execute();
        return $stmt->get_result()->fetch_assoc();
    }

    public function insertKategori($nama)
    {
        $stmt = $this->conn->prepare("INSERT INTO kategori (nama) VALUES (?)");
        $stmt->bind_param("s", $nama);
        return $stmt->execute();
    }

    public function updateKategori($id, $nama)
    {
        $stmt = $this->conn->prepare("UPDATE kategori SET nama = ? WHERE id = ?");
        $stmt->bind_param("si", $nama, $id);
        return $stmt->execute();
    }

    public function deleteKategori($id)
    {
        $stmt = $this->conn->prepare("DELETE FROM kategori WHERE id = ?");
        $stmt->bind_param("i", $id);
        return $stmt->execute();
    }

    public function close()
    {
        $this->conn->close();
    }
}
?>
