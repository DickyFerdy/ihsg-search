# AI Log - Pencatatan Penggunaan AI

Dokumen ini mencatat setiap tugas yang dikerjakan dengan bantuan agen AI, berkas yang diubah, serta bagian yang membutuhkan pemeriksaan/tindakan manusia.

---

### [2026-11-22] - Tugas T0: Kerangka Repo dan Notebook
- **Tugas:** Menyiapkan kerangka dasar proyek sesuai panduan `docs/PLAN.md` dan spesifikasi `docs/SPEC.md`.
- **Berkas yang dibuat / diubah:**
  - `requirements.txt`: Daftar pustaka dependensi (`requests`, `beautifulsoup4`, `PySastrawi`, `rank-bm25`, `sentence-transformers`, `torch`, `faiss-cpu`, `numpy`, `pandas`, `scipy`, `ipywidgets`, `psutil`).
  - `.gitignore`: Mengabaikan berkas korpus, data pooling, progres crawling, direktori indeks, `.venv`, serta dokumen kerja agen (`AGENTS.md`, `docs/SPEC.md`, `docs/PLAN.md`).
  - `ihsg_search.ipynb`: Notebook Jupyter awal yang hanya memuat sel markdown judul dan ringkasan tujuan untuk Langkah 1 sampai Langkah 11 sesuai SPEC bagian 6 (tanpa sel kode dan bersih dari output).
  - `docs/AI_LOG.md`: Berkas log awal pencatatan kerja agen.
- **Bagian yang perlu diperiksa manusia:**
  - Pastikan daftar pustaka di `requirements.txt` sesuai dengan lingkungan Python yang akan digunakan (`.venv`).
  - Pastikan berkas `data/queries.csv` dan `tests/fixtures/artikel_contoh.html` disiapkan sebelum melangkah ke tugas berikutnya.
  - Periksa `git status` sebelum melakukan commit mandiri untuk T0.

---

### [2026-11-22] - Tugas T1: Konfigurasi dan Impor
- **Tugas:** Menulis sel Langkah 1 (%pip install) dan sel Langkah 2 (konfigurasi parameter terpusat, impor pustaka, pembuatan direktori) di `ihsg_search.ipynb` sesuai SPEC bagian 5.
- **Berkas yang dibuat / diubah:**
  - `ihsg_search.ipynb`: Menambahkan sel kode Langkah 1 (`%pip install -r requirements.txt`) dan sel kode Langkah 2 memuat semua parameter (seed=42, `CONTACT_EMAIL` kosong, target 2000 dokumen, crawl delay 2.0s, max fetches 8000, parameter BM25, parameter dense e5, parameter hybrid RRF, cutoffs, dan path berkas lengkap) serta pembuatan direktori `data/`, `indexes/`, dan `results/`.
- **Bagian yang perlu diperiksa manusia:**
  - Periksa nilai konfigurasi di sel Langkah 2 notebook.
  - Sebelum menjalankan crawler pada tugas T2, isi `CONTACT_EMAIL` dengan email Anda.
  - Tinjau diff git dan lakukan commit untuk T1.

---

### [2026-11-23] - Tugas T2: Crawler
- **Tugas:** Mengimplementasikan fungsi ekstraksi artikel `extract_article()`, penyaringan aturan situs `is_allowed_url()`, dan fungsi crawler `run_crawler()` pada Langkah 3 `ihsg_search.ipynb` sesuai SPEC 4.1.
- **Berkas yang dibuat / diubah:**
  - `tests/fixtures/artikel_contoh.html`: Fixture pengujian HTML lokal yang merepresentasikan struktur DOM artikel CNBC (dua `div.detail-text` bersarang, tabel 'Baca:', 'Gambas', iklan, JSON-LD `datePublished`, dan dateline).
  - `ihsg_search.ipynb`: Menambahkan sel kode Langkah 3 berisi `extract_article()` dan `run_crawler()`. Sel menolak eksekusi jika `CONTACT_EMAIL` kosong, mendukung penemuan URL BFS berprioritas IHSG, mode reproduksi dari `corpus_urls.txt`, jeda santun `CRAWL_DELAY = 2.0s`, penanganan HTTP 429, serta penyimpanan berkas riwayat URL dan korpus secara idempoten.
- **Bagian yang perlu diperiksa manusia:**
  - Anda dapat mengganti isi `tests/fixtures/artikel_contoh.html` dengan berkas HTML artikel CNBC asli (Ctrl+S dari browser) bila diinginkan untuk verifikasi tambahan.
  - Untuk menjalankan pengumpulan data korpus awal:
    1. Buka sel konfigurasi di Langkah 2, isi `CONTACT_EMAIL` dengan alamat email Anda.
    2. Ubah sementara `TARGET_DOCS = 20` (sesuai aturan AGENTS.md).
    3. Jalankan sel Langkah 3 dan periksa hasil di `data/corpus.jsonl`.
    4. Kembalikan `TARGET_DOCS = 2000` sebelum melanjutkan.
  - Tinjau diff git dan lakukan commit untuk T2.

---

### [2026-11-23] - Tugas T3: Praproses
- **Tugas:** Mengimplementasikan fungsi `preprocess()` pada bagian awal Langkah 4 `ihsg_search.ipynb` sesuai protokol SPEC 4.2.
- **Berkas yang dibuat / diubah:**
  - `ihsg_search.ipynb`: Menambahkan sel kode praproses teks di Langkah 4 yang mencakup huruf kecil, penghapusan URL, tokenisasi regex `[a-z][a-z0-9]*`, kamus normalisasi variasi (`idx->bei`, `dollar/usd->dolar`, `rp->rupiah`), pembersihan token 1 huruf dan stopword (Sastrawi + cnbc, com, www, http, https), serta stemming Sastrawi dengan `lru_cache` (kecuali 10 istilah domain terproteksi: `{ihsg, bei, ojk, bi, msci, ipo, lq45, emiten, asing, ssi}`).
