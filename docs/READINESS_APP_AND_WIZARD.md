# Analisis Kesiapan Proyek: Aplikasi Mandiri (Browser Tersendiri) & Setup Wizard

Dokumen ini menganalisis kesiapan proyek **Mini Search Engine Berita IHSG** (`ihsg-search`) untuk dikemas menjadi **aplikasi mandiri** (berjalan di jendela tersendiri layaknya browser/aplikasi desktop) serta memiliki **Setup Wizard** untuk pengguna akhir.

---

## 1. Ringkasan Kesiapan Saat Ini

| Aspek | Status | Keterangan |
|---|---|---|
| **Arsitektur Backend Modular** | Siap (85%) | Logika sudah terpisah rapi ke `config.py`, `crawler/`, `preprocess/`, `retrieval/`, dan `evaluation/`. |
| **Eksekusi Non-Blocking (Background)** | Siap (85%) | `BackgroundPipelineManager` (`retrieval/background.py`) sudah memisahkan UI dari crawling & indexing via thread. |
| **Antarmuka Pengaturan & Kontrol** | Siap (80%) | Tab **Pengaturan** sudah mendukung ubah parameter BM25, Dense, RRF, Crawler, dan Multi-Sumber secara runtime. |
| **Persistensi Pengaturan ke Disk** | Belum (15%) | Perubahan parameter & sumber baru di UI saat ini hanya tersimpan di memori (`config.*` runtime) dan hilang saat aplikasi ditutup. |
| **Jendela Aplikasi Mandiri (Desktop/App Mode)** | Belum (20%) | Masih mengandalkan `streamlit run app.py` yang membuka tab di browser default pengguna. |
| **Setup Wizard (First-Run Experience)** | Belum (25%) | Baru ada `setup/install.py` untuk lingkungan Jupyter; belum ada alur onboarding terpandu di aplikasi standalone. |
| **Packaging & Installer (`.exe` / Bundle)** | Belum (10%) | Masih membutuhkan instalasi Python + `.venv` + `pip install -r requirements.txt` secara manual. |

---

## 2. Kesiapan Menjadi Aplikasi Mandiri (Seperti Browser Tersendiri)

### Apa yang Sudah Mendukung
1. **UI Web Lengkap di `app.py`:** Seluruh interaksi pencarian, perbandingan 3 metode, evaluasi, dan pengaturan sudah berbasis web UI yang responsif.
2. **Startup Instan:** Aplikasi tidak membeku saat dibuka karena pemuatan/pembangunan indeks Dense FAISS berjalan di background thread, sementara BM25 dan tab evaluasi langsung bisa dipakai.
3. **Mode Offline Parsial:** Setelah korpus (`data/corpus.jsonl`), indeks (`indexes/`), dan bobot model (`intfloat/multilingual-e5-small`) terunduh sekali, pencarian berjalan 100% lokal tanpa internet.

### Celah & Tantangan Teknis yang Harus Diselesaikan
1. **Ketergantungan pada Browser Eksternal & Terminal:**
   - Saat ini `run_demo.py` memanggil `streamlit run app.py` yang membuka tab di Chrome/Edge pengguna dan menyisakan jendela terminal.
