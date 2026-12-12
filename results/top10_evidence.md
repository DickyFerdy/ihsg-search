# Bukti Top-10 Hasil Retrieval Seluruh Kueri Uji

Dokumen ini berisi hasil mentah top-10 dari **BM25**, **Dense**, dan **Hybrid (RRF)** untuk seluruh 25 kueri uji, diurutkan menaik berdasarkan selisih `nDCG@10` (`Hybrid - BM25`).

- Format entri: `[rel] Judul (docid)`
- Nilai `rel`: `2` = sangat relevan, `1` = relevan sebagian, `0` = tidak relevan, `-1` = belum dinilai di pool.

## Ringkasan Urutan 25 Kueri

| No | qid | query | BM25 nDCG@10 | Dense nDCG@10 | Hybrid nDCG@10 | diff (Hybrid - BM25) |
|---:|---|---|---:|---:|---:|---:|
| 1 | `q13` | saham penekan IHSG turun paling dalam | 0.671 | 0.420 | 0.236 | -0.434 |
| 2 | `q08` | IPO saham baru di BEI | 0.793 | 0.076 | 0.431 | -0.362 |
| 3 | `q04` | investor asing beli bersih bursa | 0.907 | 0.796 | 0.827 | -0.079 |
| 4 | `q01` | IHSG anjlok | 0.948 | 1.000 | 0.870 | -0.078 |
| 5 | `q21` | capital outflow pasar keuangan | 0.596 | 0.410 | 0.563 | -0.033 |
| 6 | `q12` | trading halt bursa | 1.000 | 1.000 | 1.000 | +0.000 |
| 7 | `q20` | harga emas dan IHSG | 0.954 | 0.954 | 0.958 | +0.004 |
| 8 | `q18` | window dressing akhir tahun | 0.993 | 0.973 | 1.000 | +0.007 |
| 9 | `q11` | IHSG rekor tertinggi sepanjang masa | 0.804 | 0.818 | 0.863 | +0.059 |
| 10 | `q03` | asing net sell saham | 0.816 | 0.761 | 0.880 | +0.064 |
| 11 | `q07` | saham bank big caps naik | 0.396 | 0.739 | 0.495 | +0.099 |
| 12 | `q19` | saham BUMN | 0.848 | 0.790 | 0.968 | +0.120 |
| 13 | `q23` | prediksi IHSG sepekan ke depan | 0.569 | 0.628 | 0.698 | +0.129 |
| 14 | `q24` | saham teknologi GOTO | 0.635 | 0.796 | 0.772 | +0.136 |
| 15 | `q10` | saham batu bara dan tambang | 0.298 | 0.680 | 0.435 | +0.137 |
| 16 | `q14` | sentimen global Wall Street pengaruh IHSG | 0.562 | 0.588 | 0.706 | +0.144 |
| 17 | `q02` | IHSG ditutup menguat | 0.838 | 0.927 | 1.000 | +0.162 |
| 18 | `q09` | aturan OJK pasar modal | 0.551 | 0.919 | 0.790 | +0.239 |
| 19 | `q22` | rebalancing MSCI saham Indonesia | 0.583 | 0.954 | 0.841 | +0.258 |
| 20 | `q05` | pelemahan rupiah dampak ke pasar saham | 0.291 | 0.637 | 0.615 | +0.324 |
| 21 | `q25` | harga minyak dan komoditas pengaruh bursa | 0.207 | 0.851 | 0.575 | +0.368 |
| 22 | `q15` | dividen emiten | 0.000 | 0.000 | 0.387 | +0.387 |
| 23 | `q06` | suku bunga Bank Indonesia dan saham perbankan | 0.453 | 0.589 | 0.875 | +0.422 |
| 24 | `q17` | inflasi dan pasar modal | 0.300 | 0.425 | 0.757 | +0.457 |
| 25 | `q16` | laba bersih emiten perbankan | 0.000 | 0.000 | 1.000 | +1.000 |

## 1. `q13` — saham penekan IHSG turun paling dalam

`BM25=0.671` | `Dense=0.420` | `Hybrid=0.236` | `diff=-0.434`

| Rank | BM25 | Dense | Hybrid |
|---:|---|---|---|
| 1 | [2] Penyebab IHSG Kembali di Zona Merah, Sesi 1 Turun 0,97% (`d2e1159477a`) | [1] Asing Pilih Serok 10 Saham Ini Kala IHSG Ambruk (`d1db5e6912b`) | [0] IHSG Dibuka Lagi, Penurunan Berkurang Jadi 8% (`d0eb5bb9bcd`) |
| 2 | [2] IHSG Anjlok 1,53% Balik ke Level 6.267 Terseret Kinerja Saham Ini (`de09a35496b`) | [0] Breaking News! IHSG Turun 1,51% ke Bawah 6.050 (`d501ec00146`) | [1] IHSG Dalam Tekanan, Asing Bergerak ke Saham Ini (`d59a5c4ac21`) |
| 3 | [0] Saham HSC Resmi Keluar dari IHSG Hari Ini, Begini Penjelasan Bos BEI (`d67cf6005a4`) | [1] IHSG Dalam Tekanan, Asing Bergerak ke Saham Ini (`d59a5c4ac21`) | [1] IHSG Turun ke 6.200, Asing Net Sell Jumbo 10 Saham Ini (`d88c195b3bd`) |
| 4 | [0] IHSG Dibuka Lagi, Penurunan Berkurang Jadi 8% (`d0eb5bb9bcd`) | [0] Ujian Belum Berakhir, IHSG Bersikeras Bertahan di 7.000 (`d34df362598`) | [0] Ujian Belum Berakhir, IHSG Bersikeras Bertahan di 7.000 (`d34df362598`) |
| 5 | [2] IHSG Suram! Masih Pagi Turun 1,5%, Ternyata Ini Biang Keroknya (`d81d738e9ac`) | [1] Breaking: IHSG Dibuka Jatuh 9,19%, Langsung Trading Halt (`dec705dbb4a`) | [1] Breaking! IHSG Tiba-Tiba Turun 1% (`de49e1edad2`) |
| 6 | [0] Kinerja IHSG Sepanjang Tahun Berjalan Ternyata Terburuk di Dunia (`d80a952b713`) | [1] IHSG Lesu Usai Cetak Rekor, Asing Kompak Lego 10 Saham Ini (`d0b76fd1d19`) | [0] Breaking News! IHSG Turun 1,51% ke Bawah 6.050 (`d501ec00146`) |
| 7 | [1] Penyebab IHSG Lesu, Pagi-Pagi Turun hingga 1% (`d39ee955467`) | [0] Breaking News! IHSG Turun 1% (`d162271c2d5`) | [1] Tiba-Tiba IHSG Turun 1% Lebih, Ini Penyebabnya (`d8701abedc6`) |
| 8 | [1] IHSG Turun ke 6.200, Asing Net Sell Jumbo 10 Saham Ini (`d88c195b3bd`) | [2] IHSG Sesi I Turun 0,33%, Saham Konglomerat Ambruk (`d83ed8dae35`) | [1] IHSG Turun ke 6.300, Asing Kompak Lego 10 Saham Ini (`d7202bdd4c4`) |
| 9 | [1] Tiba-Tiba IHSG Turun 1% Lebih, Ini Penyebabnya (`d8701abedc6`) | [2] IHSG Terkapar, Pemerintah Berencana Buat Indeks Nikel (`d392d5e0176`) | [1] IHSG Anjlok 11,57%, 10 Saham Ini Dibuang Asing (`d14625700cc`) |
| 10 | [0] IHSG Lemas di Sesi 2, Ditutup Turun 0,89% (`d91d3cb7221`) | [1] Breaking! IHSG Tiba-Tiba Turun 1% (`de49e1edad2`) | [0] RI Kena Getah Perang di Timur Tengah, IHSG Anjlok 2% Lebih (`dc3c3fc837a`) |

## 2. `q08` — IPO saham baru di BEI

`BM25=0.793` | `Dense=0.076` | `Hybrid=0.431` | `diff=-0.362`

| Rank | BM25 | Dense | Hybrid |
|---:|---|---|---|
| 1 | [2] Euforia IPO, IHSG Sesi I Naik 0,19% (`d23710fa9b3`) | [0] BEI Ubah Aturan, Mulai 2 November Saham HSC Tak Masuk Kriteria IHSG (`d7e977ae5db`) | [1] Video: Dongkrak IHSG, Bos MI Dorong Pegadaian Cs IPO Saham di BEI (`d54b7012077`) |
| 2 | [0] IHSG Naik 8 Hari Beruntun, Analis Ungkap Penyebabnya (`d73178266ee`) | [0] Penurunan IHSG Bisa Bikin Banyak Orang Kaya Baru, Ini Ciri-Cirinya (`d4d0c85ca92`) | [0] BEI Ubah Aturan, Mulai 2 November Saham HSC Tak Masuk Kriteria IHSG (`d7e977ae5db`) |
| 3 | [1] Video: Dongkrak IHSG, Bos MI Dorong Pegadaian Cs IPO Saham di BEI (`d54b7012077`) | [1] Video: Dongkrak IHSG, Bos MI Dorong Pegadaian Cs IPO Saham di BEI (`d54b7012077`) | [2] Tren IPO Jumbo Meningkat, IHSG di 2022 Berpotensi Naik 13-15% (`d813e1d5b42`) |
| 4 | [1] Video: IHSG Naik Didorong IPO & Saham Prajogo Pangestu, Rupiah Melemah (`d9b49089c34`) | [0] BEI Pamer IHSG 22 Kali Rekor Tahun Ini, 21 Kali di Era Purbaya (`d1e3cc8a8b3`) | [0] BEI Keluarkan 81 Saham HSC dari IHSG Mulai Hari Ini (`d828b2ef578`) |
| 5 | [0] IHSG Ambruk 3,8%, Lo Kheng Hong: Peluang Emas (`dfea41ffe53`) | [0] Terpukul Isu MSCI, BEI Minta Investor Institusi Lokal Topang IHSG (`d50fe3dcd6d`) | [0] Penurunan IHSG Bisa Bikin Banyak Orang Kaya Baru, Ini Ciri-Cirinya (`d4d0c85ca92`) |
| 6 | [0] IHSG to The Moon! Bursa AS, Australia Hingga Inggris Kalah (`d3ea2db9b7c`) | [0] BEI Berlakukan Papan Pemantauan Khusus, Ada Efek ke IHSG? (`d131a16c7ce`) | [0] Bakal Ada 300 Saham HSC Baru, 383 Emiten Keluar dari Perhitungan IHSG (`d0ca48b68f9`) |
| 7 | [1] JP Morgan Proyeksi IHSG di 2022 Tembus Level 7.800 (`d42a21a7736`) | [0] Video: Trading Halt Dibuka, IHSG Kembali Anjlok Lebih Dari 6% (`db8a264e78d`) | [1] IHSG Menguat, Saham EBT Jadi Primadona (`d390453dada`) |
| 8 | [2] Tren IPO Jumbo Meningkat, IHSG di 2022 Berpotensi Naik 13-15% (`d813e1d5b42`) | [0] Bakal Ada 300 Saham HSC Baru, 383 Emiten Keluar dari Perhitungan IHSG (`d0ca48b68f9`) | [0] Terpukul Isu MSCI, BEI Minta Investor Institusi Lokal Topang IHSG (`d50fe3dcd6d`) |
| 9 | [0] Transaksi di IHSG Mendadak Sepi, Ada Apa? (`d0cf4c775e5`) | [0] Bos BEI Buka Suara Usai IHSG Anjlok Sampai 4% Hari Ini (`d0bb49a37b5`) | [0] Saham HSC Nambah 300, Bobot 6,16% IHSG Ikut Dikeluarkan (`daaf7c34bc2`) |
| 10 | [0] IHSG Menguat dan Balik ke Level 6.900 Digendong Deretan Saham Ini (`d6061d3e892`) | [0] Saham HSC Nambah 300, Bobot 6,16% IHSG Ikut Dikeluarkan (`daaf7c34bc2`) | [0] Video: Trading Halt Dibuka, IHSG Kembali Anjlok Lebih Dari 6% (`db8a264e78d`) |

## 3. `q04` — investor asing beli bersih bursa

`BM25=0.907` | `Dense=0.796` | `Hybrid=0.827` | `diff=-0.079`