- **Bagian yang perlu diperiksa manusia:**
  - Periksa hasil praproses teks di sel Langkah 4 notebook.
  - Tinjau diff git dan lakukan commit untuk T3.

---

### [2026-11-24] - Tugas T4: BM25 dan Indeks
- **Tugas:** Mengimplementasikan fungsi pemuatan korpus `load_corpus()`, kelas retriever leksikal `BM25Retriever`, dan pembangun indeks `build_or_load_bm25_index()` pada Langkah 4 `ihsg_search.ipynb` sesuai SPEC 4.3.
- **Berkas yang dibuat / diubah:**
  - `ihsg_search.ipynb`: Menambahkan sel BM25 di Langkah 4 yang mengimplementasikan antarmuka seragam `search(query, k) -> list[(docid, skor)]`, penyimpanan `{"ids", "tokens"}` via pickle ke `indexes/bm25_tokens.pkl`, logika idempoten pembangunan/pemuatan indeks, serta membersihkan seluruh output sel notebook sesuai aturan AGENTS.md.
- **Bagian yang perlu diperiksa manusia:**
  - Periksa implementasi BM25 di sel Langkah 4 notebook.
  - Tinjau diff git dan lakukan commit untuk T4.

---

### [2026-11-24] - Tugas T5: Dense dan FAISS
- **Tugas:** Mengimplementasikan kelas `DenseRetriever` dan pembangun indeks `build_or_load_dense_index()` pada Langkah 4 `ihsg_search.ipynb` sesuai SPEC 4.3.
- **Berkas yang dibuat / diubah:**
  - `ihsg_search.ipynb`: Menambahkan sel kode Dense di Langkah 4 yang menggunakan model `intfloat/multilingual-e5-small`, menerapkan konvensi awalan `passage: ` untuk dokumen dan `query: ` untuk kueri, embedding ternormalisasi L2, indeks FAISS `IndexFlatIP` (Cosine Similarity) yang disimpan ke `indexes/faiss.index`, pemetaan ID ke `indexes/dense_ids.json` tanpa duplikasi vektor embedding, serta mekanisme idempoten (melewati encode ulang jika indeks sudah cocok dengan korpus).
- **Bagian yang perlu diperiksa manusia:**
  - Periksa implementasi Dense retriever di sel Langkah 4 notebook.
  - Sesuai PLAN.md, model `intfloat/multilingual-e5-small` membutuhkan unduhan bobot model saat pertama kali dijalankan di kernel oleh manusia.
  - Tinjau diff git dan lakukan commit untuk T5.

---

### [2026-11-24] - Tugas T6: Hybrid RRF dan Pemuatan Sistem
- **Tugas:** Mengimplementasikan algoritma Reciprocal Rank Fusion `reciprocal_rank_fusion()`, kelas retriever gabungan `HybridRetriever`, fungsi pengukuran memori RSS `get_process_memory_mb()`, serta sel pemuatan ketiga sistem (BM25, Dense, Hybrid) pada Langkah 5 `ihsg_search.ipynb` sesuai SPEC 4.3 dan 4.7.
- **Berkas yang dibuat / diubah:**
  - `ihsg_search.ipynb`: Menambahkan sel kode Langkah 5 yang mengintegrasikan BM25 dan Dense menggunakan RRF ($k=60$, 100 kandidat per retriever), antarmuka `search(query, k)`, serta estimasi memori proses menggunakan `psutil` secara lintas platform.
- **Bagian yang perlu diperiksa manusia:**
  - Periksa implementasi RRF dan pemuatan sistem di Langkah 5 notebook.
  - Tinjau diff git dan lakukan commit untuk T6.

---

### [2026-11-24] - Tugas T8: Pooling (Langkah 6)
- **Tugas:** Mengimplementasikan fungsi `generate_pool()` pada Langkah 6 `ihsg_search.ipynb` sesuai protokol SPEC 4.4.
- **Berkas yang dibuat / diubah:**
  - `ihsg_search.ipynb`: Menambahkan sel kode Langkah 6 yang mengambil top-10 kandidat dokumen dari BM25, Dense, dan Hybrid, menggabungkannya secara unik (union) per kueri, mengacak urutannya dengan seed acak agar penilai netral dari bias sistem, dan mengekspornya ke `data/pool_to_label.csv` dengan kolom `rel` yang dibiarkan kosong untuk penilaian manual manusia (mematuhi Aturan 1 AGENTS.md), serta mekanisme proteksi agar tidak menimpa pool atau qrels yang sudah ada.
- **Bagian yang perlu diperiksa manusia:**
  - Siapkan berkas `data/queries.csv` (berisi 25 kueri uji dengan header `qid,query`).
  - Setelah `queries.csv` tersedia, jalankan sel Langkah 6 di notebook untuk menghasilkan `data/pool_to_label.csv`.
  - Tinjau diff git dan lakukan commit untuk T8.

---

