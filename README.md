# Mini Search Engine Berita IHSG (CNBC Indonesia)

Proyek akhir mata kuliah **Information Retrieval** yang membangun mesin pencari berita Indeks Harga Saham Gabungan (IHSG) dari CNBC Indonesia kanal `/market/` dan membandingkan efektivitas serta efisiensi antara **BM25 Okapi** (baseline leksikal), **Dense Retrieval** (`intfloat/multilingual-e5-small` + FAISS), dan **Hybrid Fusion** (Reciprocal Rank Fusion / RRF).

Pertanyaan penelitian:
1. Apakah **Hybrid BM25 + Dense (RRF)** lebih efektif daripada **BM25** saja pada korpus berita pasar modal berbahasa Indonesia?
2. Berapa biaya latensi, konsumsi memori RAM (RSS), dan ukuran indeks yang menyertainya?

---

## Struktur Proyek

```text
ihsg-search/
├── ihsg_search.ipynb         # Notebook utama orchestrator pipeline (Langkah 1-11)
├── app.py                    # Antarmuka web interaktif berbasis Streamlit
├── run_demo.py               # Peluncur cepat Web UI demo
├── config.py                 # Konfigurasi terpusat, parameter, seed, dan path berkas
├── requirements.txt          # Daftar dependensi Python proyek
├── .streamlit/
│   └── config.toml           # Konfigurasi Streamlit (fileWatcherType="none")
├── setup/                    # Widget instalasi dependensi untuk Langkah 1 notebook
├── crawler/                  # Pengambilan korpus multi-sumber (robots.txt, extractor, BFS, UI widget)
├── preprocess/               # Praproses teks bahasa Indonesia (normalisasi, stopword, stemmer)
├── retrieval/                # Retriever BM25, Dense FAISS, Hybrid RRF, dan background pipeline
├── evaluation/               # Pooling, pembaca/audit qrels, metrik efektivitas, efisiensi, signifikansi
├── data/
│   ├── queries.csv           # 25 kueri uji (qid, query)
│   ├── corpus_urls.txt       # Daftar 2.000 URL korpus untuk mode reproduksi
│   └── qrels.csv             # Ground truth relevance judgement manual (500 pasangan)
├── results/
│   ├── per_query.csv         # Skor nDCG@10, AP, RR, P@10 per kueri dan sistem
│   ├── summary.csv           # Ringkasan efektivitas dan efisiensi per sistem
│   ├── significance.csv      # Hasil uji t berpasangan dan uji Wilcoxon
│   ├── error_analysis.csv    # Pemetaan kueri terburuk/terbaik beserta catatan penyebab manual
│   └── top10_evidence.md     # Bukti mentah top-10 hasil tiap sistem untuk 25 kueri
├── docs/
│   ├── AI_LOG.md             # Log transparan penggunaan alat bantu AI
│   └── READINESS_APP_AND_WIZARD.md  # Analisis kesiapan aplikasi mandiri & Setup Wizard
└── tests/
    ├── test_qrels_audit.py         # Unit test audit qrels
    ├── test_crawler_multisource.py # Unit test ekstraktor multi-sumber & background manager
    └── fixtures/
        └── artikel_contoh.html     # Fixture HTML contoh untuk pengujian offline extract_article()
```

Berkas yang **tidak di-commit** (diabaikan melalui `.gitignore` karena hak cipta artikel atau ukuran/turunan lokal): `data/corpus.jsonl`, `data/pool_to_label.csv`, `data/visited_urls.txt`, `data/known_urls.txt`, `data/user_settings.json`, `indexes/`, dan `.venv/`.

---

## Konfigurasi, Parameter, dan Seed Tetap

Seluruh konstanta dikelola terpusat di [config.py](config.py):