| Rank | BM25 | Dense | Hybrid |
|---:|---|---|---|
| 1 | [2] IHSG Melesat Di Atas 1%, Asing Borong 10 Saham Ini (`d1a921c2ce3`) | [2] IHSG Tembus Level 6.500, Asing Ketahuan Borong Saham Ini (`d9096750d5f`) | [2] IHSG Tembus Level 6.300, Asing Balik Borong Bank Jumbo (`d3bf7c82ba1`) |
| 2 | [2] Asing Terciduk Diam-Diam Borong 10 Saham Ini Kala IHSG Volatil (`d747672c0f8`) | [2] IHSG Tembus Level 6.300, Asing Balik Borong Bank Jumbo (`d3bf7c82ba1`) | [2] Asing Diam-Diam Borong Saham Ini Saat IHSG Menguat (`d63bc3fdb6f`) |
| 3 | [2] Asing Diam-Diam Borong Saham Ini Saat IHSG Menguat (`d63bc3fdb6f`) | [2] Asing Diam-Diam Borong Saham Ini Saat IHSG Menguat (`d63bc3fdb6f`) | [1] Hari Kelima IHSG di Zona Merah, Asing Kabur dari Saham Ini (`d3827d8645d`) |
| 4 | [2] IHSG Tembus Level 6.300, Asing Balik Borong Bank Jumbo (`d3bf7c82ba1`) | [1] Volatilitas IHSG Masih Tinggi, Intip Pergerakan Asing di Sesi 1 (`d495c960cd3`) | [2] IHSG Melesat Di Atas 1%, Asing Borong 10 Saham Ini (`d1a921c2ce3`) |
| 5 | [2] 10 Saham Ini Diam-Diam Diborong Asing Kala IHSG Tertekan (`dbfddba08e5`) | [2] Asing Akumulasi Saham Ini Saat IHSG Sentuh 9.000 (`d79a8a135c0`) | [1] Volatilitas IHSG Masih Tinggi, Intip Pergerakan Asing di Sesi 1 (`d495c960cd3`) |
| 6 | [2] IHSG Lanjut Naik Tipis, Asing Serok 10 Saham Ini (`de9415c0779`) | [1] IHSG Melemah, Asing Ramai-Ramai Jual Deretan Saham Ini (`dbd3cdc94a8`) | [2] Saat IHSG Anjlok, Asing Ternyata Berburu Saham Ini (`dac16c1f6d6`) |
| 7 | [1] Asing Ternyata Kompak Lego 10 Saham Ini Saat IHSG Koreksi (`dd44f049c59`) | [2] Asing Masih Borong Saham Bank Meski IHSG Lesu (`db6fea296ee`) | [2] Investor Asing Kompak Serok 10 Saham Ini Saat IHSG Melemah (`d2e2ff4bebe`) |
| 8 | [2] IHSG Ambruk Sebelum Long Weekend, Asing Terciduk Serok 10 Saham Ini (`d62cab4bb6b`) | [1] Hari Kelima IHSG di Zona Merah, Asing Kabur dari Saham Ini (`d3827d8645d`) | [2] Asing Terciduk Diam-Diam Borong 10 Saham Ini Kala IHSG Volatil (`d747672c0f8`) |
| 9 | [1] Asing Terciduk Lepas 10 Saham Ini Kala Koreksi IHSG Berlanjut (`d3f6e9f302c`) | [2] Asing Berburu Bank dan Komoditas Saat IHSG Terkoreksi (`dc948525011`) | [2] IHSG Tembus Level 6.500, Asing Ketahuan Borong Saham Ini (`d9096750d5f`) |
| 10 | [2] IHSG Cetak Rekor, Asing Terciduk Serok 10 Saham Ini (`d3456dcbb88`) | [1] Saham Komoditas Ramai Dilepas Asing Kala IHSG Melesat (`dcc6b972531`) | [1] IHSG Ambruk 3%, Saham Ini Masuk Keranjang Jual Asing (`df51205a7e7`) |

## 4. `q01` — IHSG anjlok

`BM25=0.948` | `Dense=1.000` | `Hybrid=0.870` | `diff=-0.078`

| Rank | BM25 | Dense | Hybrid |
|---:|---|---|---|
| 1 | [2] Anjlok di Awal Pekan, Apa Sentimen Pemberat IHSG? (`de921a62348`) | [2] IHSG Anjlok, Varian Baru Corona India Bikin Investor Was-Was (`d68bbf5cc5f`) | [2] Anjlok di Awal Pekan, Apa Sentimen Pemberat IHSG? (`de921a62348`) |
| 2 | [2] IHSG Anjlok 2%, Bos Bursa: Fundamental Bagus (`daf5819f324`) | [2] Anjlok di Awal Pekan, Apa Sentimen Pemberat IHSG? (`de921a62348`) | [2] RI Kena Getah Perang di Timur Tengah, IHSG Anjlok 2% Lebih (`dc3c3fc837a`) |
| 3 | [2] RI Kena Getah Perang di Timur Tengah, IHSG Anjlok 2% Lebih (`dc3c3fc837a`) | [2] Video: IHSG Ambruk Nyaris 2%, Efek Trump Menang (`dd79e884ebe`) | [1] Usai Anjlok Kemarin, IHSG Sesi I Menguat ke Level 7.137 (`d2ab6082bc5`) |
| 4 | [2] Pesta Diskon Saham! IHSG Anjlok Lebih dari 2% Lagi (`db11be73f9c`) | [2] Video: IHSG Anjlok Nyaris 1%, Siapa Biang Keroknya? (`d8bb3c81434`) | [2] IHSG Anjlok, Varian Baru Corona India Bikin Investor Was-Was (`d68bbf5cc5f`) |
| 5 | [2] Video: Sentimen Ini Bikin Rupiah Merana & IHSG Anjlok Lebih Dari 1% (`d3861dc895d`) | [2] IHSG Terjun Bebas, Ada Apa? (`d359a01a0b7`) | [1] Video: IHSG Gagal Reli Hingga Harga Emas & Minyak Anjlok (`d05ce1c9e4f`) |
| 6 | [1] Usai Anjlok Kemarin, IHSG Sesi I Menguat ke Level 7.137 (`d2ab6082bc5`) | [2] Video: IHSG Ambles 1% Lebih, Ternyata Ini Penyebabnya! (`de2b4939b0f`) | [2] Video: IHSG Anjlok, Tinggalkan Level Psikologis 8.100 (`d5bd7f17760`) |
| 7 | [2] IHSG Anjlok! Purbaya: Saya 15 Tahun di Pasar, Kita Perbaiki (`df2b30f919e`) | [2] Video: IHSG Ditutup Anjlok 1 % Hingga Timur Tengah Kian Memanas (`d4afcfedb29`) | [2] IHSG Terjun Bebas, Ada Apa? (`d359a01a0b7`) |
| 8 | [2] Breaking News! IHSG Anjlok 1% ke 8.236 (`d72a7ae23cf`) | [2] Video: Buka-bukaan Fakta di Balik Jatuhnya IHSG (`d4c4fa1719f`) | [2] Breaking News! IHSG Anjlok 1%, Tinggalkan Level 8.000 (`dd60fe545cf`) |
| 9 | [2] Breaking News! IHSG Tiba-Tiba Anjlok 2,04% ke level 8.153 (`d2b2a5d4029`) | [2] Video: IHSG Anjlok, Tinggalkan Level Psikologis 8.100 (`d5bd7f17760`) | [2] Video: Anjlok Lebih Dari 1%, IHSG Melemah ke Level 7.500-an (`dcb91d7601d`) |
| 10 | [2] Video: Anjlok Lebih Dari 1%, IHSG Melemah ke Level 7.500-an (`dcb91d7601d`) | [2] RI Kena Getah Perang di Timur Tengah, IHSG Anjlok 2% Lebih (`dc3c3fc837a`) | [2] Video: IHSG Sempat Trading Halt, Seberapa Parah Ekonomi RI? (`d6915c570d4`) |

## 5. `q21` — capital outflow pasar keuangan

`BM25=0.596` | `Dense=0.410` | `Hybrid=0.563` | `diff=-0.033`

| Rank | BM25 | Dense | Hybrid |
|---:|---|---|---|
| 1 | [2] Video: Masih Penuh Tekanan, IHSG "Terancam" Merosot ke Level 7.000-an (`d1509a80f51`) | [1] Video: Awal Pekan Banyak Kabar Genting, IHSG & Rupiah Kompak Tertekan (`d0d0daa5993`) | [1] Video: Trump Menang Pilpres AS,Rupiah Anjlok & IHSG Melemah ke7.300-an (`d282933d3ed`) |
| 2 | [1] Video: Trump Menang Pilpres AS,Rupiah Anjlok & IHSG Melemah ke7.300-an (`d282933d3ed`) | [0] Video: Saham Bank Big Cap Melesat, IHSG Tembus Level 7.500 (`d4d625ee7aa`) | [2] Video: Masih Penuh Tekanan, IHSG "Terancam" Merosot ke Level 7.000-an (`d1509a80f51`) |
| 3 | [0] Video: Perang Dagang Masih Panas, IHSG Kuat Bertahan di 6.400-an? (`d2e3f1a7921`) | [1] Video: Trump Menang Pilpres AS,Rupiah Anjlok & IHSG Melemah ke7.300-an (`d282933d3ed`) | [0] Video: Nasib Rupiah & IHSG Hadapi Efek Suku Bunga The Fed Naik (`de8ab5a9043`) |
| 4 | [0] Video: Selamatkan IHSG & Rupiah, Investor Butuh Aksi Nyata Pemerintah (`d110e5b62ef`) | [0] Video: Kondisi Fiskal RI Masih Berat, IHSG & Rupiah Tumbang (`d6e77110ac7`) | [0] Video: Gebrakan Trump Belum Usai, IHSG & Rupiah Malah Kompak Menguat (`d743bf31bd8`) |
| 5 | [0] Video: Nasib Rupiah & IHSG Hadapi Efek Suku Bunga The Fed Naik (`de8ab5a9043`) | [2] IHSG Sudah Anjlok 10% Sebulan! Asing Kabur, Terendah Sejak Covid-19 (`de445a35e1a`) | [0] Video: Perang Dagang Masih Panas, IHSG Kuat Bertahan di 6.400-an? (`d2e3f1a7921`) |
| 6 | [1] Video: Asing Hati-hati Masuk Perbankan, IHSG Dihantui Ketidakpastian (`ded184cbe4a`) | [0] Video: Gebrakan Trump Belum Usai, IHSG & Rupiah Malah Kompak Menguat (`d743bf31bd8`) | [0] Analis Ungkap Alasan IHSG Anjlok 4%, Investor Wajib Pantau Hal Ini (`d5afa01ce72`) |
| 7 | [0] IHSG Dibuka di Level 8.700 Pagi Ini Jelang Pengumuman BI Rate (`de0012a18d8`) | [0] Video: Trump Bikin Geger! Rupiah Amblas & IHSG Ambruk Lebih Dari 2% (`d895989da95`) | [0] Video: Selamatkan IHSG & Rupiah, Investor Butuh Aksi Nyata Pemerintah (`d110e5b62ef`) |
| 8 | [1] Volatilitas IHSG Masih Tinggi, Intip Pergerakan Asing di Sesi 1 (`d495c960cd3`) | [0] Video: Investor Pantau Perang-Pilpres AS, IHSG & Rupiah Kompak Melemah (`d82abefa38b`) | [0] Video: Ramalan Pengelola Dana Soal Nasib IHSG & Rupiah Akhir 2024 (`df98c9d8d78`) |
| 9 | [0] IHSG Dibuka Menguat, Tapi Langsung Balik Arah ke Zona Merah (`dae0f85e95b`) | [1] Video: Dihantam Isu Ganda, Tekanan IHSG & Rupiah Masih Sangat Besar (`d852f83a465`) | [1] Video: The Fed Untungkan Pasar RI, IHSG-Rupiah Siap Banjir Dana Asing (`dabb1fd76dd`) |
| 10 | [0] Analis Ungkap Alasan IHSG Anjlok 4%, Investor Wajib Pantau Hal Ini (`d5afa01ce72`) | [0] Video: Nasib Rupiah & IHSG Hadapi Efek Suku Bunga The Fed Naik (`de8ab5a9043`) | [2] IHSG Sudah Anjlok 10% Sebulan! Asing Kabur, Terendah Sejak Covid-19 (`de445a35e1a`) |

## 6. `q12` — trading halt bursa

`BM25=1.000` | `Dense=1.000` | `Hybrid=1.000` | `diff=+0.000`

| Rank | BM25 | Dense | Hybrid |
|---:|---|---|---|
| 1 | [2] Jika Anjlok 8%, IHSG Bakal di Trading Halt! Ini Penjelasannya (`d49b73f426e`) | [2] Video: IHSG Ambruk 5% & BEI Berlakukan "Trading Halt" (`db884920853`) | [2] Jika Anjlok 8%, IHSG Bakal di Trading Halt! Ini Penjelasannya (`d49b73f426e`) |
| 2 | [2] Trading Halt 8%, Tapi IHSG Dibuka Turun 9,19%, Ini Penjelasannya (`d3f847875a2`) | [2] Video: IHSG Sempat Trading Halt Lagi, Bursa Saham RI Masih Kelabu (`d236d26486a`) | [2] Video: IHSG Ambruk 5% & BEI Berlakukan "Trading Halt" (`db884920853`) |
| 3 | [2] Potret Bursa Kena Trading Halt! IHSG Ambruk 8% (`df13b5e1ebd`) | [2] Video: IHSG Kena Trading Halt, BEI Buka Suara (`de50867090e`) | [2] Video: IHSG Sempat Trading Halt Lagi, Bursa Saham RI Masih Kelabu (`d236d26486a`) |
| 4 | [2] Trading Halt di IHSG Bikin Heboh, Airlangga Mau Tinjau Aturannya (`da3accad196`) | [2] Jika Anjlok 8%, IHSG Bakal di Trading Halt! Ini Penjelasannya (`d49b73f426e`) | [2] Potret Bursa Kena Trading Halt! IHSG Ambruk 8% (`df13b5e1ebd`) |
| 5 | [2] Video: Trading Halt Dibuka, IHSG Kembali Anjlok Lebih Dari 6% (`db8a264e78d`) | [2] Video: Trading Halt Dibuka, IHSG Kembali Anjlok Lebih Dari 6% (`db8a264e78d`) | [2] Video: Trading Halt Dibuka, IHSG Kembali Anjlok Lebih Dari 6% (`db8a264e78d`) |
| 6 | [2] Video: IHSG Sempat Trading Halt Lagi, Bursa Saham RI Masih Kelabu (`d236d26486a`) | [2] Potret Bursa Kena Trading Halt! IHSG Ambruk 8% (`df13b5e1ebd`) | [2] Video: IHSG Kena Trading Halt, BEI Buka Suara (`de50867090e`) |
| 7 | [2] Video: IHSG Ambruk 5% & BEI Berlakukan "Trading Halt" (`db884920853`) | [2] Breaking: Trading Halt! IHSG Ambruk 8% Gara-Gara MSCI (`d73779e8a7e`) | [2] Trading Halt 8%, Tapi IHSG Dibuka Turun 9,19%, Ini Penjelasannya (`d3f847875a2`) |
| 8 | [2] IHSG Trading Halt Ke-6 Kali (`d680718df2e`) | [2] IHSG Dibuka Langsung Trading Halt, Ini Penjelasan BEI (`dfbebc60c4a`) | [2] IHSG Trading Halt Ke-6 Kali (`d680718df2e`) |
| 9 | [2] Video: IHSG Kena Trading Halt, BEI Buka Suara (`de50867090e`) | [2] IHSG Dihentikan 30 Menit, Buka Lagi Pukul 09:28 WIB (`de02d0577e4`) | [2] IHSG Dibuka Langsung Trading Halt, Ini Penjelasan BEI (`dfbebc60c4a`) |
| 10 | [2] IHSG Dibuka Langsung Trading Halt, Ini Penjelasan BEI (`dfbebc60c4a`) | [2] IHSG Trading Halt Ke-6 Kali (`d680718df2e`) | [2] Trading Halt di IHSG Bikin Heboh, Airlangga Mau Tinjau Aturannya (`da3accad196`) |