### [2026-11-25] - Tugas T9: Pelabelan Manual & Pembaca Qrels (Langkah 7)
- **Tugas:** Mengimplementasikan fungsi pembaca CSV andal `read_csv_robust()` dan pemuat ground truth `load_qrels()` pada Langkah 7 `ihsg_search.ipynb` sesuai SPEC 4.5.
- **Berkas yang dibuat / diubah:**
  - `ihsg_search.ipynb`: Menambahkan sel kode Langkah 7 yang menangani anomali ekspor ulang berkas CSV dari Microsoft Excel (seperti baris terbungkus tanda kutip ganda atau delimiter titik koma), memuat relevance judgements dari `data/pool_to_label.csv`, otomatis menyinkronkan ke `data/qrels.csv` saat label tersedia, dan memberikan peringatan informatif bila penilaian manusia belum selesai tanpa melempar error tak terduga.
- **Bagian yang perlu diperiksa manusia:**
  - Kolom `rel` pada `data/pool_to_label.csv` wajib diisi manual oleh manusia (skala: `0` = tidak relevan, `1` = relevan sebagian, `2` = sangat relevan) sesuai kriteria SPEC 4.5. Agen sama sekali tidak mengisi kolom ini demi menjaga integritas ilmiah (Aturan 1 AGENTS.md).
  - Setelah penilaian relevansi selesai diisi, jalankan sel Langkah 7 di notebook untuk menghasilkan `data/qrels.csv`.
  - Tinjau diff git dan lakukan commit untuk T9.

---

### [2026-11-25] - Penyesuaian Spesifikasi Antarmuka: Adopsi Streamlit
- **Tugas:** Menyesuaikan seluruh dokumentasi spesifikasi (`docs/SPEC.md`, `docs/PLAN.md`, `AGENTS.md`, `requirements.txt`, dan Langkah 11 `ihsg_search.ipynb`) untuk menggunakan antarmuka web interaktif berbasis **Streamlit** (`app.py`) menggantikan `ipywidgets` sesuai permintaan pengguna.
- **Berkas yang dibuat / diubah:**
  - `docs/SPEC.md`: Memperbarui tabel keputusan desain, struktur berkas (menambahkan `app.py`), spesifikasi UI bagian 4.9 menjadi web app Streamlit, dan daftar langkah notebook Langkah 11.
  - `docs/PLAN.md`: Menyesuaikan tugas T7 pada tabel dan rincian kerja untuk mencakup pembuatan antarmuka web Streamlit `app.py`.
  - `AGENTS.md`: Menambahkan pengecualian resmi pada bagian hasil akhir untuk menyertakan modul web `app.py`.
  - `requirements.txt`: Menambahkan pustaka `streamlit>=1.28.0`.
  - `ihsg_search.ipynb`: Memperbarui sel judul Langkah 11 menjadi antarmuka web Streamlit.
- **Bagian yang perlu diperiksa manusia:**
  - Periksa perubahan pada `docs/SPEC.md` dan `requirements.txt`.
  - Lakukan commit git untuk perubahan dependensi dan dokumentasi ini.


---

### [2026-11-25] - Modularisasi Notebook ke Paket Python Terstruktur
- **Tugas:** Memecah sel-sel kode panjang pada `ihsg_search.ipynb` (Langkah 1 sampai Langkah 7, termasuk pembaruan UI `ipywidgets` pada sel Langkah 1 dan sel Langkah 3 yang sebelumnya belum tercatat) menjadi modul-modul Python terkelompok sesuai fungsinya, dan menjadikan `ihsg_search.ipynb` sebagai notebook orchestrator tipis.
- **Berkas yang dibuat / diubah:**
  - `config.py`: Konstanta terpusat, seed (`SEED=42`), parameter crawler, BM25, Dense, RRF, serta path direktori dan berkas.
  - `setup/__init__.py` & `setup/install.py`: Antarmuka instalasi dependensi `requirements.txt` berbasis `ipywidgets` (`show_install_ui()`) dengan progress bar dan pemantauan status pip.
  - `crawler/__init__.py`, `crawler/extractor.py`, `crawler/crawler.py`, & `crawler/ui.py`: Memisahkan validasi URL & ekstraksi artikel (`is_allowed_url()`, `extract_article()`), logika inti crawler (`run_crawler()`), serta launcher UI interaktif (`show_crawler_launcher()`, `_build_crawler_monitor()`).
  - `preprocess/__init__.py` & `preprocess/text.py`: Pipeline praproses teks bahasa Indonesia (`preprocess()`, `cached_stem()`, `STOPWORDS`, `NORMALIZATION_MAP`, `PROTECTED_TERMS`).
  - `retrieval/__init__.py`, `retrieval/bm25.py`, `retrieval/dense.py`, & `retrieval/hybrid.py`: Pemuatan korpus (`load_corpus()`), retriever BM25 (`BM25Retriever`, `build_or_load_bm25_index()`), retriever Dense FAISS (`DenseRetriever`, `build_or_load_dense_index()`), serta Hybrid RRF (`reciprocal_rank_fusion()`, `HybridRetriever`, `get_process_memory_mb()`, `cari()`, `load_system()`).
  - `evaluation/__init__.py`, `evaluation/pooling.py`, & `evaluation/qrels.py`: Pembuatan pool (`generate_pool()`) dan pembaca CSV/qrels andal (`read_csv_robust()`, `load_qrels()`).
  - `ihsg_search.ipynb`: Diringkas menjadi notebook orchestrator di mana setiap sel kode hanya mengimpor dan memanggil fungsi dari modul terkait.
- **Bagian yang perlu diperiksa manusia:**
  - Jalankan sel Langkah 2 sampai Langkah 7 secara berurutan di kernel notebook untuk memastikan seluruh impor modul dan alur eksekusi berjalan sesuai harapan.
  - Periksa `git status` dan lakukan commit untuk struktur modular baru ini.


---