| Parameter | Nilai | Keterangan |
|---|---|---|
| `SEED` | `42` | Seed acak tetap untuk `random`, `numpy`, dan pengacakan pooling |
| `TARGET_DOCS` | `2000` | Jumlah artikel korpus target |
| `CRAWL_DELAY` | `2.0` | Jeda minimal antar permintaan HTTP crawler (detik, minimal 2.0) |
| `MAX_FETCHES` | `8000` | Batas aman maksimum pengambilan halaman per sesi |
| `CRAWL_MIN_TEXT_LEN` | `300` | Panjang minimal teks artikel (karakter) |
| `CRAWL_REQUIRE_IHSG` | `True` | Filter wajib memuat kata kunci `ihsg` / `indeks harga saham gabungan` |
| `CRAWL_SOURCES` | `[CNBC Indonesia]` | Daftar sumber crawling aktif (dapat ditambah/diatur via tab **Pengaturan** di Web UI) |
| `BM25_K1` / `BM25_B` | `1.5` / `0.75` | Parameter standar BM25 Okapi (`rank_bm25`) |
| `EMBED_MODEL` | `intfloat/multilingual-e5-small` | Model embedding multibahasa (awalan `passage: ` dan `query: `) |
| `EMBED_MAX_LEN` / `EMBED_BATCH` | `256` / `64` | Panjang sekuens maksimum dan ukuran batch encoding |
| `RRF_K` / `CANDIDATES` | `60` / `100` | Konstanta peredam RRF dan kedalaman kandidat per retriever |
| `POOL_DEPTH` / `EVAL_K` | `10` / `10` | Kedalaman pooling per sistem dan cutoff metrik utama (`nDCG@10`, `P@10`) |

### Ringkasan Praproses Teks (`preprocess/text.py`)
1. Case folding (huruf kecil) dan penghapusan tautan URL (`https?://\S+|www\.\S+`).
2. Tokenisasi regex `[a-z][a-z0-9]*` (catatan desain sengaja: token yang diawali angka seperti `"8.000"` atau `"2025"` tidak diindeks demi konsistensi reprodusibilitas).
3. Normalisasi istilah pasar modal dan mata uang (`idx -> bei`, `dollar/usd -> dolar`, `rp -> rupiah`).
4. Penghapusan token 1 huruf dan stopword Sastrawi + istilah web (`cnbc`, `com`, `www`, `http`, `https`).
5. Stemming Sastrawi dengan `lru_cache(maxsize=50000)`, kecuali 10 istilah domain terproteksi: `{ihsg, bei, ojk, bi, msci, ipo, lq45, emiten, asing, ssi}`.

Teks yang diindeks oleh BM25 dan Dense adalah `judul + ". " + isi`.

---

## Panduan Reproduksi dan Cara Menjalankan

### 1. Persiapan Lingkungan
Buat dan aktifkan virtual environment `.venv`, lalu pasang dependensi dari `requirements.txt`:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Pengambilan Ulang Korpus (Mode Reproduksi)
Karena isi artikel mentah (`data/corpus.jsonl`) tidak disertakan di repositori, korpus yang sama dapat dibangun ulang dari daftar URL di `data/corpus_urls.txt`:
1. Buka `config.py` dan pastikan `CONTACT_EMAIL` diisi alamat email Anda (crawler menolak berjalan jika kosong).
2. Jalankan Langkah 2 dan Langkah 3 pada `ihsg_search.ipynb` (disarankan uji awal dengan `TARGET_DOCS = 20` sebelum menjalankan `2000`). Crawler otomatis mengaktifkan Mode Reproduksi saat `data/corpus_urls.txt` tersedia dan mematuhi `robots.txt` serta jeda `2.0` detik per permintaan.

### 3. Menjalankan Pipeline Notebook (`ihsg_search.ipynb`)
Pilih `.venv` sebagai kernel notebook, lalu jalankan sel kode berurutan dari **Langkah 1** hingga **Langkah 11**:
- Langkah 1–2: Instalasi & konfigurasi.
- Langkah 3: Pengambilan korpus (`data/corpus.jsonl`).
- Langkah 4: Praproses dan pembangunan indeks `indexes/bm25_tokens.pkl` dan `indexes/faiss.index` + `indexes/dense_ids.json`.
- Langkah 5: Pemuatan sistem, pengukuran memori RSS, dan fungsi pencarian `cari(query, metode, k)`.
- Langkah 6–7: Pooling (`data/pool_to_label.csv`), pembacaan label relevansi manual (`data/qrels.csv`), dan audit otomatis kualitas qrels (label, duplikasi, cakupan qid, serta kecocokan docid bila korpus tersedia).
- Langkah 8–10: Evaluasi efektivitas, efisiensi, uji signifikansi, dan pemetaan analisis error.
- Langkah 11: Demonstrasi pencarian `cari()`.