## 7. `q20` — harga emas dan IHSG

`BM25=0.954` | `Dense=0.954` | `Hybrid=0.958` | `diff=+0.004`

| Rank | BM25 | Dense | Hybrid |
|---:|---|---|---|
| 1 | [2] Video: IHSG Ditutup Terkoreksi Hingga Harga Emas "Terbakar" (`d1ba7f7fefa`) | [2] Video: IHSG Menguat Hingga Harga Emas Antam Tembus Rp 2 Jutaan (`d864fc01530`) | [2] Video: IHSG Ditutup Terkoreksi Hingga Harga Emas "Terbakar" (`d1ba7f7fefa`) |
| 2 | [2] Video: IHSG Menguat Hingga Harga Emas Antam Tembus Rp 2 Jutaan (`d864fc01530`) | [2] Video: IHSG Ditutup Terkoreksi Hingga Harga Emas "Terbakar" (`d1ba7f7fefa`) | [2] Video: IHSG Menguat Hingga Harga Emas Antam Tembus Rp 2 Jutaan (`d864fc01530`) |
| 3 | [2] Video: IHSG Gagal Reli Hingga Harga Emas & Minyak Anjlok (`d05ce1c9e4f`) | [2] Video: IHSG Gagal Reli Hingga Harga Emas & Minyak Anjlok (`d05ce1c9e4f`) | [2] Video: IHSG Gagal Reli Hingga Harga Emas & Minyak Anjlok (`d05ce1c9e4f`) |
| 4 | [2] Video: IHSG Menguat Hingga Harga Emas Cetak Rekor Baru (`d3af2a0987e`) | [2] Video: IHSG Menguat Hingga Harga Emas Cetak Rekor Baru (`d3af2a0987e`) | [2] Video: IHSG Menguat Hingga Harga Emas Cetak Rekor Baru (`d3af2a0987e`) |
| 5 | [0] IHSG Nyaman di Zona Hijau, Intip 5 Rekomendasi Saham Hari Ini (`d3fb59bcc54`) | [0] Video: IHSG Anjlok, Saham Konglomerat Rontok (`d1190eba14f`) | [1] Video: IHSG Ditutup Anjlok 1 % Hingga Timur Tengah Kian Memanas (`d4afcfedb29`) |
| 6 | [1] Meski Tertekan Kinerja BUMI, IHSG Naik 0,27% Ditopang Saham Emas (`d742aa4f267`) | [1] Video: IHSG Ditutup Anjlok 1 % Hingga Timur Tengah Kian Memanas (`d4afcfedb29`) | [0] Video: BI Rate Ditahan, IHSG Menguat Lebih 1% & Tembus 6.400 (`d620494985d`) |
| 7 | [0] Panik IHSG Ambruk 3%! Investor Berebut Keluar dari Saham Prajogo (`d9afd5bd547`) | [0] Video: IHSG & Rupiah Ambruk Berjamaah, Ada Apa? (`d31143b51f5`) | [0] Breaking! IHSG Melesat 1% Lebih Terkerek Kinerja Saham Konglo (`dc91cd52c0a`) |
| 8 | [0] IHSG Anjlok Parah, Lo Kheng Hong Malah Bilang Gini (`d4a97a70175`) | [0] Video: IHSG Ditutup Hijau Hingga Dampak Pemangkasan Bunga The Fed (`d53133bb281`) | [0] IHSG Meroket Hari Ini, Ini Pemicunya (`dbafbcd6bf5`) |
| 9 | [0] IHSG Tiba-Tiba Ambruk, Analis Tunjuk Tensi Panas Geopolitik Global (`d1a7ff3428a`) | [0] Video: BI Rate Ditahan, IHSG Menguat Lebih 1% & Tembus 6.400 (`d620494985d`) | [0] Breaking News! IHSG Makin Ambruk, Sudah Jeblok 4,35% (`d85b4a9d94e`) |
| 10 | [0] Bikin Kaget Tiba-Tiba Ambruk, Ini Penyebab IHSG Anjlok 3% (`d94e5a97e7d`) | [0] Video: IHSG Ambruk Nyaris 2%, Efek Trump Menang (`dd79e884ebe`) | [0] IHSG Anjlok Parah, Lo Kheng Hong Malah Bilang Gini (`d4a97a70175`) |

## 8. `q18` — window dressing akhir tahun

`BM25=0.993` | `Dense=0.973` | `Hybrid=1.000` | `diff=+0.007`

| Rank | BM25 | Dense | Hybrid |
|---:|---|---|---|
| 1 | [2] Video: Anomali, 2022 IHSG Gagal Window Dressing? (`dce90cc147c`) | [2] IHSG Menguat 1,97%, Window Dressing Sudah Dimulai? (`d52fbca30a5`) | [2] Video: Anomali, 2022 IHSG Gagal Window Dressing? (`dce90cc147c`) |
| 2 | [2] IHSG Menguat 1,97%, Window Dressing Sudah Dimulai? (`d52fbca30a5`) | [2] Video: Anomali, 2022 IHSG Gagal Window Dressing? (`dce90cc147c`) | [2] IHSG Menguat 1,97%, Window Dressing Sudah Dimulai? (`d52fbca30a5`) |
| 3 | [2] Window Dressing Dimulai, IHSG Masuk Zona Hijau (`d958fa90772`) | [2] Ukur Potensi Loncatan IHSG di Akhir Perdagangan 2019 (`d3b2c0c7e50`) | [2] Window Dressing Dimulai, IHSG Masuk Zona Hijau (`d958fa90772`) |
| 4 | [2] Ukur Potensi Loncatan IHSG di Akhir Perdagangan 2019 (`d3b2c0c7e50`) | [2] Window Dressing Dimulai, IHSG Masuk Zona Hijau (`d958fa90772`) | [2] Ukur Potensi Loncatan IHSG di Akhir Perdagangan 2019 (`d3b2c0c7e50`) |
| 5 | [2] Video: Window Dressing Tipis, ke Mana Arah IHSG Akhir Tahun? (`d02c743448a`) | [2] Video: Window Dressing Tipis, ke Mana Arah IHSG Akhir Tahun? (`d02c743448a`) | [2] Video: Window Dressing Tipis, ke Mana Arah IHSG Akhir Tahun? (`d02c743448a`) |
| 6 | [1] Net Buy Asing Meningkat, IHSG Pertahankan Level 6.500-an (`d360ce464f4`) | [2] Video: Kulik Prospek IHSG di Momen Window Dressing (`d8d8a5897bb`) | [2] Video: Kulik Prospek IHSG di Momen Window Dressing (`d8d8a5897bb`) |
| 7 | [2] Video: Kulik Prospek IHSG di Momen Window Dressing (`d8d8a5897bb`) | [2] Video: IHSG & Rupiah Melemah, Window Dressing - Bunga The Fed Dinanti (`d9ac4948c9e`) | [2] Video: IHSG & Rupiah Melemah, Window Dressing - Bunga The Fed Dinanti (`d9ac4948c9e`) |
| 8 | [2] Video: IHSG & Rupiah Melemah, Window Dressing - Bunga The Fed Dinanti (`d9ac4948c9e`) | [0] Video: Bangkit di Akhir Pekan, IHSG & Rupiah Kompak Semringah (`d61b733ffab`) | [1] Video: Menanti Kabar Dari AS, IHSG Ditutup Menguat (`d47c2d9ae87`) |
| 9 | [1] Video: Menanti Kabar Dari AS, IHSG Ditutup Menguat (`d47c2d9ae87`) | [1] Video: Menanti Kabar Dari AS, IHSG Ditutup Menguat (`d47c2d9ae87`) | [1] Era "Sector Rotation", Sentimen Penopang Laju Penguatan IHSG (`da84cdd7dd5`) |
| 10 | [1] Era "Sector Rotation", Sentimen Penopang Laju Penguatan IHSG (`da84cdd7dd5`) | [1] Video: IHSG Ambles, January Effect Mulai Pudar (`d120b801d9c`) | [1] Net Buy Asing Meningkat, IHSG Pertahankan Level 6.500-an (`d360ce464f4`) |

## 9. `q11` — IHSG rekor tertinggi sepanjang masa

`BM25=0.804` | `Dense=0.818` | `Hybrid=0.863` | `diff=+0.059`

| Rank | BM25 | Dense | Hybrid |
|---:|---|---|---|
| 1 | [2] IHSG Cetak Rekor ATH, Bos Bursa: Kado dari Investor untuk RI (`d26e8774ca4`) | [2] Video: Cetak Rekor Baru, IHSG Sentuh Level 8.337 (`daad17b0e8d`) | [2] Video: Cetak Rekor Baru, IHSG Sentuh Level 8.337 (`daad17b0e8d`) |
| 2 | [2] Video: Cetak Rekor Baru, IHSG Sentuh Level 8.337 (`daad17b0e8d`) | [2] Video: Sentuh All Time High, IHSG Mantap di Atas 7.400-an (`d687774cbb2`) | [1] Video: IHSG Terpuruk, Paling Babak Belur di Dunia (`d2fbbd94a47`) |
| 3 | [2] IHSG Cetak Rekor, Asing Serbu Saham Ini (`dce6893b96e`) | [1] Video: IHSG Terpuruk, Paling Babak Belur di Dunia (`d2fbbd94a47`) | [2] IHSG Cetak Rekor ATH, Bos Bursa: Kado dari Investor untuk RI (`d26e8774ca4`) |
| 4 | [0] Video: IHSG Menguat Hingga Harga Emas Cetak Rekor Baru (`d3af2a0987e`) | [2] IHSG 13 Kali Cetak Rekor All Time High Sepanjang Tahun 2025 (`d779dece085`) | [2] IHSG 13 Kali Cetak Rekor All Time High Sepanjang Tahun 2025 (`d779dece085`) |
| 5 | [2] Asing Terciduk Getol Borong 10 Saham Ini Kala IHSG Cetak Rekor (`d880f26b880`) | [1] Video: Jelang Pengumuman BI Rate, IHSG Cetak Rekor Lagi (`d3ea7a839d1`) | [2] Saham Emiten Blue Chip Bangkit, IHSG Cetak Rekor Baru (`d6a85188745`) |
| 6 | [1] Video: IHSG Terpuruk, Paling Babak Belur di Dunia (`d2fbbd94a47`) | [1] Reli Berlanjut, IHSG Siap Tembus Rekor All Time High (`d979f9bf27e`) | [2] Asing Terciduk Getol Borong 10 Saham Ini Kala IHSG Cetak Rekor (`d880f26b880`) |
| 7 | [1] Saham Emiten Konglo Bopong IHSG, Pelan-Pelan Dekati Rekor ATH (`d19467be3f1`) | [2] IHSG Tancap Gas! Cetak Rekor Baru di Level 8.351 (`d633b0ab42f`) | [2] Asing Diam-Diam Serok 10 Saham Ini Kala IHSG Cetak Rekor (`dab27d4c7dc`) |
| 8 | [2] Saham Emiten Blue Chip Bangkit, IHSG Cetak Rekor Baru (`d6a85188745`) | [2] IHSG 24 Kali All Time High 2025, Bos Bursa Cerita Pendorongnya (`de49dce00a2`) | [2] Asing Terciduk Kompak Serok 10 Saham Ini Kala IHSG Cetak Rekor (`d8abd105016`) |
| 9 | [2] BEI Pamer IHSG 22 Kali Rekor Tahun Ini, 21 Kali di Era Purbaya (`d1e3cc8a8b3`) | [2] Asing Terciduk Kompak Serok 10 Saham Ini Kala IHSG Cetak Rekor (`d8abd105016`) | [1] Video: Jelang Pengumuman BI Rate, IHSG Cetak Rekor Lagi (`d3ea7a839d1`) |
| 10 | [2] Asing Diam-Diam Serok 10 Saham Ini Kala IHSG Cetak Rekor (`dab27d4c7dc`) | [2] Video: Rekor Baru IHSG di 8.602 hingga Israel Langgar Gencatan Senjata (`d235b7bf14a`) | [2] IHSG Tancap Gas! Cetak Rekor Baru di Level 8.351 (`d633b0ab42f`) |