### [2026-12-06] - Tugas T10: Evaluasi Efektivitas (Langkah 8)
- **Tugas:** Mengimplementasikan metrik evaluasi efektivitas (`ndcg_at_k`, `average_precision`, `reciprocal_rank`, `precision_at_k`) serta evaluasi per kueri dan ringkasan sistem pada Langkah 8 `ihsg_search.ipynb` sesuai SPEC 4.6.
- **Berkas yang dibuat / diubah:**
  - `evaluation/effectiveness.py`: Modul baru berisi perhitungan nDCG@10, AP/MAP, RR/MRR, P@10, `load_queries()`, `summarize_effectiveness()`, dan `evaluate_effectiveness()` dengan proteksi `RuntimeError` bila qrels belum ada, penyaringan kueri tanpa dokumen relevan (`rel >= 1`), serta penyimpanan ke `results/per_query.csv`.
  - `ihsg_search.ipynb`: Menambahkan sel kode orchestrator Langkah 8 memanggil `evaluate_effectiveness()` dan membersihkan seluruh output sel notebook.
  - `results/per_query.csv`: Keluaran metrik efektivitas per kueri untuk sistem BM25, Dense, dan Hybrid.
  - `docs/AI_LOG.md`: Menambahkan entri catatan pekerjaan T10.
- **Bagian yang perlu diperiksa manusia:**
  - Periksa hasil metrik di `results/per_query.csv` dan tabel ringkasan saat menjalankan Langkah 8 di notebook.
  - Tinjau `git status` dan lakukan commit untuk T10.


---

### [2026-12-11] - Tugas T11 (Bagian 1): Evaluasi Efisiensi (Langkah 9)
- **Tugas:** Mengimplementasikan pengukuran latensi pencarian (dengan pemanasan wajib dan rotasi urutan sistem bergilir), pengukuran memori RSS pada subproses Python bersih (termasuk model `multilingual-e5-small` + `torch`), serta ukuran berkas indeks di disk pada Langkah 9 `ihsg_search.ipynb` sesuai SPEC 4.7.
- **Berkas yang dibuat / diubah:**
  - `evaluation/efficiency.py`: Modul baru berisi `measure_latency()`, `measure_index_sizes()`, `measure_memory_isolated()`, dan `evaluate_efficiency()` yang menggabungkan ringkasan efektivitas dan efisiensi ke `results/summary.csv`.
  - `ihsg_search.ipynb`: Menambahkan sel kode orchestrator Langkah 9 memanggil `evaluate_efficiency()` dan membersihkan seluruh output sel notebook.
  - `results/summary.csv`: Ringkasan lengkap metrik efektivitas dan efisiensi untuk BM25, Dense, dan Hybrid.
  - `docs/AI_LOG.md`: Menambahkan entri catatan pekerjaan T11 (Bagian 1).
- **Bagian yang perlu diperiksa manusia:**
  - Periksa angka latensi, memori RSS, dan ukuran indeks pada `results/summary.csv`.
  - Tinjau `git status` dan lakukan commit untuk Langkah 9.


---

### [2026-12-11] - Tugas T11 (Bagian 2): Uji Signifikansi dan Analisis Error (Langkah 10)
- **Tugas:** Mengimplementasikan uji signifikansi statistik (paired t-test dan Wilcoxon) antarmetode serta pemetaan analisis error (5 kueri terbaik dan 5 kueri terburuk berdasarkan selisih nDCG@10 Hybrid dikurangi BM25) pada Langkah 10 `ihsg_search.ipynb` sesuai SPEC 4.8.
- **Berkas yang dibuat / diubah:**
  - `evaluation/analysis.py`: Modul baru berisi `compute_significance()`, `compute_error_analysis()`, `inspect_query_top_results()`, dan `run_significance_and_error_analysis()` yang menyimpan `results/significance.csv` dan `results/error_analysis.csv` secara idempoten.
  - `ihsg_search.ipynb`: Menambahkan sel kode orchestrator Langkah 10 memanggil `run_significance_and_error_analysis()` dan membersihkan seluruh output sel notebook.
  - `results/significance.csv`: Hasil uji t berpasangan dan uji Wilcoxon untuk pasangan Hybrid vs BM25, Hybrid vs Dense, dan Dense vs BM25.
  - `results/error_analysis.csv`: Daftar kueri terurut berdasarkan selisih nDCG@10 Hybrid - BM25 dengan kolom `catatan_penyebab` dibiarkan kosong.
  - `docs/AI_LOG.md`: Menambahkan entri catatan pekerjaan T11 (Bagian 2).
- **Bagian yang perlu diperiksa manusia:**
  - Kolom `catatan_penyebab` pada `results/error_analysis.csv` wajib diisi manual oleh manusia setelah membuka hasil teratas tiap kueri (misalnya memakai `inspect_query_top_results()`). Agen tidak menyimpulkan penyebab error.
  - Tinjau `git status` dan lakukan commit untuk Langkah 10.


---

### [2026-12-11] - Tugas T7 / Langkah 11: Antarmuka Web Streamlit (`app.py`)
- **Tugas:** Membangun antarmuka web pencarian interaktif berbasis Streamlit (`app.py`) serta menambahkan sel demonstrasi `cari()` pada Langkah 11 `ihsg_search.ipynb` sesuai SPEC 4.9.
- **Berkas yang dibuat / diubah:**
  - `app.py`: Aplikasi web Streamlit dengan input kata kunci, contoh kueri cepat (`st.pills`), pilihan metode (`Hybrid RRF`, `BM25 Okapi`, `Dense FAISS`), slider top-k (`5–30`), tampilan hasil mode kartu dan tabel (`st.dataframe`), tautan langsung ke artikel CNBC Indonesia, waktu pencarian (ms), serta tab ringkasan evaluasi (`results/summary.csv` & `results/significance.csv`).
  - `ihsg_search.ipynb`: Menambahkan sel kode Langkah 11 untuk demonstrasi fungsi `cari("IHSG anjlok")` dan perintah menjalankan `streamlit run app.py`, serta membersihkan seluruh output sel notebook.
  - `docs/AI_LOG.md`: Menambahkan entri catatan pekerjaan Langkah 11 / T7.