### 4. Menjalankan Pengujian Otomatis

Dari direktori utama proyek, jalankan seluruh unit test (`tests.test_qrels_audit` dan `tests.test_crawler_multisource`):

```powershell
.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Atau setelah mengaktifkan `.venv`:

```powershell
python -m unittest discover -s tests -v
```

Pengujian ini mencakup audit qrels (label, duplikasi, docid terhadap korpus), ekstraksi multi-sumber, aturan URL, `stop_event` crawler, serta `BackgroundPipelineManager`.

### 5. Menjalankan Antarmuka Web Streamlit (`app.py`)
Web UI mendukung **startup instan** (BM25 siap lebih dulu sementara Dense FAISS & crawler berjalan di background dengan sinkronisasi real-time). Jalankan dari direktori root proyek:

```powershell
python run_demo.py
```

Atau langsung lewat Streamlit:

```powershell
.venv\Scripts\python.exe -m streamlit run app.py
```

Fitur utama Web UI:
- **Pencarian berita:** Auto-sync metode (`Bandingkan Semua (3 Kolom)`, `Hybrid RRF`, `BM25 Okapi`, `Dense FAISS`), slider `top-k` hingga `100`, highlight kata kunci, badge peringkat RRF, dan expander transparansi preprocessing.
- **Crawler Background:** Tombol **Mulai** & **Stop** dengan progress bar real-time di sidebar dan auto re-indexing.
- **Ringkasan evaluasi:** Tabel `summary.csv`, grafik `nDCG@10`, `significance.csv`, dan filter `error_analysis.csv`.
- **Pengaturan:** Konfigurasi parameter BM25, Dense, RRF, Crawler, dan manajemen sumber crawling multi-sumber.

---

## Ringkasan Hasil Evaluasi Aktual (2.000 Artikel, 25 Kueri Uji)

### Efektivitas dan Efisiensi (`results/summary.csv`)

| Sistem | Kueri | nDCG@10 | MAP | MRR | P@10 | Latensi Rata-rata (ms) | Latensi P95 (ms) | Memori RSS (MB) | Ukuran Indeks (MB) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| BM25 | 25 | 0.6006 | 0.5242 | 0.8455 | 0.588 | 4.53 | 6.50 | 36.34 | 1.71 |
| Dense | 25 | 0.6692 | 0.5792 | 0.8757 | 0.680 | 25.05 | 27.57 | 1227.34 | 2.96 |
| Hybrid | 25 | 0.7417 | 0.7343 | 0.9280 | 0.696 | 30.87 | 34.83 | 1263.68 | 4.67 |

Catatan pengukuran efisiensi: latensi diukur pada kedalaman 100 dengan 1 putaran pemanasan wajib lalu 5 putaran bergilir (median per kueri); memori RSS diukur pada subproses Python bersih (memuat penuh `torch` dan bobot `multilingual-e5-small`).

### Uji Signifikansi Statistik pada `nDCG@10` (`results/significance.csv`)

| Pasangan Sistem | Selisih Rata-rata | t-statistik | p-value (t-test) | Wilcoxon W | p-value (Wilcoxon) | Signifikan ($\alpha = 0.05$) |
|---|---:|---:|---:|---:|---:|---|
| Hybrid vs BM25 | +0.1411 | 2.5283 | 0.0185 | 56.0 | 0.0072 | Ya (kedua uji) |
| Hybrid vs Dense | +0.0725 | 1.3571 | 0.1874 | 109.0 | 0.2414 | Tidak |
| Dense vs BM25 | +0.0686 | 1.3053 | 0.2042 | 70.0 | 0.1138 | Tidak |

Detail pemetaan per kueri serta analisis penyebab manual tersedia pada [results/error_analysis.csv](results/error_analysis.csv) dan [results/top10_evidence.md](results/top10_evidence.md) (termasuk kueri terburuk `q13`/`q08` dan kueri topik jarang `q15`/`q16`).

---

## Etika, Kepatuhan, Privasi, dan Keterbatasan

- **Etika Crawling:** Crawler mematuhi `robots.txt` CNBC Indonesia, membatasi jeda minimal `2.0` detik (`CRAWL_DELAY=2.0`), menyertakan identitas dan email kontak di `User-Agent`, menangani HTTP 429 dengan jeda 60 detik, dan berhenti otomatis setelah 8 error beruntun.
- **Hak Cipta & Privasi (UU PDP):** Hanya artikel berita publik di kanal `/market/` tanpa data pribadi pengguna yang diproses; isi korpus mentah (`data/corpus.jsonl`) tidak dipublikasikan ke repositori.
- **Bias dan Keterbatasan:** Korpus berasal dari satu media (`cnbcindonesia.com/market/`) tanpa batas periode tetap; relevance judgement disusun oleh penilai internal dari kandidat hasil pooling top-10 (dokumen di luar pool dianggap tidak relevan pada evaluasi).
- **Model & Pustaka Utama:** `intfloat/multilingual-e5-small`, `PySastrawi`, `rank-bm25`, `faiss-cpu`, `sentence-transformers`, `torch`, `numpy`, `pandas`, `scipy`, `psutil`, `ipywidgets`, dan `streamlit`.

---

## Transparansi Penggunaan Alat Bantu AI

Seluruh pekerjaan berbantuan AI dicatat secara kronologis di [docs/AI_LOG.md](docs/AI_LOG.md).

- **Peran Agen AI (Antigravity):** Menyusun kerangka repo dan notebook, mengimplementasikan modul crawler, praproses, BM25, Dense FAISS, Hybrid RRF, pooling, pembaca CSV/qrels, metrik evaluasi, pengukuran latensi/memori terisolasi, uji signifikansi, aplikasi Streamlit `app.py`, melakukan audit serta perbaikan bug, dan menyusun `README.md`.
- **Peran Manusia (100% tanpa agen):** Mengisi `CONTACT_EMAIL` dan menjalankan crawling nyata 2.000 artikel, menyusun 25 kueri uji di `data/queries.csv`, menilai relevansi manual seluruh 500 baris di `data/pool_to_label.csv` menjadi `data/qrels.csv`, meninjau bukti top-10 dan mengisi kolom `catatan_penyebab` di `results/error_analysis.csv`, serta melakukan tinjau diff dan commit Git.

---

## Pembagian Tugas

| Nama | NPM | Cakupan Tugas |
|---|---|---|
| Moch. Dicky Ferdyansyah | 24081010121 | Inisialisasi repo, konfigurasi, crawler & pengumpulan 2.000 artikel, praproses, BM25, Dense FAISS, Hybrid RRF, pooling, evaluasi efektivitas & efisiensi, uji signifikansi, antarmuka web Streamlit (`app.py`), audit & perbaikan bug, dan finalisasi `README.md`. |
| Bagas Novardi Abdurrahman | 24081010005 | Penilaian relevansi manual 500 baris (`data/pool_to_label.csv` -> `data/qrels.csv`), analisis error manual (`catatan_penyebab` pada `results/error_analysis.csv`), audit otomatis kualitas qrels (`evaluation/qrels_audit.py`), unit test (`tests/test_qrels_audit.py`), serta integrasi audit pada Langkah 7 notebook. |
| Moch. Raihan Ardani | 24081010174 | Antarmuka widget `ipywidgets` pada Langkah 1 (`setup/install.py`) dan Langkah 3 (`crawler/ui.py`), modularisasi paket (`config.py`, `setup/`, `crawler/`, `preprocess/`, `retrieval/`, `evaluation/`), pipeline background & Web UI demo (`retrieval/background.py`, mode perbandingan 3 kolom & tab Pengaturan di `app.py`, `run_demo.py`), crawler multi-sumber & graceful stop, optimasi (`search_with_details()`, `deque`, `heapq`, FAISS inkremental), serta unit test `tests/test_crawler_multisource.py`. |