## 10. `q03` — asing net sell saham

`BM25=0.816` | `Dense=0.761` | `Hybrid=0.880` | `diff=+0.064`

| Rank | BM25 | Dense | Hybrid |
|---:|---|---|---|
| 1 | [2] Hari Kelima IHSG di Zona Merah, Asing Kabur dari Saham Ini (`d3827d8645d`) | [1] Asing Diam-Diam Borong Saham Ini Saat IHSG Menguat (`d63bc3fdb6f`) | [2] IHSG Sesi 1 Keok, Asing Jualan Saham Rp 1,14 Triliun (`d30b97760bf`) |
| 2 | [2] IHSG Sesi 1 Keok, Asing Jualan Saham Rp 1,14 Triliun (`d30b97760bf`) | [1] Saat IHSG Anjlok, Asing Ternyata Berburu Saham Ini (`dac16c1f6d6`) | [2] Hari Kelima IHSG di Zona Merah, Asing Kabur dari Saham Ini (`d3827d8645d`) |
| 3 | [2] IHSG Dalam Tekanan, Asing Bergerak ke Saham Ini (`d59a5c4ac21`) | [2] IHSG Sesi 1 Keok, Asing Jualan Saham Rp 1,14 Triliun (`d30b97760bf`) | [1] Asing Diam-Diam Borong Saham Ini Saat IHSG Menguat (`d63bc3fdb6f`) |
| 4 | [1] IHSG Naik 1,27%, Asing Net Buy Tipis di Sesi 1 (`de04bb4cf9f`) | [2] Volatilitas IHSG Masih Tinggi, Intip Pergerakan Asing di Sesi 1 (`d495c960cd3`) | [2] IHSG Sempat Ambruk 4% Lebih, Asing Net Sell Rp 464 Miliar (`d6d8531be6a`) |
| 5 | [1] Asing Terciduk Kompak Lego 10 Saham Ini Kala IHSG Menguat (`d4f0d5219b1`) | [2] Asing Ramai-Ramai Jual MEDC hingga BBCA Saat IHSG Ambles (`dd22010eac9`) | [2] Asing Ramai-Ramai Jual MEDC hingga BBCA Saat IHSG Ambles (`dd22010eac9`) |
| 6 | [2] 10 Saham Ini Paling Banyak Dilego Asing Kala IHSG Merah (`d48879f8c4f`) | [2] IHSG Sempat Ambruk 4% Lebih, Asing Net Sell Rp 464 Miliar (`d6d8531be6a`) | [2] IHSG Ambruk 3%, Saham Ini Masuk Keranjang Jual Asing (`df51205a7e7`) |
| 7 | [2] IHSG Sempat Ambruk 4% Lebih, Asing Net Sell Rp 464 Miliar (`d6d8531be6a`) | [2] IHSG Melemah, Asing Ramai-Ramai Jual Deretan Saham Ini (`dbd3cdc94a8`) | [2] IHSG Tinggalkan 6.400 Lagi, Asing Terciduk Jualan Saham Ini (`df04afd8f7c`) |
| 8 | [2] IHSG Ambruk 3%, Saham Ini Masuk Keranjang Jual Asing (`df51205a7e7`) | [2] IHSG Rebound, Asing Malah Kabur Bawa Rp 1,3 Triliun (`d5aa51c96b1`) | [1] Saat IHSG Anjlok, Asing Ternyata Berburu Saham Ini (`dac16c1f6d6`) |
| 9 | [2] IHSG Tinggalkan 6.400 Lagi, Asing Terciduk Jualan Saham Ini (`df04afd8f7c`) | [2] Net Sell Asing Ciut & IHSG Rebound, Sinyal Tekanan Mereda? (`da03fa7b7a2`) | [2] Deretan Saham Ini Ramai Dilepas Asing Kala IHSG Hijau Pekan Lalu (`d1dad44eae8`) |
| 10 | [0] Setelah Roller Coaster, Akhirnya IHSG Hari Ini Ditutup Naik Tipis (`d29cdbbde1c`) | [2] Hari Kelima IHSG di Zona Merah, Asing Kabur dari Saham Ini (`d3827d8645d`) | [2] Asing Terciduk Kompak Lego 10 Saham Ini Kala IHSG Melemah (`d3c29bd418c`) |

## 11. `q07` — saham bank big caps naik

`BM25=0.396` | `Dense=0.739` | `Hybrid=0.495` | `diff=+0.099`

| Rank | BM25 | Dense | Hybrid |
|---:|---|---|---|
| 1 | [1] Video: IHSG Ditutup Hijau Hingga Diskon Saham Big Caps Perbankan (`dd273a78f12`) | [1] Video: Saham Bank Big Cap Jadi Pemberat IHSG, Layak Diburu? (`d01b0fa7854`) | [1] Video: Saham Bank Big Caps Memerah Saat IHSG Semringah, Ada apa? (`d2b8666b8a5`) |
| 2 | [1] Video: Saham Bank Big Caps Memerah Saat IHSG Semringah, Ada apa? (`d2b8666b8a5`) | [2] Video: Saham Bank Big Cap Melesat, IHSG Tembus Level 7.500 (`d4d625ee7aa`) | [1] Video: IHSG Ditutup Hijau Hingga Diskon Saham Big Caps Perbankan (`dd273a78f12`) |
| 3 | [0] Video: Diterjang Aksi Jual, IHSG Sempat Koreksi Lebih Dari 4,6% (`da91469f796`) | [2] IHSG Mulai Tancap Gas, Intip Rekomendasi 5 Saham Hari Ini (`ddd814a1d07`) | [1] Breaking! IHSG Lompat 4% Usai Pertemuan Dasco dengan Bos Himbara (`d02660c5204`) |
| 4 | [1] Video: IHSG Ditutup Menguat Hingga Saham Big Caps Jadi Laggard (`d38ebb7390e`) | [1] Video: Saham Bank Big Caps Memerah Saat IHSG Semringah, Ada apa? (`d2b8666b8a5`) | [1] Video: Saham Bank Big Cap Jadi Pemberat IHSG, Layak Diburu? (`d01b0fa7854`) |
| 5 | [1] Era "Sector Rotation", Sentimen Penopang Laju Penguatan IHSG (`da84cdd7dd5`) | [0] Investor Happy IHSG Melesat, 603 Saham Kompak Hijau (`d80d4e91cf3`) | [0] Investor Happy IHSG Melesat, 603 Saham Kompak Hijau (`d80d4e91cf3`) |
| 6 | [1] Tinggal Sejengkal ke 6.000, Siapa yang Sedang Angkat IHSG? (`d1e96d6a2ae`) | [1] Breaking! IHSG Lompat 4% Usai Pertemuan Dasco dengan Bos Himbara (`d02660c5204`) | [0] IHSG Ambruk 3%, Saham Ini Masuk Keranjang Jual Asing (`df51205a7e7`) |
| 7 | [0] Pekan Lalu IHSG Hijau Pekat, tapi Asing Angkat Kaki Rp3,31 Triliun (`d816df72dbb`) | [0] Asing Ramai-Ramai Jual MEDC hingga BBCA Saat IHSG Ambles (`dd22010eac9`) | [2] Video: Saham Bank Big Cap Melesat, IHSG Tembus Level 7.500 (`d4d625ee7aa`) |
| 8 | [0] Dibuka Menghijau, IHSG Akhir Pekan Lanjutkan Penguatan (`d0f2b7cf2d9`) | [0] Breaking! IHSG Naik 1% ke Level 7.622,82 (`db0b9999479`) | [0] Dibuka Menghijau, IHSG Akhir Pekan Lanjutkan Penguatan (`d0f2b7cf2d9`) |
| 9 | [0] Proyeksi IHSG Bulan September, Perhatikan Faktor - Faktor Ini (`d8ce3088139`) | [1] Video: IHSG Ditutup Hijau Hingga Diskon Saham Big Caps Perbankan (`dd273a78f12`) | [1] Video: Bank Big Cap Dilepas Asing, IHSG Merosot ke Level 7.200-an (`ded682f0250`) |
| 10 | [1] Video: Jelang Libur Panjang, IHSG Ditutup Loyo (`d7c43fd016b`) | [1] Video: Bank Big Cap Dilepas Asing, IHSG Merosot ke Level 7.200-an (`ded682f0250`) | [0] Pekan Lalu IHSG Hijau Pekat, tapi Asing Angkat Kaki Rp3,31 Triliun (`d816df72dbb`) |

## 12. `q19` — saham BUMN

`BM25=0.848` | `Dense=0.790` | `Hybrid=0.968` | `diff=+0.120`

| Rank | BM25 | Dense | Hybrid |
|---:|---|---|---|
| 1 | [2] BUMN di Posisi Terbaik, Saham Himbara Pimpin Kenaikan IHSG (`da16dacfec4`) | [2] IHSG Sukses Menguat di Sesi I, 6 Saham BUMN Ini Jadi Penopang Utama (`d1029a584f6`) | [2] Saham BUMN Pimpin Penguatan IHSG, Ada yang Melesat 7,88% (`d7cc4ae2bd4`) |
| 2 | [2] Saham BUMN Pimpin Penguatan IHSG, Ada yang Melesat 7,88% (`d7cc4ae2bd4`) | [2] Saham BUMN Pimpin Penguatan IHSG, Ada yang Melesat 7,88% (`d7cc4ae2bd4`) | [2] BUMN di Posisi Terbaik, Saham Himbara Pimpin Kenaikan IHSG (`da16dacfec4`) |
| 3 | [2] IHSG Menghijau Ditopang Saham-Saham BUMN, Danantara Masuk? (`d2da8aaa023`) | [2] Saham-Saham BUMN Ini Jadi Motor IHSG Meroket 4% (`d7a319453a1`) | [2] IHSG Sukses Menguat di Sesi I, 6 Saham BUMN Ini Jadi Penopang Utama (`d1029a584f6`) |
| 4 | [2] Ada yang Borong Saham-saham BUMN, IHSG Melesat 3% Lebih (`d49973956ad`) | [0] Breaking News! IHSG Naik 1%, Saham BUMI Diserbu (`dcecc81abb9`) | [2] IHSG Menghijau Ditopang Saham-Saham BUMN, Danantara Masuk? (`d2da8aaa023`) |
| 5 | [2] Saham-Saham BUMN Ini Jadi Motor IHSG Meroket 4% (`d7a319453a1`) | [2] IHSG Menghijau Ditopang Saham-Saham BUMN, Danantara Masuk? (`d2da8aaa023`) | [2] Saham-Saham BUMN Ini Jadi Motor IHSG Meroket 4% (`d7a319453a1`) |
| 6 | [2] IHSG Sukses Menguat di Sesi I, 6 Saham BUMN Ini Jadi Penopang Utama (`d1029a584f6`) | [2] BUMN di Posisi Terbaik, Saham Himbara Pimpin Kenaikan IHSG (`da16dacfec4`) | [1] Danantara Klaim Sudah Serok Saham Saat IHSG Merah (`d92a8b59524`) |
| 7 | [1] Danantara Klaim Sudah Serok Saham Saat IHSG Merah (`d92a8b59524`) | [0] IHSG Sesi 1 Balik Arah, Turun 0,31% (`d24319de8cb`) | [2] IHSG Lanjut Menguat di Atas 9.000, Bank BUMN Jadi Penopang (`d8cc6ca199c`) |
| 8 | [1] Dony Oskaria: Lonjakan IHSG Bukti Investor Percaya Fundamental RI (`da6587b520d`) | [1] Asing Akumulasi Saham Ini Saat IHSG Sentuh 9.000 (`d79a8a135c0`) | [2] IHSG Merah Tapi Asing Masuk Rp153,22 M di Sesi I, Serbu Saham 4 BUMN (`d05ffce4cae`) |
| 9 | [0] IHSG Sentuh Level Terendah Sejak Pandemi, Ini Kata Menko Airlangga (`d09e7c7eeee`) | [2] IHSG Lanjut Menguat di Atas 9.000, Bank BUMN Jadi Penopang (`d8cc6ca199c`) | [2] Ada yang Borong Saham-saham BUMN, IHSG Melesat 3% Lebih (`d49973956ad`) |
| 10 | [0] Breaking! IHSG Bertenaga di Sesi II, Koreksi Terpangkas Jadi 3,5% (`dd7128bf029`) | [0] IHSG Sesi 1 Lompat 0,89% ke 9.028, Saham Emiten Konglo Bangkit (`d52a33f79ce`) | [0] IHSG Happy Weekend, Asing Malah Banyak Lepas Saham Ini (`d3f81b6f9f4`) |

## 13. `q23` — prediksi IHSG sepekan ke depan

`BM25=0.569` | `Dense=0.628` | `Hybrid=0.698` | `diff=+0.129`