- **Bagian yang perlu diperiksa manusia:**
  - Jalankan `streamlit run app.py` untuk memeriksa tampilan antarmuka web secara visual di browser.
  - Tinjau `git status` dan lakukan commit untuk Langkah 11.


---

### [2026-12-11] - Perbaikan Bug Audit Kode (Poin 1–9)
- **Tugas:** Memperbaiki seluruh temuan audit kode pada crawler, pengukuran memori, analisis statistik, penanganan argumen `Path`, pembacaan `qrels`, `app.py`, dan petunjuk Streamlit di Langkah 11 `ihsg_search.ipynb`.
- **Berkas yang dibuat / diubah:**
  - `crawler/ui.py` & `crawler/crawler.py`: Menegakkan batas minimal `crawl_delay >= 2.0` detik, menambahkan pembacaan `robots.txt` via session proyek (`_load_robots_parser` & `_can_fetch_url`), prioritas timestamp terbaru pada antrean BFS (`_url_sort_key`), pengecekan `issubset` pada mode reproduksi, dan proteksi agar `corpus_urls.txt` tidak terpotong bila mode reproduksi dijeda.
  - `retrieval/hybrid.py`: Menunda impor `retrieval.bm25`/`retrieval.dense` ke dalam `load_system()` dan memuat bobot `dense_ret.model` agar pengukuran RSS Langkah 5 akurat.
  - `evaluation/analysis.py`: Menggunakan `np.allclose(diff, mean_diff)` pada `compute_significance()` untuk mencegah *floating-point cancellation* serta memvalidasi kelengkapan kolom sistem di `compute_error_analysis()`.
  - `retrieval/bm25.py`, `retrieval/dense.py`, & `evaluation/pooling.py`: Membungkus argumen path dengan `Path(...)` agar aman menerima `str` maupun `Path`.
  - `evaluation/qrels.py`: Menambahkan peringatan informatif bila ada baris `rel` kosong atau bernilai tidak valid.
  - `app.py` & `ihsg_search.ipynb`: Menghapus unused `import json`, menambahkan peringatan jika korpus kosong di `app.py`, serta memperbarui perintah menjalankan Streamlit di Langkah 11 menjadi `.venv\Scripts\python.exe -m streamlit run app.py`.
- **Bagian yang perlu diperiksa manusia:**
  - Tinjau diff git dan lakukan commit bila sudah sesuai.


---

### [2026-12-11] - Tugas T12: README dan Finalisasi
- **Tugas:** Menyusun `README.md` untuk reprodusibilitas, dokumentasi parameter/seed, ringkasan hasil evaluasi aktual, etika/privasi/bias, transparansi AI, dan tabel pembagian tugas sesuai riwayat git nyata, serta melakukan verifikasi end-to-end finalisasi.
- **Berkas yang dibuat / diubah:**
  - `README.md`: Dokumentasi lengkap proyek, panduan menjalankan notebook dan antarmuka Streamlit, tabel hasil aktual (`results/summary.csv` & `results/significance.csv`), etika, serta transparansi AI.
  - `docs/AI_LOG.md`: Menambahkan entri catatan pekerjaan T12.
- **Bagian yang perlu diperiksa manusia:**
  - Lengkapi NIM atau kontribusi non-git (misal penyusunan dokumen laporan) pada tabel pembagian tugas di `README.md` bila diperlukan.
  - Periksa `git status` dan lakukan commit final untuk T12.

---

### [2026-12-12] - Audit Otomatis Kualitas Qrels (Langkah 7)
- **Tujuan:** Memeriksa kualitas relevance judgement sebelum evaluasi retrieval.
- **Perubahan:** Menambahkan `evaluation/qrels_audit.py`, tiga unit test pada `tests/test_qrels_audit.py`, integrasi audit pada notebook Langkah 7, serta pembaruan README.
- **Pemeriksaan:** Kolom wajib, label 0/1/2, pasangan qid-docid duplikat, konsistensi query ID, jumlah kueri uji, dan pencocokan docid terhadap corpus.jsonl bila file tersedia.
- **Bantuan AI:** ChatGPT membantu menyusun rancangan modul audit, pengujian, dan integrasi notebook. Kode dan hasil harus tetap ditinjau serta diuji oleh anggota kelompok sebelum di-merge.


---

### [2026-12-12] - Perapihan Pasca-Merge PR #2 (`evaluation/qrels_audit.py` & Notebook)
- **Tugas:** Menindaklanjuti 4 catatan review PR #2 setelah di-merge ke `main`.
- **Berkas yang dibuat / diubah:**
  - `evaluation/qrels_audit.py`: Menyelaraskan status check `"Docid terhadap corpus"` menjadi `"PERINGATAN"` saat hanya `corpus_errors` yang muncul (tanpa `unknown_docids`) agar konsisten dengan `passed`.
  - `ihsg_search.ipynb`: Menyederhanakan kembali sel Langkah 1 (menghapus hardcoded path Colab sementara), membungkus `audit_qrels()` di Langkah 7 dengan `if qrels is not None:`, dan membersihkan seluruh output sel notebook.
  - `README.md`: Menyesuaikan perintah `unittest` agar memakai `.venv\Scripts\python.exe` secara konsisten.
  - `docs/AI_LOG.md`: Menambahkan catatan perapihan ini.