2. **Path Relatif terhadap Working Directory:**
   - `config.py` memakai `Path("data")`, `Path("indexes")`, `Path("results")`. Jika aplikasi dipaketkan menjadi `.exe` atau dijalankan dari shortcut, path harus diarahkan ke direktori data pengguna (mis. `%LOCALAPPDATA%\IHSGSearch\`) atau `BASE_DIR = Path(__file__).resolve().parent`.
3. **Ukuran Runtime ML yang Besar:**
   - Paket `torch` + `sentence-transformers` + `faiss-cpu` + bobot model `multilingual-e5-small` memakan **~1.5 GB – 2.2 GB** di disk dan **~1.2 GB RAM** saat aktif.
4. **Persistensi Konfigurasi:**
   - Pengaturan dari tab **Pengaturan** (termasuk sumber crawling tambahan, `CONTACT_EMAIL`, `BM25_K1`, `RRF_K`) perlu disimpan ke file lokal (mis. `user_settings.json`) agar tetap bertahan setelah aplikasi ditutup.

### Pilihan Arsitektur Pembungkus (*Standalone App*)
1. **Opsi A — PyWebView + Streamlit (Paling Cepat, Direkomendasikan untuk Tahap Awal):**
   - Menjalankan server Streamlit di background thread/subproses pada port acak lokal, lalu membuka jendela desktop native menggunakan `pywebview` (memakai Edge WebView2 bawaan Windows).
   - **Kelebihan:** Tidak perlu menulis ulang `app.py`; tampil sebagai jendela aplikasi tersendiri tanpa address bar browser.
   - **Kekurangan:** Masih membawa runtime Streamlit.
2. **Opsi B — FastAPI + Frontend Web Ringan (React/HTML) dalam Electron atau Tauri:**
   - Memisahkan backend Python (`retrieval/`, `crawler/`) menjadi REST API FastAPI, dan UI menjadi aplikasi desktop Electron/Tauri.
   - **Kelebihan:** UX paling mulus, kontrol penuh atas loading/progress/tray icon, ukuran frontend kecil (Tauri).
   - **Kekurangan:** Perlu menulis ulang seluruh UI `app.py` ke HTML/JS.
3. **Opsi C — Edge/Chrome `--app=http://localhost:8501` (Tanpa Dependensi Baru):**
   - Meluncurkan browser Chromium dalam mode `--app` sehingga tampil seperti aplikasi tersendiri tanpa tab/address bar.
   - **Kelebihan:** Nol biaya refactoring.
   - **Kekurangan:** Bergantung pada keberadaan Chrome/Edge di komputer pengguna.

---

## 3. Kesiapan untuk Setup Wizard (*First-Run & Installer*)

Agar pengguna non-teknis dapat memasang dan menjalankan aplikasi tanpa menyentuh terminal atau notebook, dibutuhkan dua lapisan wizard:

### A. Installer Wizard (Level Sistem — mis. Inno Setup / NSIS)
- Mengemas Python *embedded* atau hasil *freeze* (`PyInstaller` / `cx_Freeze`) ke dalam satu `IHSGSearchSetup.exe`.
- Membuat shortcut di Desktop/Start Menu, memilih folder instalasi, dan memastikan direktori data pengguna memiliki izin tulis (bukan di `Program Files` yang read-only).

### B. First-Run Setup Wizard (Di Dalam Aplikasi Saat Pertama Kali Dibuka)
Saat file penanda (mis. `user_settings.json` atau `data/corpus.jsonl`) belum ada, aplikasi menampilkan alur terpandu 4 langkah:
1. **Langkah 1 — Pemeriksaan Lingkungan & Model:** Mengecek ketersediaan cache model `intfloat/multilingual-e5-small` dan menyediakan tombol **Unduh Model** dengan progress bar (atau opsi *Skip / BM25 Only* untuk perangkat ringan).
2. **Langkah 2 — Identitas & Sumber Berita:** Meminta pengguna mengisi `contact_email` (User-Agent crawler) dan memilih sumber berita (`CNBC Indonesia`, atau tambah sumber kustom).
3. **Langkah 3 — Pengadaan Korpus Awal:** Memberi 3 pilihan:
   - *Crawl Cepat* (mis. 50–100 artikel untuk langsung coba),
   - *Mode Reproduksi* (2.000 artikel dari `corpus_urls.txt`), atau
   - *Impor File* (`corpus.jsonl` yang sudah ada).
4. **Langkah 4 — Pembangunan Indeks & Selesai:** Membangun indeks BM25 + FAISS di background, menyimpan `user_settings.json`, lalu langsung masuk ke layar pencarian utama.

---

## 4. Roadmap Rekomendasi

| Fase | Fokus Pekerjaan | Estimasi Kompleksitas |
|---|---|---|
| **Fase 1 (Fondasi)** | Tambah persistensi `user_settings.json` di `config.py`/`retrieval/background.py`, ubah path relatif menjadi absolut berbasis `APP_DATA_DIR`, dan buat alur *First-Run Wizard* di `app.py`. | Rendah–Sedang |
| **Fase 2 (Jendela Mandiri)** | Bungkus `run_demo.py` dengan `pywebview` (atau mode `--app` Chromium) + splash screen loading saat server Streamlit menyala. | Sedang |
| **Fase 3 (Distribusi `.exe`)** | Bundling dengan `PyInstaller` + `Inno Setup` untuk menghasilkan installer Windows siap pakai (dengan perhatian khusus pada ukuran bundle `torch`/`transformers`). | Tinggi |