| Rank | BM25 | Dense | Hybrid |
|---:|---|---|---|
| 1 | [2] Konsensus Analis: IHSG Diramal "Masih Kuat" (`dede7409b1c`) | [2] Analis: Penguatan IHSG Diproyek Berlanjut Hingga Pekan Depan (`d50154e631a`) | [1] IHSG Diprediksi Tembus 7000, Sektor Ini Layak Dicermati (`d46b2e38e67`) |
| 2 | [1] Video: Perang Dagang di Awal Ramadan, Begini Proyeksi Rupiah & IHSG (`d7d3d7ac4a0`) | [1] IHSG Diprediksi Tembus 7000, Sektor Ini Layak Dicermati (`d46b2e38e67`) | [1] Video: Perang Dagang di Awal Ramadan, Begini Proyeksi Rupiah & IHSG (`d7d3d7ac4a0`) |
| 3 | [1] IHSG Diprediksi Tembus 7000, Sektor Ini Layak Dicermati (`d46b2e38e67`) | [2] BI Tahan Bunga Acuan, IHSG Pekan Ini Diramal Bullish (`da76cec4ac8`) | [2] BI Tahan Bunga Acuan, IHSG Pekan Ini Diramal Bullish (`da76cec4ac8`) |
| 4 | [0] Asing Terciduk Diam-Diam Borong 10 Saham Ini Kala IHSG Volatil (`d747672c0f8`) | [0] Video: Perang Bikin IHSG Jeblok & Dolar AS Nyaris Sentuh Rp15.500 (`d463c3d77e1`) | [2] Konsensus Analis: IHSG Diramal "Masih Kuat" (`dede7409b1c`) |
| 5 | [1] Ini Alasan Purbaya Pede IHSG Tembus 9.000 di Akhir Tahun (`db7a34be1b4`) | [0] Video: Bergerak Sideways, IHSG Terancam Merosot ke Level 7.100-an (`db8c26663a6`) | [1] Video: Menanti Kabar Dari AS, IHSG Ditutup Menguat (`d47c2d9ae87`) |
| 6 | [1] Purbaya Ramal IHSG Tembus 32.000, Singgung Saham Gorengan (`d1ab9ed5746`) | [0] Video: Tarif Trump 32% Hantam Indonesia, IHSG & Rupiah Dalam Tekanan (`d831e4e4667`) | [1] IHSG Diprediksi Tembus ke 7000, Sektor Ini Layak Dicermati (`d7c09148e1d`) |
| 7 | [1] IHSG Diprediksi Tembus ke 7000, Sektor Ini Layak Dicermati (`d7c09148e1d`) | [1] Video: Arah Gerak IHSG Hari Ini, Bakal Lanjut Reli? (`d21dbb7e67a`) | [1] Anjlok di Awal Pekan, Apa Sentimen Pemberat IHSG? (`de921a62348`) |
| 8 | [0] IHSG Ambruk ke 7.100, Asing Lepas 10 Saham Ini dalam Sepekan (`d56613faefc`) | [1] Video: Perang Dagang di Awal Ramadan, Begini Proyeksi Rupiah & IHSG (`d7d3d7ac4a0`) | [2] Video: Tengah Pekan, IHSG Ditutup Menguat Lebih Dari 2% (`de9934fac7d`) |
| 9 | [0] Asing Terciduk Diam-Diam Borong 10 Saham Ini Kala IHSG Pesta Pora (`dd33a2e6ccd`) | [0] Video: IHSG Ambles Nyaris 1% di Awal Pekan, Ada Sentimen Apa? (`df495163825`) | [1] Tancap Gas, IHSG Diprediksi Tembus 6.300 Hingga Akhir Tahun (`d94b585ff85`) |
| 10 | [1] Purbaya Pede IHSG Bisa Tembus 32.000, Bos Bursa Bilang Begini (`dc386d39f28`) | [1] Video: Menanti Kabar Dari AS, IHSG Ditutup Menguat (`d47c2d9ae87`) | [0] IHSG Sesi I Dibuka Menguat 0,17% ke Level 6.141 (`dcb499c9329`) |

## 14. `q24` — saham teknologi GOTO

`BM25=0.635` | `Dense=0.796` | `Hybrid=0.772` | `diff=+0.136`

| Rank | BM25 | Dense | Hybrid |
|---:|---|---|---|
| 1 | [2] IHSG Melaju di Zona Hijau Hingga Saham GOTO & BREN Melesat (`da9821afee6`) | [2] IHSG Melaju di Zona Hijau Hingga Saham GOTO & BREN Melesat (`da9821afee6`) | [2] IHSG Melaju di Zona Hijau Hingga Saham GOTO & BREN Melesat (`da9821afee6`) |
| 2 | [1] IHSG Sideways di 8.391, Lima Saham Jadi Jagoan Hari Ini (`d4b7a2d3086`) | [0] IHSG Melesat 1%, Ini Penyebabnya (`defe0c7d437`) | [1] IHSG Sideways di 8.391, Lima Saham Jadi Jagoan Hari Ini (`d4b7a2d3086`) |
| 3 | [0] Breaking News! IHSG Naik 1%, Tembus Level 8.500 (`d5c223e0fed`) | [0] Sesi I Dana Asing Kabur Rp205 M Kala IHSG Hijau, 5 Saham Ini Diborong (`de0e42ce41b`) | [0] Breaking News! IHSG Sempat Anjlok 1% Lebih Kala Ada Reshuffle Kabinet (`d98e2c90386`) |
| 4 | [0] Breaking News! IHSG Sempat Anjlok 1% Lebih Kala Ada Reshuffle Kabinet (`d98e2c90386`) | [2] IHSG Ditutup Merah, Tertekan Kinerja Saham TPIA-GOTO-DCII (`d52370f2746`) | [0] IHSG Tiba-Tiba Ambruk 0,83% ke Level 6.071, Ada Apa? (`d39b1c9c6f3`) |
| 5 | [0] IHSG Happy Weekend, Menguat 0,46% ke Level 6.036 (`d03763e7b6a`) | [0] IHSG Tiba-Tiba Ambruk 0,83% ke Level 6.071, Ada Apa? (`d39b1c9c6f3`) | [2] IHSG Ditutup Merah, Tertekan Kinerja Saham TPIA-GOTO-DCII (`d52370f2746`) |
| 6 | [0] Asing Net Buy Rp1 T, Diam-Diam Malah Lego 10 Saham Ini Kala IHSG Rekor (`d2ded32ece7`) | [0] Saat IHSG Anjlok, Asing Ternyata Berburu Saham Ini (`dac16c1f6d6`) | [0] Bakal Ada Lanjutan Demo Besar, 533 Saham Ambruk, IHSG Anjlok 1,03% (`dedebb296b8`) |
| 7 | [0] IHSG Ambruk Kala Demo Besar, Rp 284 T Lenyap dari Pasar Modal (`d2d9e3385a3`) | [1] IHSG Sideways di 8.391, Lima Saham Jadi Jagoan Hari Ini (`d4b7a2d3086`) | [0] Breaking! Massa Ojol Bergerak, IHSG Anjlok 2,04% (`da8d91f173a`) |
| 8 | [1] JP Morgan Proyeksi IHSG di 2022 Tembus Level 7.800 (`d42a21a7736`) | [1] IHSG Anjlok 1,51%, Simak Rekomendasi Saham Hari Ini (`db5479c2b30`) | [0] Breaking! Massa Ojol Bergerak, IHSG Anjlok 2,04% (`d4962705850`) |
| 9 | [0] IHSG Masih Tertekan, Melemah 1,02% ke Level 6.009 (`d6aebb31c2f`) | [0] Breaking News! IHSG Sempat Anjlok 1% Lebih Kala Ada Reshuffle Kabinet (`d98e2c90386`) | [0] Saat IHSG Anjlok, Asing Ternyata Berburu Saham Ini (`dac16c1f6d6`) |
| 10 | [0] Bakal Ada Lanjutan Demo Besar, 533 Saham Ambruk, IHSG Anjlok 1,03% (`dedebb296b8`) | [0] IHSG Masih Volatil, Deretan Saham Ini Menarik Buat Dilirik (`d5c7d23b3eb`) | [0] IHSG Masih Tertekan, Melemah 1,02% ke Level 6.009 (`d6aebb31c2f`) |

## 15. `q10` — saham batu bara dan tambang

`BM25=0.298` | `Dense=0.680` | `Hybrid=0.435` | `diff=+0.137`

| Rank | BM25 | Dense | Hybrid |
|---:|---|---|---|
| 1 | [0] IHSG Lanjut Tren Koreksi, Ditutup Melemah 0,82% ke Level 6.318 (`d076b3bce9d`) | [1] IHSG Tembus Level 6.500, Asing Ketahuan Borong Saham Ini (`d9096750d5f`) | [2] IHSG Turun 0,37%, Saham Perbankan & Batu Bara Jadi Penekan (`d76448dc47d`) |
| 2 | [0] IHSG Lewat! Ini 10 Saham Paling Cuan 2026, Juaranya Milik Halim Jusuf (`d4ac085cc34`) | [2] IHSG Terkapar, Pemerintah Berencana Buat Indeks Nikel (`d392d5e0176`) | [0] Penyebab Tiba-Tiba IHSG Ambruk 2,5% di Sesi 2 (`d288ae5c482`) |
| 3 | [1] IHSG Merah Sendirian di Asia, Saham Prajogo Babak Belur (`df872f23453`) | [2] Asing Terciduk Kompak Serok Saham Tambang Kala IHSG Merah (`d14808c4231`) | [0] IHSG Sesi 1 Naik 1,49%, Saham Konglo Manggung Lagi (`dbca4b76f0d`) |
| 4 | [1] IHSG Menguat 1%, Simak 5 Saham Pilihan Hari Ini (`dc1863a084f`) | [0] IHSG Sesi 1 Naik 1,49%, Saham Konglo Manggung Lagi (`dbca4b76f0d`) | [0] IHSG Lewat! Ini 10 Saham Paling Cuan 2026, Juaranya Milik Halim Jusuf (`d4ac085cc34`) |
| 5 | [1] Usai IHSG Terbang 1%, Simak 5 Rekomenasi Saham Pilihan Ini (`d103ab61401`) | [0] 10 Saham Ini Ramai Jadi Incaran Asing Kala IHSG Hijau (`d9488736729`) | [1] Asing Akumulasi Saham Ini Saat IHSG Sentuh 9.000 (`d79a8a135c0`) |
| 6 | [0] IHSG Kemarin Naik 1,22%, Asing Kompak Borong Saham Ini (`d2afce9fa8e`) | [2] IHSG Turun 0,37%, Saham Perbankan & Batu Bara Jadi Penekan (`d76448dc47d`) | [0] Saham Emiten Konglo Bopong IHSG, Pelan-Pelan Dekati Rekor ATH (`d19467be3f1`) |
| 7 | [0] IHSG Turun 0,27% Kala Transaksi Tembus Rp 45,82 Triliun (`d2280cb9fc4`) | [1] Asing Akumulasi Saham Ini Saat IHSG Sentuh 9.000 (`d79a8a135c0`) | [0] Daftar Saham Paling Cuan 2026 saat IHSG Berdarah-darah, Simak! (`d862ee3013f`) |
| 8 | [1] IHSG Tertekan, Simak 5 Saham Pilihan Hari Ini (`d87ab3fbf17`) | [0] Penyebab Tiba-Tiba IHSG Ambruk 2,5% di Sesi 2 (`d288ae5c482`) | [1] IHSG Tembus Level 6.500, Asing Ketahuan Borong Saham Ini (`d9096750d5f`) |
| 9 | [2] IHSG Turun 0,37%, Saham Perbankan & Batu Bara Jadi Penekan (`d76448dc47d`) | [0] IHSG Naik 1,27%, Asing Net Buy Tipis di Sesi 1 (`de04bb4cf9f`) | [0] IHSG Menguat 0,30% Dikerek Saham-Saham Emiten Konglo (`d4147fa30df`) |
| 10 | [0] Penyebab Tiba-Tiba IHSG Ambruk 2,5% di Sesi 2 (`d288ae5c482`) | [0] Saat IHSG Anjlok, Asing Ternyata Berburu Saham Ini (`dac16c1f6d6`) | [0] IHSG Kemarin Naik 1,22%, Asing Kompak Borong Saham Ini (`d2afce9fa8e`) |

## 16. `q14` — sentimen global Wall Street pengaruh IHSG

`BM25=0.562` | `Dense=0.588` | `Hybrid=0.706` | `diff=+0.144`