- **Bagian yang perlu diperiksa manusia:**
  - Tinjau `git status` dan lakukan commit bila sudah sesuai.


---

### [2026-12-12] - Statistik Panjang Teks Korpus (`retrieval/bm25.py` & Langkah 4)
- **Tugas:** Menambahkan fungsi `summarize_corpus_stats()` untuk menghitung rata-rata, median, minimum, dan maksimum jumlah kata pada korpus dan menampilkannya pada Langkah 4 notebook.
- **Berkas yang dibuat / diubah:**
  - `retrieval/bm25.py`: Menambahkan `summarize_corpus_stats(corpus)` untuk teks isi dan teks terindeks (`judul + ". " + isi`).
  - `ihsg_search.ipynb`: Memanggil `summarize_corpus_stats(corpus)` pada sel pemuatan korpus Langkah 4 dan membersihkan output sel.
  - `docs/AI_LOG.md`: Menambahkan catatan pembaruan ini.
- **Bagian yang perlu diperiksa manusia:**
  - Tinjau `git status` dan lakukan commit bila sudah sesuai.


---

### [2026-12-12] - Kosakata Unik BM25 dan Contoh Praproses (`retrieval/bm25.py` & Langkah 4)
- **Tugas:** Menambahkan tampilan ukuran kosakata unik dan total token indeks BM25 serta contoh artikel sebelum dan sesudah `preprocess()` pada Langkah 4 notebook utama agar angka dan contoh laporan dapat direproduksi langsung.
- **Berkas yang dibuat / diubah:**
  - `retrieval/bm25.py`: Menambahkan `_print_bm25_vocab_summary()` dan memanggilnya pada `build_or_load_bm25_index()` baik saat memuat indeks maupun saat membangun indeks baru.
  - `ihsg_search.ipynb`: Merapikan sel awal Langkah 4 untuk memuat korpus, menampilkan `summarize_corpus_stats(corpus)`, menampilkan contoh artikel pertama (`corpus[0]`) sebelum dan sesudah `preprocess()`, lalu membangun/memuat indeks BM25, serta menjaga seluruh output sel tetap kosong.
  - `docs/AI_LOG.md`: Menambahkan catatan pembaruan ini.
- **Bagian yang perlu diperiksa manusia:**
  - Tinjau `git status` dan lakukan commit bila sudah sesuai.


---

### [2026-12-13] - Pengembangan Web UI Demo Kelas & Background Pipeline
- **Tugas:** Mengembangkan antarmuka web Streamlit agar langsung terbuka instan tanpa terblokir pembangunan indeks/model, mendukung eksekusi crawler serta pembangunan indeks BM25 dan Dense FAISS di background thread, serta menambahkan fitur demonstrasi kelas.
- **Berkas yang dibuat / diubah:**
  - `retrieval/background.py`: Menambahkan `BackgroundPipelineManager` yang mengelola eksekusi background thread secara thread-safe untuk pemuatan korpus, pembangunan indeks BM25 lebih dulu, pembangunan indeks Dense FAISS + model embedding, serta menjalankan `run_crawler()` dari Web UI dengan pembaruan progres real-time dan auto re-indexing.
  - `app.py`: Mengintegrasikan `BackgroundPipelineManager` dengan status sistem real-time dan kontrol **Crawler korpus (Background)** di sidebar, menambahkan mode **Bandingkan Semua (3 Kolom)** (BM25 vs Dense vs Hybrid RRF berdampingan), expander **Lihat Preprocessing & Penjelasan Peringkat (Demo IR)**, penyorotan kata kunci pada kartu hasil, serta tampilan `results/error_analysis.csv` pada tab evaluasi.
  - `run_demo.py`: Menambahkan skrip peluncur cepat untuk langsung menjalankan Web UI demo Streamlit.
  - `docs/AI_LOG.md`: Menambahkan entri catatan pengembangan ini.
- **Bagian yang perlu diperiksa manusia:**
  - Jalankan `python run_demo.py` (atau `streamlit run app.py`) untuk mencoba startup instan, tombol crawler background, serta mode perbandingan 3 kolom di browser.
  - Periksa `git status` dan lakukan commit bila sudah sesuai.


---

### [2026-12-13] - Tab Pengaturan, Hentikan Crawler, Auto-Sync, Top-K 100 & Multi-Sumber
- **Tugas:** Mengembangkan Web UI agar mendukung pengaturan parameter search engine & crawler, menghapus limit minimal `crawl_delay = 2.0s` di Web UI, menambahkan tombol hentikan crawler, memperluas batas `top-k` hingga `100`, membuat pilihan metode & `top-k` otomatis sinkron tanpa tekan Enter, serta mendukung crawling multi-sumber.
- **Berkas yang dibuat / diubah:**
  - `config.py`: Menambahkan `CRAWL_MIN_TEXT_LEN`, `CRAWL_REQUIRE_IHSG`, dan daftar `CRAWL_SOURCES` default (CNBC Indonesia).
  - `crawler/extractor.py`: Memperluas `extract_article()` dengan fallback selector HTML artikel umum dan metadata tanggal agar kompatibel dengan sumber berita selain CNBC Indonesia.
  - `crawler/crawler.py`: Menambahkan parameter `stop_event` (graceful stop), `sources` (multi-sumber sitemap + seed HTML + cache `robots.txt` per domain), serta `allow_fast_crawl` agar Web UI dapat memakai `crawl_delay` mulai `0.0` detik.
  - `retrieval/background.py`: Menambahkan `stop_crawler()`, `apply_search_settings()`, serta `set_sources()` / `add_source()` pada `BackgroundPipelineManager`.
  - `app.py`: Menambahkan tab **Pengaturan**, tombol **Hentikan** crawler di sidebar, memperluas slider `top-k` hingga `100`, dan memindahkan kontrol metode & `top-k` ke luar `st.form` agar otomatis sinkron.
  - `tests/test_crawler_multisource.py`: Menambahkan unit test untuk ekstraktor multi-sumber, aturan sumber, `stop_event`, dan `BackgroundPipelineManager`.
  - `docs/AI_LOG.md`: Menambahkan entri catatan pengembangan ini.
