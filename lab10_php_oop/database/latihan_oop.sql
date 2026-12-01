-- database/latihan_oop.sql - skema & data awal Praktikum 10
CREATE DATABASE IF NOT EXISTS latihan_oop;
USE latihan_oop;

CREATE TABLE IF NOT EXISTS users (
    id    INT AUTO_INCREMENT PRIMARY KEY,
    nama  VARCHAR(100) NOT NULL,
    email VARCHAR(120) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS kategori (
    id   INT AUTO_INCREMENT PRIMARY KEY,
    nama VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS artikel (
    id       INT AUTO_INCREMENT PRIMARY KEY,
    judul    VARCHAR(200) NOT NULL,
    kategori VARCHAR(50)  NOT NULL,
    status   ENUM('draft','terbit') NOT NULL DEFAULT 'draft',
    tag      VARCHAR(150) DEFAULT '',
    isi      TEXT NOT NULL
);

-- data awal
INSERT IGNORE INTO kategori (nama) VALUES
    ('Pemrograman'), ('Desain'), ('Basis Data');

INSERT IGNORE INTO users (nama, email) VALUES
    ('Rafif Mizanurohman', 'rafif@campus.ac.id');

INSERT INTO artikel (judul, kategori, status, tag, isi) VALUES
    ('Belajar PHP OOP', 'Pemrograman', 'terbit', 'php, oop',
     'Class adalah cetak biru object yang berisi property dan method.'),
    ('Dasar Basis Data', 'Basis Data', 'draft', 'sql',
     'Relasi tabel dilakukan dengan kunci primer dan kunci asing.');