| Rank | BM25 | Dense | Hybrid |
|---:|---|---|---|
| 1 | [1] IHSG Dibuka Langsung Trading Halt, Saham Ini Jadi Beban Paling Besar (`ddbc9eac417`) | [1] Dibayangi Sentimen Global, IHSG Lanjutan Pelemahan (`db962a9f52f`) | [2] Trump Positif Covid-19, IHSG Sesi II Anjlok Lebih dari 1% (`d26418ffb65`) |
| 2 | [1] IHSG Dibuka Turun 9,19%, BEI Langsung Berlakukan Trading Halt (`dac813aaeff`) | [1] Video: IHSG Ambles 1% Lebih, Ternyata Ini Penyebabnya! (`de2b4939b0f`) | [1] Dibayangi Sentimen Global, IHSG Lanjutan Pelemahan (`db962a9f52f`) |
| 3 | [2] Setelah 7 Hari Melemah, IHSG Akhirnya Rebound 3% Lebih! (`deeea86718d`) | [1] Video: Sempat Tembus Level 7.800, IHSG Balik Arah ke Zona Merah (`def597c55a7`) | [0] Breaking! IHSG Dibuka Turun 1% Lebih (`d1828ab2113`) |
| 4 | [0] Potret IHSG Mendadak Ambruk! Seluruh Sektor Saham di Zona Merah (`de8b8d3f9db`) | [1] Video: IHSG Ambruk Nyaris 2%, Efek Trump Menang (`dd79e884ebe`) | [0] Breaking! Saham-Saham Masih Diborong IHSG Meroket 1% (`d976e9e207a`) |
| 5 | [2] Trump Positif Covid-19, IHSG Sesi II Anjlok Lebih dari 1% (`d26418ffb65`) | [1] Sentimen Global Bikin  IHSG Berpotensi Tertekan (`dbfdeda0f31`) | [1] Sentimen Global Makin Dinamis, IHSG Bergerak Sideways Negatif (`d8de3ec51d9`) |
| 6 | [1] Analis: Net Buy Asing Topang Pergerakan IHSG (`d42ca0a3bfb`) | [1] Dipengaruhi Sentimen Regional, IHSG Hadapi Sejumlah Tekanan (`d7c24a04963`) | [1] IHSG Dibuka Langsung Trading Halt, Saham Ini Jadi Beban Paling Besar (`ddbc9eac417`) |
| 7 | [0] IHSG Sesi I Dibuka Menguat 0,28% ke Level 6.210 (`d97a39f1dc7`) | [1] Jelang Rilis Data Inflasi AS, IHSG Semringah & Rupiah Menguat Tipis (`db7477aa07c`) | [1] IHSG Dibuka Turun 9,19%, BEI Langsung Berlakukan Trading Halt (`dac813aaeff`) |
| 8 | [0] Breaking! IHSG Dibuka Turun 1% Lebih (`d1828ab2113`) | [2] IHSG Rebound di Tengah Ramainya Sentimen Dari AS, Bisa Tembus 7.300? (`d30f540517b`) | [1] Video: IHSG Ambles 1% Lebih, Ternyata Ini Penyebabnya! (`de2b4939b0f`) |
| 9 | [1] Video: Prospek Bunga The Fed Turun Tembus 88%, IHSG Cetak Rekor Lagi? (`d92f6016f74`) | [1] Video: Sentimen Yang Bikin IHSG Sempat Jatuh ke Kisaran 5.900-an (`da795170589`) | [2] Setelah 7 Hari Melemah, IHSG Akhirnya Rebound 3% Lebih! (`deeea86718d`) |
| 10 | [0] Jelang Akhir Pekan, IHSG Turun 0,33% ke Level 6.441 (`d0225f2cc0d`) | [1] Video: Sentuh All Time High, IHSG Mantap di Atas 7.400-an (`d687774cbb2`) | [1] Video: Sempat Tembus Level 7.800, IHSG Balik Arah ke Zona Merah (`def597c55a7`) |

## 17. `q02` — IHSG ditutup menguat

`BM25=0.838` | `Dense=0.927` | `Hybrid=1.000` | `diff=+0.162`

| Rank | BM25 | Dense | Hybrid |
|---:|---|---|---|
| 1 | [2] IHSG Ditutup Naik 1,56%, 500 Lebih Saham Menghijau (`d17c01fe087`) | [2] Video: IHSG Kembali Menyala, Kokoh di Level 6.400-an (`d6ad7bc46c4`) | [2] Video: Jelang Akhir Pekan, IHSG Ditutup Menguat di Level 7.533 (`dcfc4e53be9`) |
| 2 | [1] Sentimen Positif Cukup Kuat, IHSG Masuk Zona Hijau (`d933f5cb253`) | [2] Video: Jelang Akhir Pekan, IHSG Ditutup Menguat di Level 7.533 (`dcfc4e53be9`) | [2] Video: Tengah Pekan, IHSG Ditutup Menguat Lebih Dari 2% (`de9934fac7d`) |
| 3 | [2] Tiba-tiba Terbang Sebelum Closing, IHSG Ditutup Hijau Hari Ini! (`d82c678142f`) | [2] IHSG Menguat Terbatas, Pasar Menanti Sentimen Suku Bunga (`d4fecfaf60c`) | [2] Sesi I Memerah, IHSG Berhasil Ditutup Menguat 0,52% (`d06de3ceb3b`) |
| 4 | [2] 3 Hari Menguat, IHSG Berpotensi Terkoreksi Sehat (`df7e9dc55e5`) | [2] Video: Tengah Pekan, IHSG Ditutup Menguat Lebih Dari 2% (`de9934fac7d`) | [2] Video: IHSG Ditutup Menguat, Terdorong Sektor Energi (`d5f54865e12`) |
| 5 | [2] Video: IHSG Ditutup Ngegas Hingga Saham BBRI Naik Nyaris 5% (`df0509986ff`) | [2] Video: Menanti Kabar Dari AS, IHSG Ditutup Menguat (`d47c2d9ae87`) | [2] Video: Sambut Akhir Pekan, IHSG Ditutup Menguat ke Level 7.537 (`dd36768a433`) |
| 6 | [2] IHSG Ditutup Naik 1,59% Hari Ini di Tengah Pidato Prabowo (`d7bd4d00862`) | [2] Video: IHSG Ditutup Menguat ke Level 8.250 (`d2577df6962`) | [2] Video: IHSG Ditutup Menguat ke Level 8.250 (`d2577df6962`) |
| 7 | [2] Sesi I Memerah, IHSG Berhasil Ditutup Menguat 0,52% (`d06de3ceb3b`) | [0] Video: IHSG Ambruk Nyaris 2%, Efek Trump Menang (`dd79e884ebe`) | [2] Video: Menanti Kabar Dari AS, IHSG Ditutup Menguat (`d47c2d9ae87`) |
| 8 | [0] IHSG Pangkas Koreksi, Ditutup Turun 0,46% (`d10b204b414`) | [2] Video: IHSG Ditutup Menguat Hingga Trump Guncang The Fed (`db3efaefe6d`) | [2] IHSG Ditutup Naik 1,59% Hari Ini di Tengah Pidato Prabowo (`d7bd4d00862`) |
| 9 | [2] IHSG Ditutup Naik 1,56%, Menuju Level 6.200 (`d199e9e332c`) | [2] Video: Jelang Akhir Pekan, IHSG Ditutup Semringah (`d83080f5870`) | [2] Video: IHSG Ditutup Menguat Hingga Emiten Milik Kaesang Terbang (`daa9392c83e`) |
| 10 | [2] Ditutup Menguat Hampir 2%, IHSG Semakin Dekati Level 5.500 (`d14d4674b70`) | [2] Video: IHSG Menguat, Kutukan ''Sell in May & Go Away'' Musnah? (`da29b56a90f`) | [2] Video: IHSG Ditutup Ngegas Hingga Saham BBRI Naik Nyaris 5% (`df0509986ff`) |

## 18. `q09` — aturan OJK pasar modal

`BM25=0.551` | `Dense=0.919` | `Hybrid=0.790` | `diff=+0.239`

| Rank | BM25 | Dense | Hybrid |
|---:|---|---|---|
| 1 | [2] Pasar Saham RI Lagi 'Detox', OJK Ungkap Target di Balik Koreksi IHSG (`d39154380c8`) | [2] OJK: Reformasi Pasar Modal Ibarat "Detox", IHSG Merah jadi Konsekuensi (`d580a91b0a3`) | [1] IHSG Anjlok 3%, Bos OJK Buka Suara (`dda29e92f9a`) |
| 2 | [1] IHSG Anjlok 3%, Bos OJK Buka Suara (`dda29e92f9a`) | [1] IHSG Naik Turun, Ini Pesan Buat Investor dari OJK (`d71f9a21cc5`) | [2] Pasar Saham RI Lagi 'Detox', OJK Ungkap Target di Balik Koreksi IHSG (`d39154380c8`) |
| 3 | [0] Pelaku Pasar Modal Solid, IHSG Langsung Terbang 4% (`df1f319006a`) | [1] OJK: Kalau IHSG Merah Terus, Pasti Ada Salah (`d8645b0b742`) | [0] Pelaku Pasar Modal Solid, IHSG Langsung Terbang 4% (`df1f319006a`) |
| 4 | [0] Saham Emiten Prajogo Pangestu Kompak Ambruk Tekan Kinerja IHSG (`d7dfbb25d78`) | [1] IHSG Anjlok 3%, Bos OJK Buka Suara (`dda29e92f9a`) | [2] OJK: Reformasi Pasar Modal Ibarat "Detox", IHSG Merah jadi Konsekuensi (`d580a91b0a3`) |
| 5 | [0] IHSG 24 Kali All Time High 2025, Bos Bursa Cerita Pendorongnya (`de49dce00a2`) | [1] OJK Buka-Bukaan Penyebab IHSG Ambruk (`d9f1dd5f57e`) | [1] IHSG Ambruk 11%, Reformasi Pasar Modal OJK-BEI Jadi Sorotan (`d302a91da67`) |
| 6 | [1] IHSG Masih Babak Belur Hadapi MSCI, Ada Pesan Singkat dari OJK (`dcc1222b8c6`) | [1] OJK: IHSG Mulai Pulih, Likuiditas dan Fundamental Pasar Tetap Solid (`dc9943f588b`) | [1] OJK Buka-Bukaan Penyebab IHSG Ambruk (`d9f1dd5f57e`) |
| 7 | [0] Menkeu Purbaya Ungkap Alasan IHSG Gagal ke 9.000 Tahun Lalu (`df8697ef267`) | [1] IHSG Babak Belur, OJK Minta Nasabah Unitlink Tak Gegabah (`d719e5d1039`) | [1] OJK: Kalau IHSG Merah Terus, Pasti Ada Salah (`d8645b0b742`) |
| 8 | [1] Trading Halt di IHSG Bikin Heboh, Airlangga Mau Tinjau Aturannya (`da3accad196`) | [2] Pasar Saham RI Lagi 'Detox', OJK Ungkap Target di Balik Koreksi IHSG (`d39154380c8`) | [1] IHSG Masih Babak Belur Hadapi MSCI, Ada Pesan Singkat dari OJK (`dcc1222b8c6`) |
| 9 | [0] IHSG Tiba-Tiba Balik Arah Naik 1%, Ini Penyebabnya (`de99bb523c2`) | [1] IHSG Ambruk 11%, Reformasi Pasar Modal OJK-BEI Jadi Sorotan (`d302a91da67`) | [1] OJK: IHSG Mulai Pulih, Likuiditas dan Fundamental Pasar Tetap Solid (`dc9943f588b`) |
| 10 | [0] Breaking: IHSG Anjlok 1,76% ke 8.183, Saham Emiten Emas Berguguran (`d51317b4e55`) | [1] OJK: IHSG Terkoreksi 6,96% di September 2026 (`d9947453a4b`) | [1] OJK Ketemu 100 Investor Global, Pede IHSG Akan Membaik (`d8935449d9c`) |

## 19. `q22` — rebalancing MSCI saham Indonesia

`BM25=0.583` | `Dense=0.954` | `Hybrid=0.841` | `diff=+0.258`

| Rank | BM25 | Dense | Hybrid |
|---:|---|---|---|
| 1 | [2] Rebalancing MSCI Dorong Penguatan IHSG (`d9572ab4880`) | [2] Video: Rebalancing MSCI Dibekukan, IHSG Ambruk Lebih Dari 6% (`d96751d7ffa`) | [2] Rebalancing MSCI Dorong Penguatan IHSG (`d9572ab4880`) |
| 2 | [0] IHSG Sudah Anjlok 10% Sebulan! Asing Kabur, Terendah Sejak Covid-19 (`de445a35e1a`) | [2] Rebalancing MSCI Dorong Penguatan IHSG (`d9572ab4880`) | [2] Video: Rebalancing MSCI Dibekukan, IHSG Ambruk Lebih Dari 6% (`d96751d7ffa`) |
| 3 | [2] IHSG Mampu Melesat di Tengah Sentimen Rebalancing MSCI (`dc5a5c25028`) | [2] Video: Selamatkan IHSG & Rupiah, Investor Butuh Aksi Nyata Pemerintah (`d110e5b62ef`) | [2] MSCI, Lembaga Dunia Paling Berpengaruh di Saham yang Bikin IHSG Ambruk (`ddfb1dfc826`) |
| 4 | [2] Video: Rebalancing MSCI Dibekukan, IHSG Ambruk Lebih Dari 6% (`d96751d7ffa`) | [2] MSCI Bikin IHSG Ambruk 6,8%, Analis Ramai-Ramai Bilang Gini (`d37b8c2ec34`) | [2] Video: Selamatkan IHSG & Rupiah, Investor Butuh Aksi Nyata Pemerintah (`d110e5b62ef`) |
| 5 | [2] MSCI, Lembaga Dunia Paling Berpengaruh di Saham yang Bikin IHSG Ambruk (`ddfb1dfc826`) | [2] Video: Rebalancing MSCI Resmi Berlaku, IHSG Dilanda Aksi Profit Taking (`dd77a329189`) | [0] IHSG Sudah Anjlok 10% Sebulan! Asing Kabur, Terendah Sejak Covid-19 (`de445a35e1a`) |
| 6 | [0] IHSG Anjlok Tajam, Analis Khawatir Tekanan Belum Berakhir (`d938f97790a`) | [2] MSCI, Lembaga Dunia Paling Berpengaruh di Saham yang Bikin IHSG Ambruk (`ddfb1dfc826`) | [2] Video: Rebalancing MSCI Resmi Berlaku, IHSG Dilanda Aksi Profit Taking (`dd77a329189`) |
| 7 | [2] Video: IHSG Menuju 8.400, Menguat di Tengah Rebalancing Indeks MSCI (`d99481999b1`) | [2] Video: Pemerintah Turun Tangan Soal MSCI, Koreksi IHSG Menipis (`d475cb5ccd1`) | [0] Breaking News! IHSG Turun 1% Lebih (`d844bef1dfd`) |
| 8 | [0] Breaking News! IHSG Balik Arah, Naik 1% (`dd65e0b9aee`) | [1] Breaking News! IHSG Mulai Rebound, Kini Melemah 6% (`dc055742165`) | [2] IHSG Mampu Melesat di Tengah Sentimen Rebalancing MSCI (`dc5a5c25028`) |
| 9 | [0] Saham Emiten Konglo Bopong IHSG, Pelan-Pelan Dekati Rekor ATH (`d19467be3f1`) | [2] Mengenal MSCI, Lembaga yang 'Ditakuti' Pasar dan Bikin IHSG Ambruk (`d58d86c863b`) | [2] Mengenal MSCI, Lembaga yang 'Ditakuti' Pasar dan Bikin IHSG Ambruk (`d58d86c863b`) |
| 10 | [0] Penyebab IHSG Anjlok 4% Lebih Hari Ini (`dcc22d80174`) | [2] Video: IHSG Sempat Anjlok 7,8% Efek Sentimen MSCI, Bakal Trading Halt? (`d728bed2c17`) | [2] MSCI Bikin IHSG Ambruk 6,8%, Analis Ramai-Ramai Bilang Gini (`d37b8c2ec34`) |