- **Bagian yang perlu diperiksa manusia:**
  - Jalankan `python run_demo.py` untuk menguji tab **Pengaturan**, auto-sync metode pencarian, `top-k` hingga 100, serta tombol **Mulai** / **Hentikan** crawler.
  - Tinjau `git status` dan lakukan commit bila sudah sesuai.


---

### [2026-12-13] - Sinkronisasi Real-Time Status & Parameter Crawler
- **Tugas:** Memperbaiki tampilan progress artikel terindeks agar sinkron otomatis secara real-time tanpa refresh manual, serta menyinkronkan perubahan parameter crawler dari tab **Pengaturan** ke panel **Crawler korpus (Background)** di sidebar.
- **Berkas yang dibuat / diubah:**
  - `app.py`: Memindahkan status & progress crawler sidebar ke `@st.fragment(run_every=1.5)` saat proses background aktif (auto-rerun `scope="app"` saat selesai), memperbarui `st.session_state["bg_crawl_*"]` saat menyimpan pengaturan crawler, dan mengubah label tombol `"Hentikan"` menjadi `"Stop"` agar tidak terpotong.
  - `docs/AI_LOG.md`: Menambahkan entri catatan perbaikan ini.
- **Bagian yang perlu diperiksa manusia:**
  - Jalankan `python run_demo.py`, coba ubah parameter crawler di tab **Pengaturan** lalu cek panel sidebar, dan pantau progress crawler berjalan otomatis setiap 1.5 detik.


---

### [2026-12-13] - Loading Handler & Error Handler Terpusat
- **Tugas:** Menambahkan komponen loading handler dan error handler terpusat agar proses background (seperti rebuild Dense FAISS setelah stop crawler) dan potensi kegagalan pencarian/indeks/CSV tertangani dengan rapi.
- **Berkas yang dibuat / diubah:**
  - `retrieval/background.py`: Menambahkan pelacakan progres (`dense_progress`), `traceback` (`bm25_trace`, `dense_trace`), serta validasi pola regex pada `add_source()`.
  - `app.py`: Menambahkan `render_loading_state()` dan `render_error_state()` (dengan detail teknis tersembunyi & tombol **Coba Bangun Ulang Indeks**), membungkus `run_single_search()` dan `load_eval_table()` dengan penanganan error aman, serta menghapus pesan statis lama yang meminta refresh manual.
  - `tests/test_crawler_multisource.py`: Menambahkan uji validasi pola regex tidak valid pada `add_source()`.
  - `docs/AI_LOG.md`: Menambahkan entri catatan pembaruan ini.
- **Bagian yang perlu diperiksa manusia:**
  - Jalankan `python run_demo.py` dan uji skenario loading (mis. setelah Stop crawler / ubah model Dense) serta tampilan error.


---

### [2026-12-13] - Perbaikan Warning Terminal Streamlit, Pembaruan README & Notebook, serta Analisis Kesiapan Aplikasi Mandiri
- **Tugas:** Mengatasi warning `local_sources_watcher` (`torchvision`) dan fragment rerun di terminal Streamlit, memperbarui `README.md` dan Langkah 11 `ihsg_search.ipynb`, serta menyusun dokumen analisis kesiapan aplikasi mandiri & Setup Wizard.
- **Berkas yang dibuat / diubah:**
  - `.streamlit/config.toml`: Menambahkan `fileWatcherType = "none"` agar file watcher Streamlit tidak memicu lazy-import `transformers.models.zoedepth` -> `torchvision`.
  - `app.py`: Menjaga `@st.fragment(run_every=1.5)` pada sidebar selalu terpasang sehingga warning `The fragment with id ... does not exist anymore` tidak muncul setelah full-app rerun.
  - `README.md`: Memperbarui struktur proyek, tabel parameter `config.py`, panduan pengujian (`unittest discover -s tests`), serta panduan Web UI & fitur demo (`run_demo.py`).
  - `ihsg_search.ipynb`: Memperbarui petunjuk peluncuran Web UI pada Langkah 11 untuk menyertakan `python run_demo.py`.
  - `docs/READINESS_APP_AND_WIZARD.md`: Dokumen analisis kesiapan proyek menjadi aplikasi mandiri (desktop/browser tersendiri) dan Setup Wizard beserta roadmap bertahap.
  - `docs/AI_LOG.md`: Menambahkan entri catatan pembaruan ini.
- **Bagian yang perlu diperiksa manusia:**
  - Jalankan `python run_demo.py` dan pastikan terminal bebas dari traceback `torchvision` maupun warning fragment.
  - Tinjau dokumen [docs/READINESS_APP_AND_WIZARD.md](READINESS_APP_AND_WIZARD.md) dan `git status` sebelum commit.


---

