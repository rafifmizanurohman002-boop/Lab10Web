/* assets/js/artikel-list.js - Pagination & pencarian data berbasis AJAX
 * (Praktikum 13 - Materi Tambahan). Memakai Fetch API + debounce 350 ms.
 * Data dari server ditampilkan dengan textContent sehingga tidak
 * dieksekusi sebagai HTML (mencegah XSS).
 */
(function () {
    "use strict";

    var app = document.getElementById("artikel-app");
    if (!app) return;

    var baseUrl = app.getAttribute("data-base-url") || "";
    var keywordInput = document.getElementById("keyword");
    var tbody = document.getElementById("artikel-tbody");
    var paginationContainer = document.getElementById("pagination");
    var statusElement = document.getElementById("status");

    var currentPage = 1;
    var debounceTimer = null;

    function sel(teks) {
        var td = document.createElement("td");
        td.textContent = teks; // teks dari server diperlakukan sebagai teks biasa
        return td;
    }

    function pesanTabel(pesan) {
        tbody.replaceChildren();
        var tr = document.createElement("tr");
        var td = document.createElement("td");
        td.colSpan = 6;
        td.textContent = pesan;
        tr.append(td);
        tbody.append(tr);
    }

    function renderArtikel(items) {
        tbody.replaceChildren();

        if (items.length === 0) {
            pesanTabel("Data tidak ditemukan.");
            return;
        }

        items.forEach(function (item) {
            var tr = document.createElement("tr");
            tr.append(
                sel(String(item.id)),
                sel(item.judul),
                sel(item.kategori),
                sel(item.status),
                sel(item.tag || "")
            );

            var tdAksi = document.createElement("td");

            var ubah = document.createElement("a");
            ubah.className = "tombol tombol-kecil";
            ubah.href = baseUrl + "/artikel/ubah?id=" + encodeURIComponent(item.id);
            ubah.textContent = "Ubah";

            var form = document.createElement("form");
            form.className = "inline";
            form.method = "post";
            form.action = baseUrl + "/artikel/hapus";
            form.setAttribute("onsubmit", "return confirm('Hapus artikel ini?');");

            var hidden = document.createElement("input");
            hidden.type = "hidden";
            hidden.name = "id";
            hidden.value = String(item.id);

            var tombol = document.createElement("button");
            tombol.className = "hapus";
            tombol.type = "submit";
            tombol.textContent = "Hapus";

            form.append(hidden, tombol);
            tdAksi.append(ubah, form);
            tr.append(tdAksi);
            tbody.append(tr);
        });
    }

    function renderPagination(info) {
        paginationContainer.replaceChildren();
        if (!info || info.total_pages <= 1) return;

        var prev = document.createElement("button");
        prev.textContent = "Sebelumnya";
        prev.disabled = info.current_page <= 1;
        prev.addEventListener("click", function () {
            loadArtikel(info.current_page - 1);
        });
        paginationContainer.append(prev);

        var label = document.createElement("span");
        label.textContent =
            " Halaman " + info.current_page + " dari " + info.total_pages + " ";
        paginationContainer.append(label);

        var next = document.createElement("button");
        next.textContent = "Berikutnya";
        next.disabled = info.current_page >= info.total_pages;
        next.addEventListener("click", function () {
            loadArtikel(info.current_page + 1);
        });
        paginationContainer.append(next);
    }

    async function loadArtikel(page) {
        currentPage = page || 1;
        var keyword = keywordInput.value.trim();

        statusElement.textContent = "Memuat data...";

        var params = new URLSearchParams({
            q: keyword,
            page: String(currentPage)
        });

        try {
            var response = await fetch(baseUrl + "/api/artikel-list.php?" + params);
            if (!response.ok) {
                throw new Error("HTTP " + response.status);
            }

            var result = await response.json();
            if (!result.success) {
                throw new Error(result.message || "Permintaan gagal");
            }

            renderArtikel(result.data);
            renderPagination(result.pagination);
            statusElement.textContent = result.pagination.total + " data ditemukan.";
        } catch (error) {
            // Kegagalan request: pesan ramah, aplikasi tetap dapat digunakan.
            pesanTabel("Data gagal dimuat.");
            paginationContainer.replaceChildren();
            statusElement.textContent = "Terjadi kesalahan saat mengambil data.";
            console.error(error);
        }
    }

    // Pencarian menunggu jeda 350 ms (debounce) sebelum request dikirim,
    // dan selalu kembali ke halaman 1 karena kata kunci berubah.
    keywordInput.addEventListener("input", function () {
        clearTimeout(debounceTimer);
        debounceTimer = setTimeout(function () {
            loadArtikel(1);
        }, 350);
    });

    // Muat data awal (halaman 1, tanpa kata kunci).
    loadArtikel(1);
})();