## 20. `q05` — pelemahan rupiah dampak ke pasar saham

`BM25=0.291` | `Dense=0.637` | `Hybrid=0.615` | `diff=+0.324`

| Rank | BM25 | Dense | Hybrid |
|---:|---|---|---|
| 1 | [1] Video: Sebab IHSG Anjlok 6%, Ada Apa Dengan Ekonomi RI? (`d085f35e644`) | [2] Video: IHSG Ambruk Tinggalkan 7.700 Hingga Rupiah Kembali Loyo (`d3340ac0db4`) | [1] Video: Sebab IHSG Anjlok 6%, Ada Apa Dengan Ekonomi RI? (`d085f35e644`) |
| 2 | [2] IHSG Anjlok 11%, Rupiah Tembus Rp 18.000/US$, Ini Penyebabnya (`dcfe0a0300b`) | [2] Video: Investor Pantau Perang-Pilpres AS, IHSG & Rupiah Kompak Melemah (`d82abefa38b`) | [0] Video: Pasar Pantau Hasil Pemilu Hingga The Fed, IHSG Bergerak Loyo (`d0d49abb854`) |
| 3 | [0] Breaking News! Efek MSCI Makin Terasa, IHSG Anjlok 4,31% (`df73d5dad38`) | [2] Video: Pasar Pantau Suku Bunga BI, IHSG & Rupiah Lanjutkan Pelemahan (`dcd8c7340c4`) | [2] Video:Perang & Kondisi Amerika Buat Cemas, IHSG & Rupiah Rawan Longsor (`d574a82fe70`) |
| 4 | [0] IHSG Ditutup Naik 1,22% Hari Ini, Pasar Euforia Ekonomi Tumbuh 5,6% (`d6db0ddd496`) | [0] Video: BI Kembali Tahan Suku Bunga, Ini Efeknya ke IHSG & Rupiah (`d405cb6dd75`) | [2] Video: IHSG Ambruk Tinggalkan 7.700 Hingga Rupiah Kembali Loyo (`d3340ac0db4`) |
| 5 | [0] Breaking! IHSG Ambruk 4,11%, Terjun Bebas ke Level Terendah Setahun (`d2624879e1e`) | [0] Video: China Balas Tarif Impor Trump, IHSG Terjerembab di Zona Merah (`d4788ac90f2`) | [2] Video: Pasar Pantau Suku Bunga BI, IHSG & Rupiah Lanjutkan Pelemahan (`dcd8c7340c4`) |
| 6 | [0] IHSG Tergelincir, Turun 0,32% ke 7.175 Sebelum Libur Panjang (`dc43cebf8ba`) | [1] Video: Sebab IHSG Anjlok 6%, Ada Apa Dengan Ekonomi RI? (`d085f35e644`) | [1] Video: Dijegal Saham Perbankan, IHSG "Susah Payah" Balik ke 7.700-an (`d4099720136`) |
| 7 | [0] Video: Pasar Pantau Hasil Pemilu Hingga The Fed, IHSG Bergerak Loyo (`d0d49abb854`) | [1] Video: Pengumuman Penting BI Dinanti, IHSG Menguat Tapi Rupiah Melemah (`d44b4a0a9f2`) | [0] Breaking News! IHSG Anjlok 2% (`deec105a411`) |
| 8 | [0] IHSG Dibuka Menguat Tipis, Saham-Saham Ini Ramai Ditransaksikan (`d45d0c3490d`) | [2] Video: IHSG & Rupiah Babak Belur, Investor Asing Mulai Ragu (`dd94324f1b1`) | [2] Video: Selamatkan IHSG & Rupiah, Investor Butuh Aksi Nyata Pemerintah (`d110e5b62ef`) |
| 9 | [2] Video:Perang & Kondisi Amerika Buat Cemas, IHSG & Rupiah Rawan Longsor (`d574a82fe70`) | [0] Video: Sehari Jelang Pemilu, IHSG Ambuk Lebih Dari 1% (`dc582712528`) | [2] Video: Bos MI Bicara Soal Efek Gubernur BI Mundur, IHSG-Rupiah Melemah (`dd8c77250d9`) |
| 10 | [0] IHSG Lanjut Menguat, Dibuka Naik 0,4% Pagi Ini (`d99e70fd593`) | [1] Video: IHSG Tertekan "Triple Shock" hingga Rupiah Dalam Mode Waspada (`deeb3508656`) | [2] Video: Tarif Trump 32% Hantam Indonesia, IHSG & Rupiah Dalam Tekanan (`d831e4e4667`) |

## 21. `q25` — harga minyak dan komoditas pengaruh bursa

`BM25=0.207` | `Dense=0.851` | `Hybrid=0.575` | `diff=+0.368`

| Rank | BM25 | Dense | Hybrid |
|---:|---|---|---|
| 1 | [0] IHSG Dibuka Menguat 0,22% Tembus Level Psikologis 6.700 (`dea0d9b6fe9`) | [2] Video: Harga Minyak Terancam Tembus USD 200/barel Hingga IHSG Amblas (`d8ceaa4f7b7`) | [1] Video: Nasib IHSG & Rupiah Di Tengah Perang Iran - Selat Hormuz Tutup (`d19669aed1c`) |
| 2 | [0] IHSG Ditutup Terkoreksi 0,12% ke Level 6.678 (`d7033f56dd4`) | [0] Breaking News! IHSG Turun 5% (`dc1b0d3f5f9`) | [1] Video: BI Rate Ditahan, IHSG Menguat Lebih 1% & Tembus 6.400 (`d620494985d`) |
| 3 | [0] IHSG Sesi I Tertekan 0,58% ke Level 6.647 (`d7530d75ed9`) | [1] IHSG Mode Waswas, Pantau Rekomendasi Saham Minyak Ini (`d3cd076098c`) | [2] Video: IHSG Gagal Reli Hingga Harga Emas & Minyak Anjlok (`d05ce1c9e4f`) |
| 4 | [0] Breaking News! Pasar Diserbu, IHSG Naik 5% (`deb7e88d05f`) | [1] Video: BI Rate Ditahan, IHSG Menguat Lebih 1% & Tembus 6.400 (`d620494985d`) | [2] Video: Harga Minyak Terancam Tembus USD 200/barel Hingga IHSG Amblas (`d8ceaa4f7b7`) |
| 5 | [1] Video: Nasib IHSG & Rupiah Di Tengah Perang Iran - Selat Hormuz Tutup (`d19669aed1c`) | [1] Video: Nasib IHSG & Rupiah Di Tengah Perang Iran - Selat Hormuz Tutup (`d19669aed1c`) | [0] IHSG Meroket Hari Ini, Ini Pemicunya (`dbafbcd6bf5`) |
| 6 | [0] Breaking News! Pesta Berlanjut, IHSG Naik 4% (`ddc6d379e98`) | [2] Video: IHSG Gagal Reli Hingga Harga Emas & Minyak Anjlok (`d05ce1c9e4f`) | [0] IHSG Dibuka Menguat 0,22% Tembus Level Psikologis 6.700 (`dea0d9b6fe9`) |
| 7 | [2] Video: IHSG Gagal Reli Hingga Harga Emas & Minyak Anjlok (`d05ce1c9e4f`) | [2] Video: IHSG Ditutup Melemah 1,04% Hingga Harga Minyak Dunia Menguat (`d4c7f592359`) | [0] Breaking News! Pasar Diserbu, IHSG Naik 5% (`deb7e88d05f`) |
| 8 | [1] Video: BI Rate Ditahan, IHSG Menguat Lebih 1% & Tembus 6.400 (`d620494985d`) | [1] IHSG Dibuka Naik 0,4%, Uji Level 6.600 hari Ini (`d2cce46b00a`) | [0] Breaking, IHSG Anjlok 1% Lebih ke Level 6.506 (`dd643810fe8`) |
| 9 | [0] IHSG Sesi I Dibuka Naik 0,33% ke Level 6.057 (`dfed48001ff`) | [0] Breaking! IHSG Naik 1% (`da486cf025f`) | [1] IHSG Mode Waswas, Pantau Rekomendasi Saham Minyak Ini (`d3cd076098c`) |
| 10 | [0] IHSG Meroket Hari Ini, Ini Pemicunya (`dbafbcd6bf5`) | [1] Video: Investor Pantau Perang-Pilpres AS, IHSG & Rupiah Kompak Melemah (`d82abefa38b`) | [0] Breaking News! IHSG Naik 2% (`ddf96025683`) |

## 22. `q15` — dividen emiten

`BM25=0.000` | `Dense=0.000` | `Hybrid=0.387` | `diff=+0.387`

| Rank | BM25 | Dense | Hybrid |
|---:|---|---|---|
| 1 | [0] IHSG Nyaman di Zona Hijau, Intip 5 Rekomendasi Saham Hari Ini (`df8acbb6aca`) | [0] IHSG Menguat, Saham EBT Jadi Primadona (`d390453dada`) | [0] Video: IHSG Terbang Lebih Dari 1% Hingga Emiten BREN Digembok (`d89fa8135c1`) |
| 2 | [0] IHSG Masih Merah, Deretan Saham Ini Menarik Buat Dilirik (`d8efa74d39f`) | [0] Video: Emiten Prajogo Pangestu Bikin IHSG Merana, Ternyata Karena Ini (`d458e765006`) | [0] Video: Emiten Prajogo Pangestu Bikin IHSG Merana, Ternyata Karena Ini (`d458e765006`) |
| 3 | [0] IHSG Masih Tertekan, Intip 5 Rekomendasi Saham Hari Ini (`d61a41be8ee`) | [0] Video: IHSG Terbang Lebih Dari 1% Hingga Emiten BREN Digembok (`d89fa8135c1`) | [0] BEI Berlakukan Papan Pemantauan Khusus, Ada Efek ke IHSG? (`d131a16c7ce`) |
| 4 | [0] IHSG Cetak Rekor, Deretan Saham Ini Diprediksi Bakal Raup Cuan (`d34a59e2b87`) | [0] Pelantikan Biden & Pelemahan Dolar, Sentimen Positif IHSG (`dae3780b846`) | [0] Emiten Ramai Buyback Saham Saat IHSG Tertekan, Ini Alasannya! (`dc9fc129730`) |
| 5 | [0] IHSG Cetak Rekor, Deretan Saham Ini Diprediksi Bakal Raup Cuan (`d9e74d7fe6d`) | [0] Video: Efek Penundaan Tarif Impor Terhadap IHSG & Rupiah (`d09f5ebaf3a`) | [1] Video: Menakar Daya Tahan IHSG Usai 4 Hari Merana (`d620cf8f583`) |
| 6 | [0] IHSG Tertekan, Simak 5 Saham Pilihan Hari Ini (`d87ab3fbf17`) | [0] Menakar Pergerakan IHSG di Tengah Gejolak Perang Dagang (`deace7fe3fb`) | [0] IHSG Digendong Emiten Konglo, Naik 0,56% ke Level 7.500 (`dd2f63ed0c6`) |
| 7 | [0] IHSG Menguat 1%, Simak 5 Saham Pilihan Hari Ini (`dc1863a084f`) | [0] BEI Berlakukan Papan Pemantauan Khusus, Ada Efek ke IHSG? (`d131a16c7ce`) | [0] Saham Emiten Prajogo Pangestu Kompak Ambruk Tekan Kinerja IHSG (`d7dfbb25d78`) |
| 8 | [0] IHSG Masih Tertekan, Deretan Saham Ini Menarik Buat Dilirik (`dde22ee60d9`) | [0] Emiten Ramai Buyback Saham Saat IHSG Tertekan, Ini Alasannya! (`dc9fc129730`) | [0] Investor Asing Masuk IHSG di Sesi 1, Ini 10 Saham Paling Banyak Dibeli (`dea610d3068`) |
| 9 | [0] IHSG Keok di Tengah Aksi Jual Asing, Cek Saham Ini Buat Cari Cuan (`d16fdc31d27`) | [0] Video: Prospek Bunga The Fed Turun Tembus 88%, IHSG Cetak Rekor Lagi? (`d92f6016f74`) | [0] IHSG Nyaman di Zona Hijau, Intip 5 Rekomendasi Saham Hari Ini (`df8acbb6aca`) |
| 10 | [0] IHSG Mulai Balik Arah, Intip 5 Rekomendasi Saham Ini (`d1cc2695a44`) | [0] Video: Pasar Pantau Hasil Pemilu Hingga The Fed, IHSG Bergerak Loyo (`d0d49abb854`) | [0] IHSG Menguat, Saham EBT Jadi Primadona (`d390453dada`) |