### [2026-12-13] - Perbaikan Review Pra-Merge & Refactoring Ringkas
- **Tugas:** Menindaklanjuti seluruh catatan review sebelum merge ke `main` sekaligus meringkas kode agar lebih mudah dibaca dan tidak terjadi duplikasi.
- **Berkas yang dibuat / diubah:**
  - `retrieval/hybrid.py`: Menambahkan `HybridRetriever.search_with_details()` agar penggabungan RRF dan rincian peringkat BM25/Dense dihitung dalam 1x pass.
  - `crawler/crawler.py`: Mengekstrak helper `_discover_urls_from_sources()` (memindai sumber baru meski antrean lama belum kosong + cek `robots.txt` pada `sm_url`/`seed_url`) dan menambahkan `update_corpus_urls: bool = True` untuk melindungi `data/corpus_urls.txt` saat dijalankan dari Web UI.
  - `retrieval/background.py`: Menambahkan guard `confirm_rebuild` & pengecekan `_index_thread.is_alive()` pada `apply_search_settings()`, meneruskan `update_corpus_urls=False` dari Web UI, serta mengisi `self.crawler_error`.
  - `app.py`: Dirapikan dari ~760 baris menjadi ~370 baris melalui helper `_render_method_panel()`, memakai 1x encoding Hybrid, mengganti `use_container_width=True` -> `width="stretch"`, menghapus `unsafe_allow_html=True` (`:orange-background[...]`), mengembalikan `alt=`, key deterministik, peringatan `crawl_delay < 2.0`, dan konfirmasi rebuild Dense.
  - `tests/test_crawler_multisource.py`: Menambahkan `setUp`/`tearDown` pemulihan `config.*` serta unit test `search_with_details()` dan guard `confirm_rebuild`.
  - `README.md` & `docs/AI_LOG.md`: Penyelarasan dokumentasi opsi `crawl_delay` dan log pembaruan.
- **Bagian yang perlu diperiksa manusia:**
  - Jalankan `python run_demo.py` untuk menguji ulang Web UI yang sudah diringkas, lalu tinjau `git status` sebelum merge.


---

### [2026-12-13] - Perbaikan Bug & Optimasi Efisiensi (Audit Internal PR #3)
- **Tugas:** Mengatasi seluruh temuan bug (#1–#4) dan inefisiensi (#1–#4) hasil audit proyek.
- **Berkas yang dibuat / diubah:**
  - `app.py`: Memperbaiki short-circuit `(st.success(msg) or st.rerun())` menjadi `if/else` eksplisit (Bug #1), menambahkan invalidasi cache berbasis `mtime` pada `load_eval_table()` (Bug #3), serta menaikkan interval polling fragment menjadi `3.0` detik.
  - `crawler/crawler.py`: Mengganti antrean `list.pop(0)` menjadi `collections.deque` (`O(1)`) dan memperbaiki `_source_already_in_queue()` agar kanal baru pada domain yang sama tetap dipindai (Bug #2).
  - `retrieval/dense.py`: Menambahkan penambahan vektor FAISS secara inkremental (`index.add()`) ketika korpus bertambah sebagai *prefix* tanpa encode ulang dari nol.
  - `retrieval/bm25.py`: Mengoptimalkan pemilihan top-k menggunakan `heapq.nlargest` (`O(N log k)`).
  - `config.py`, `retrieval/background.py`, & `.gitignore`: Menambahkan persistensi pengaturan pengguna ke `data/user_settings.json` (Bug #4).
  - `tests/test_crawler_multisource.py`: Menambahkan pengujian persistensi pengaturan, `heapq.nlargest`, deteksi sumber domain sama, dan indexing FAISS inkremental.
- **Bagian yang perlu diperiksa manusia:**
  - Jalankan `python run_demo.py` dan uji tombol **Mulai** / **Stop** / **Tambah Sumber** serta persistensi pengaturan setelah restart.


---

### [2026-12-13] - Perapihan Pasca-Merge PR #3 (Etika Crawler, Isolasi Pengaturan, & Dokumentasi)
- **Tugas:** Menindaklanjuti catatan review pasca-merge PR #3 agar aturan etika `CRAWL_DELAY >= 2.0` tetap ditegakkan, parameter eksperimen notebook tidak tertimpa `user_settings.json`, kode mati & referensi berkas fiktif dibersihkan, serta kontribusi PR #3 dicatat di `README.md`.
- **Berkas yang dibuat / diubah:**
  - `config.py`: Memindahkan pemanggilan `load_user_settings()` keluar dari level modul agar hanya dijalankan oleh Web UI, serta meng-clamp `CRAWL_DELAY >= 2.0` saat memuat JSON.
  - `crawler/crawler.py`, `retrieval/background.py`, & `app.py`: Menghapus `allow_fast_crawl`, menegakkan batas minimal `crawl_delay >= 2.0` detik di backend dan UI, serta memanggil `config.load_user_settings()` di `get_pipeline_manager()` (`app.py`).
  - `crawler/extractor.py`: Menghapus entri duplikat `div.detail-text` yang tidak pernah dicapai di `_FALLBACK_CONTENT_SELECTORS`.
  - `tests/test_crawler_multisource.py`: Menambahkan `CRAWL_DELAY` ke `setUp`/`tearDown` dan unit test penegakan batas minimal `2.0` detik pada `start_crawler()`, `run_crawler()`, serta `load_user_settings()`.
  - `README.md` & `docs/AI_LOG.md`: Menghapus referensi fiktif `.devcontainer/devcontainer.json` & `docs/PROJECT_ANALYSIS.md`, menyelaraskan keterangan `CRAWL_DELAY`, menambahkan `data/user_settings.json`, serta memperbarui kontribusi **Moch. Raihan Ardani** dari PR #3.
- **Bagian yang perlu diperiksa manusia:**
  - Tinjau `git status` dan diff perubahan sebelum melakukan commit.