## 23. `q06` — suku bunga Bank Indonesia dan saham perbankan

`BM25=0.453` | `Dense=0.589` | `Hybrid=0.875` | `diff=+0.422`

| Rank | BM25 | Dense | Hybrid |
|---:|---|---|---|
| 1 | [0] Penyebab IHSG Tiba-Tiba Ambruk 1% (`d6788a479a3`) | [1] Video: Menanti Rilis Suku Bunga BI, IHSG & Rupiah Kompak Melemah (`d7c63e4ec43`) | [2] IHSG Tancap Gas Tembus 8.000 Usai BI Pangkas Suku Bunga (`de168ff442e`) |
| 2 | [1] IHSG Terkoreksi 1,04% Usai BI Tahan Suku Bunga (`ddcc8c9a5cd`) | [1] BI Rate Turun Jadi 5,25%, IHSG Naik Menuju 7.200 (`d35412effd1`) | [1] IHSG Terkoreksi 1,04% Usai BI Tahan Suku Bunga (`ddcc8c9a5cd`) |
| 3 | [1] Breaking! IHSG Ambruk 1% Lebih Usai BI Tahan Suku Bunga (`d0002284e4c`) | [1] Video: IHSG Terus Tertekan Hingga BI Tahan Suku Bunga (`d0da8741d9a`) | [1] BI Rate Turun Jadi 5,25%, IHSG Naik Menuju 7.200 (`d35412effd1`) |
| 4 | [1] IHSG Sesi 2 Ditutup Naik 0,53% Usai BI Tahan Suku Bunga (`d1210a3effa`) | [0] Video: IHSG & Rupiah Kompak Menguat (`d191d0fcbae`) | [1] Breaking News! IHSG Tiba-Tiba Anjlok 1,3% (`db682c8a058`) |
| 5 | [0] Video: Jelang Libur Panjang, IHSG Ditutup Loyo (`d7c43fd016b`) | [2] IHSG Tancap Gas Tembus 8.000 Usai BI Pangkas Suku Bunga (`de168ff442e`) | [1] Breaking! IHSG Ambruk 1% Lebih Usai BI Tahan Suku Bunga (`d0002284e4c`) |
| 6 | [1] Breaking! IHSG Melesat 1% Usai BI Rate Turun ke 5% (`d32139813a4`) | [1] Video: Suku Bunga BI Ditahan, IHSG & Rupiah Kompak Keok (`dda72c8b82b`) | [1] Breaking! IHSG Melesat 1% Usai BI Rate Turun ke 5% (`d32139813a4`) |
| 7 | [2] IHSG Tancap Gas Tembus 8.000 Usai BI Pangkas Suku Bunga (`de168ff442e`) | [1] Video: Suku Bunga Tetap di 6%, BI Sukses Jadi Obat Kuat IHSG & Rupiah? (`dc5eeeb17dc`) | [1] IHSG Sesi 2 Ditutup Naik 0,53% Usai BI Tahan Suku Bunga (`d1210a3effa`) |
| 8 | [1] Breaking News! IHSG Tiba-Tiba Anjlok 1,3% (`db682c8a058`) | [1] Video: BI Rate Dipangkas, IHSG Lanjut Reli & Rupiah Malah Merana (`d85aa55a054`) | [0] Video: Jelang Libur Panjang, IHSG Ditutup Loyo (`d7c43fd016b`) |
| 9 | [1] IHSG Sesi 1 Ditutup Lompat 0,81%, Saham Perbankan Masih Bertenaga (`d3f76f3a27a`) | [1] Market Focus: IHSG Ditutup Hijau - Proyeksi Suku Bunga BI (`dc2b199a80b`) | [2] IHSG Ditutup Naik 1,03%! BI Rate Turun, Saham Bank Pesta (`d57eace2fc7`) |
| 10 | [0] IHSG Sesi 1 Naik 0,68%, Ada Transaksi Rp9,4 Triliun di Saham Ini (`d0004a5c91e`) | [0] Video: Nasib Rupiah & IHSG Hadapi Efek Suku Bunga The Fed Naik (`de8ab5a9043`) | [1] Video: IHSG Terus Tertekan Hingga BI Tahan Suku Bunga (`d0da8741d9a`) |

## 24. `q17` — inflasi dan pasar modal

`BM25=0.300` | `Dense=0.425` | `Hybrid=0.757` | `diff=+0.457`

| Rank | BM25 | Dense | Hybrid |
|---:|---|---|---|
| 1 | [1] Tren IPO Jumbo Meningkat, IHSG di 2022 Berpotensi Naik 13-15% (`d813e1d5b42`) | [0] Video: Trump Bikin Geger! Rupiah Amblas & IHSG Ambruk Lebih Dari 2% (`d895989da95`) | [0] OJK: Reformasi Pasar Modal Ibarat "Detox", IHSG Merah jadi Konsekuensi (`d580a91b0a3`) |
| 2 | [0] OJK: Reformasi Pasar Modal Ibarat "Detox", IHSG Merah jadi Konsekuensi (`d580a91b0a3`) | [2] Video: Inflasi AS Kembali Turun, IHSG dan Rupiah Kompak Menguat (`d53bf3ce4b0`) | [2] Video: Inflasi AS Melandai, IHSG Bisa Lanjut Menguat? (`dd3090e8625`) |
| 3 | [2] Video: Inflasi AS Melandai, IHSG Bisa Lanjut Menguat? (`dd3090e8625`) | [0] Video: Analis Beberkan Daftar Sentimen Negatif Penyebab IHSG Anjlok (`dc5db3ba007`) | [1] Tren IPO Jumbo Meningkat, IHSG di 2022 Berpotensi Naik 13-15% (`d813e1d5b42`) |
| 4 | [0] Breaking: IHSG Anjlok 1,76% ke 8.183, Saham Emiten Emas Berguguran (`d51317b4e55`) | [2] Video: Inflasi AS Melandai, IHSG Bisa Lanjut Menguat? (`dd3090e8625`) | [2] Video: Inflasi AS Kembali Turun, IHSG dan Rupiah Kompak Menguat (`d53bf3ce4b0`) |
| 5 | [0] Breaking News! IHSG Naik 1% (`d807712b250`) | [0] OJK: Reformasi Pasar Modal Ibarat "Detox", IHSG Merah jadi Konsekuensi (`d580a91b0a3`) | [2] Menanti Rilis Inflasi AS, IHSG Menghijau & Rupiah Bergerak Melemah (`df177f4d7d9`) |
| 6 | [1] Video: Rupiah Masih Lesu Saat IHSG Bergerak Menguat, Ada Sentimen Apa? (`d3f659ec9e6`) | [0] Video: Surplus Dagang RI Turun & ULN Naik, IHSG Amblas ke 6.400-an (`d0b575f68fd`) | [2] Video: Investor Pantau Rilis Inflasi AS, IHSG & Rupiah 'Kudu' Waspada? (`ddcf27f751b`) |
| 7 | [0] IHSG Pagi Ini Dibuka Naik 0,26%, 272 Saham di Zona Hiijau (`d652f247b29`) | [0] Video: Investor Pantau Perang-Pilpres AS, IHSG & Rupiah Kompak Melemah (`d82abefa38b`) | [2] Video: Data Inflasi AS Dinanti, Rupiah Loyo Tapi IHSG Rebound (`d74f3f52cc6`) |
| 8 | [0] IHSG Dibuka Menguat 0,25% ke Level 5.940 (`d0cdb637816`) | [0] Video: Kabar Buruk Timur Tengah Berlanjut, Rupiah & IHSG Anjlok (`daa9715a4d2`) | [0] Video: Analis Beberkan Daftar Sentimen Negatif Penyebab IHSG Anjlok (`dc5db3ba007`) |
| 9 | [0] IHSG Ditutup Menguat 0,82% pada Akhir Sesi I (`d757974559a`) | [0] Video: IHSG Ambruk Tinggalkan 7.700 Hingga Rupiah Kembali Loyo (`d3340ac0db4`) | [1] Video: Rupiah Masih Lesu Saat IHSG Bergerak Menguat, Ada Sentimen Apa? (`d3f659ec9e6`) |
| 10 | [0] Breaking! IHSG Melesat 1% (`d605d0c96b0`) | [2] Menanti Rilis Inflasi AS, IHSG Menghijau & Rupiah Bergerak Melemah (`df177f4d7d9`) | [0] IHSG Dibuka Menguat 0,58% ke Level 5.126 (`ddb3d6ba01d`) |

## 25. `q16` — laba bersih emiten perbankan

`BM25=0.000` | `Dense=0.000` | `Hybrid=1.000` | `diff=+1.000`

| Rank | BM25 | Dense | Hybrid |
|---:|---|---|---|
| 1 | [0] IHSG Sesi 1 Menguat 0,89%, Tiga Saham Jadi Incaran (`d299192aab5`) | [0] The Fed Tahan Suku Bunga, IHSG Berhasil Rebound (`d44f449bb80`) | [1] Video: Jelang Libur Panjang, IHSG Ditutup Loyo (`d7c43fd016b`) |
| 2 | [0] IHSG Dibuka Menguat 0,29% ke Level 8.235 (`d8b2f298201`) | [0] Saham Emiten Prajogo Pangestu Kompak Ambruk Tekan Kinerja IHSG (`d7dfbb25d78`) | [0] IHSG Melemah, Asing Ramai-Ramai Jual Deretan Saham Ini (`dbd3cdc94a8`) |
| 3 | [0] Breaking, IHSG Melesat 1% Lebih Dekati Level 8.300 (`d02d8bf2e40`) | [0] IHSG Menguat, Saham EBT Jadi Primadona (`d390453dada`) | [0] IHSG Tembus Level 6.300, Asing Balik Borong Bank Jumbo (`d3bf7c82ba1`) |
| 4 | [0] IHSG Cetak Rekor, Deretan Saham Ini Diprediksi Bakal Raup Cuan (`d34a59e2b87`) | [0] Bahana TCW Proyeksi IHSG Akhir Tahun Dekati Level 7.000 (`d67f4bd65fe`) | [0] Asing Berburu Bank dan Komoditas Saat IHSG Terkoreksi (`dc948525011`) |
| 5 | [0] IHSG Cetak Rekor, Deretan Saham Ini Diprediksi Bakal Raup Cuan (`d9e74d7fe6d`) | [0] Video: Window Dressing Tipis, ke Mana Arah IHSG Akhir Tahun? (`d02c743448a`) | [0] IHSG Terbang 1,65% Ditopang Kinerja Emiten Blue Chip (`d6ef2545004`) |
| 6 | [0] Breaking! IHSG Lompat 4% Usai Pertemuan Dasco dengan Bos Himbara (`d02660c5204`) | [0] IHSG Tancap Gas Tembus 8.000 Usai BI Pangkas Suku Bunga (`de168ff442e`) | [0] Asing Ramai-Ramai Jual MEDC hingga BBCA Saat IHSG Ambles (`dd22010eac9`) |
| 7 | [0] IHSG Naik 1% Meski Rupiah Masih Lemah, Ini Penyebabnya (`d82bddddadc`) | [0] Video: IHSG Terbang Lebih Dari 1% Hingga Emiten BREN Digembok (`d89fa8135c1`) | [0] IHSG Sesi 1 Ditutup Lompat 0,81%, Saham Perbankan Masih Bertenaga (`d3f76f3a27a`) |
| 8 | [0] Breaking! IHSG Tiba-Tiba Melesat 2% Lebih, Ini Penyebabnya (`d768cfafb87`) | [0] Asing Berburu Bank dan Komoditas Saat IHSG Terkoreksi (`dc948525011`) | [0] IHSG Sesi 1 Menguat 0,89%, Tiga Saham Jadi Incaran (`d299192aab5`) |
| 9 | [0] IHSG Sukses Menghijau Akhir Pekan, Simak 5 Saham Pilihan Hari Ini (`d38c72483bf`) | [0] MSCI, Lembaga Dunia Paling Berpengaruh di Saham yang Bikin IHSG Ambruk (`ddfb1dfc826`) | [0] The Fed Tahan Suku Bunga, IHSG Berhasil Rebound (`d44f449bb80`) |
| 10 | [0] IHSG Masih Tertekan, Ini 5 Rekomendasi Saham yang Patut Dilirik (`d91fb55f8bf`) | [0] BEI Berlakukan Papan Pemantauan Khusus, Ada Efek ke IHSG? (`d131a16c7ce`) | [0] IHSG Dibuka Menguat 0,29% ke Level 8.235 (`d8b2f298201`) |
