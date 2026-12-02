# data/

Semua data proyek, beserta cerita bagaimana data mentah yang berantakan diubah menjadi dataset bersih. Hanya `processed/` dan `reference/` yang dipublikasikan. Keduanya **anonim**: murid, tutor, dan sekolah hanya muncul sebagai ID (`S001`, `T01`, `SCH01`).

**Daftar isi:** [Folder](#folder) · [Alur data](#alur-data) · [Kamus data](#kamus-data-processed) · [Data mentah & masalahnya](#data-mentah--masalahnya) · [Keputusan cleaning](#keputusan-cleaning) · [Validasi mapping nama](#validasi-mapping-nama) · [Catatan](#catatan)

## Folder

| Folder | Isi | Publik? |
|---|---|---|
| `raw/` | Ekspor Google Form laporan sesi (2025 & 2026), rekap tagihan Oktober 2025, formulir pendaftaran | **Tidak**: berisi nama anak, alamat, dan nomor telepon |
| `private/` | Master ID ↔ nama, file mapping & koreksi, catatan bernama | **Tidak**: sumber kebenaran ID, berisi nama asli |
| `reference/` | `kategori_mapel.csv`: kamus 24 mapel resmi + 2 aktivitas, beserta kata kunci regex | Ya |
| `processed/` | Dataset bersih (output notebook 01) dan hasil model (output notebook 03) | Ya |

`raw/` dan `private/` dikecualikan lewat `.gitignore`. **Jangan mengedit file di `processed/` secara manual.** Ubah file mapping/koreksi atau kamus, lalu jalankan ulang notebook.

## Alur data
```
raw/ + private/ (mapping) + reference/
        │  notebooks/01_data_cleaning.ipynb
        ▼
processed/sesi_bersih.csv + dim_*.csv
        │  notebooks/03_model_churn.ipynb
        ▼
processed/panel_churn.csv, model_*.csv, risiko_churn_terbaru.csv  ──►  app/ (dashboard)
```

**Model data (*star schema*):**
```
   dim_murid ─┐
   dim_tutor ─┼── sesi_bersih ── dim_mapel
 dim_sekolah ─┘
```
Kunci penghubung: `murid_id`, `tutor_id`, `sekolah_id`, dan kode mapel (kolom `mp_*` / `mapel_utama` ↔ `dim_mapel.kode`).

## Kamus data `processed/`

### `sesi_bersih.csv`: tabel fakta, 1 baris = 1 sesi les (5.305 baris)
| Kolom | Arti |
|---|---|
| `tanggal`, `tahun`, `bulan`, `minggu`, `hari`, `akhir_pekan` | Waktu sesi (`minggu` = tanggal Senin awal minggu) |
| `murid_id`, `tutor_id`, `sekolah_id` | ID anonim. `T00` = tutor tidak diketahui (2 sesi) |
| `jenjang`, `tingkat`, `jenis_sekolah` | Jenjang (Pra-sekolah/TK/SD/SMP/SMA/Umum), kelas, Negeri/Swasta |
| `jam_mulai`, `jam_selesai`, `jam_mulai_int`, `durasi_menit` | Jam les hasil parsing teks bebas |
| `mapel_utama`, `kelompok_utama` | Mapel yang disebut pertama dan kelompoknya (8 kelompok) |
| `n_mapel`, `mp_*` (24 kolom) | Multi-label: `True` jika sesi memuat mapel tersebut |
| `akt_pr_ujian`, `akt_semua_mapel` | Aktivitas (pendampingan PR/ujian, semua mapel), bukan mapel |
| `sumber` | `form_2025`, `form_2026`, atau `rekap_okt_2025` |
| `lag_lapor_hari` | Selisih hari antara sesi dan waktu laporan dikirim |
| `flag_tanggal`, `flag_durasi`, `catatan_*` | Penanda baris yang diperbaiki/meragukan, beserta keterangannya |

### Tabel dimensi
| File | Baris | Isi |
|---|---|---|
| `dim_murid.csv` | 122 | Ringkasan per murid: sesi pertama/terakhir, jumlah sesi, **bulan aktif** (jumlah bulan kalender yang ada sesinya), jenjang awal/terakhir, sekolah terakhir (dari sesi terakhir yang **punya** data sekolah; 6 murid tidak pernah punya data sekolah), tanggal daftar, `sumber_info` (kanal pendaftaran; hanya tersedia untuk murid yang mengisi formulir sejak Jun 2025) |
| `dim_tutor.csv` | 35 | Ringkasan per tutor: periode aktif, jumlah sesi & murid, jenjang/mapel terbanyak |
| `dim_sekolah.csv` | 56 | Jenjang, Negeri/Swasta, jumlah murid & sesi (nama sekolah tidak dipublikasikan) |
| `dim_mapel.csv` | 27 | Kamus mapel + jumlah sesi: 24 mapel, 2 aktivitas, 1 baris "tidak terkategori" (9 sesi) |

### Output model churn (notebook 03)
| File | Baris | Isi |
|---|---|---|
| `panel_churn.csv` | 722 | Panel **murid × bulan aktif** (Jun 2025 – Okt 2026). Fitur hanya dihitung dari sesi sampai akhir bulan itu. `churn` = 1 jika setelah bulan itu tidak ada sesi selama ≥ 45 hari. Kosong (108 baris, Agu–Okt 2026) jika periode pengamatannya belum lengkap |
| `model_metrik.csv` | 5 | ROC-AUC, PR-AUC, presisi top-5/bulan, dan rentang 95% per metode di data uji (Mar–Jul 2026) |
| `model_prediksi_uji.csv` | 206 | Skor regresi logistik untuk setiap baris data uji, beserta kenyataannya (`churn`) |
| `model_odds_ratio.csv` | 23 | Odds ratio regresi logistik per fitur (setelah *one-hot*) |
| `risiko_churn_terbaru.csv` | 47 | Daftar risiko murid aktif September 2026, dari model akhir |

Desain dan hasil model dijelaskan di [`models/README.md`](../models/README.md).

## Data mentah & masalahnya

> Hasil eksplorasi awal sebelum cleaning, yang menjadi dasar langkah-langkah di `notebooks/01_data_cleaning.ipynb`. Contoh nama di bagian ini **fiktif**.

### Sumber
| Sumber | Isi | Baris |
|---|---|---:|
| Ekspor Google Form 2025 | Laporan sesi Apr 2025 – Jan 2026 | 2.072 |
| Ekspor Google Form 2026 | Laporan sesi Jan – Okt 2026 | 2.963 |
| Rekap tagihan Oktober 2025 | Satu sheet per murid, disusun admin untuk penagihan | 387 |

Di data Google Form, satu baris berarti satu laporan sesi yang dikirim tutor. Semua kolom diisi bebas, tanpa dropdown atau validasi.

### Keterbatasan struktural
- **Tidak ada kolom hadir/batal.** Setiap baris adalah sesi yang benar-benar terjadi, jadi model prediksi pembatalan **tidak bisa** dibuat. Alternatif yang realistis: prediksi murid berhenti (*churn*) atau *forecasting* jumlah sesi.
- **Celah Oktober 2025.** Google Form hanya berisi 1 sesi bertanggal Oktober 2025, padahal bulan lain berisi sekitar 200–400 sesi. Data bulan itu hanya ada di rekap tagihan.
- **Tidak ada ID unik** untuk murid, tutor, maupun sekolah. Juga tidak ada data biaya, paket, atau wilayah.

### Masalah per kolom (Google Form)
| Kolom | Masalah | Contoh pola |
|---|---|---|
| Struktur | File 2025 punya 17 kolom kosong ekstra. Nama header berbeda antar file | `Dokumentasi` vs `Dokumensi` |
| Nama tutor/murid | Spasi dan kapitalisasi (tutor 2025: 59 variasi → 39 setelah dirapikan), typo, nama lengkap vs panggilan, **nama kembar** | `Rina` / `Rina ` / `rina`, `Rnia` |
| Asal sekolah | Satu sekolah ditulis belasan cara, 142 isian `-`, dan isian kabur | `SDIT X`, `SD IT X`, `SD X`, `X`; `SDN 3`, `TK` |
| Kelas | Relatif bersih, dengan beberapa kategori aneh. Perubahan kelas di Juli = naik kelas (valid) | `Umum`, `Baru mau masuk kelas 1` |
| Mata pelajaran | Teks bebas dengan lebih dari 2.700 variasi: mapel bercampur topik, beberapa mapel dalam satu sesi, sinonim | `Matematika` / `MTK` / `Math`; `Mengaji + Mtk, aqidah` |
| Durasi | Berupa teks rentang jam. Sekitar 99% bisa diolah otomatis; sisanya tidak logis atau bukan jam | `16.00 - 16. 45`, `1400-15.00`, `16.0p-17.00`, `14.4` |
| Tanggal les | 1 tahun tidak valid, dan sekitar 31 tanggal mencurigakan (salah tahun, tanggal les setelah laporan dikirim, hari/bulan tertukar) | `8/6/0097` |
| Duplikat | 200 kombinasi murid+tanggal muncul lebih dari sekali. Sebagian sah (beda tutor/mapel/jam), sebagian laporan terkirim ganda | — |
| Foto | Link Google Drive berisi foto anak | Wajib dihapus |

Pola penting: tutor sering mengirim laporan **borongan di awal bulan**, jadi `Timestamp` tidak sama dengan tanggal les. `Timestamp` dipakai untuk **memvalidasi** tanggal les.

### Rekap tagihan Oktober 2025
**Layout:** satu sheet per murid atau keluarga. Logo dan judul ada di baris 2–5, header di baris 7, data mulai baris 8. Sheet keluarga berisi beberapa blok murid yang dipisah baris kosong, dengan nomor urut mulai ulang. Nama sheet adalah **nama panggilan**, bukan nama di data.

**Masalah utama: tanggal dengan dua tipe data.**

| Tipe sel | Porsi | Yang terjadi | Perbaikan |
|---|---:|---|---|
| Datetime | ±36% | Tanggal 1–12 terbaca dengan hari/bulan tertukar (2 Okt → 10 Feb) karena perbedaan *locale* | Tukar hari ↔ bulan |
| Teks | ±64% | Tanggal 13–31 tidak bisa ditafsirkan sebagai tanggal, sehingga tersimpan sebagai teks dalam format M/D/Y | Baca sebagai M/D/Y |

**Dua versi file:** versi lama berisi campuran September dan Oktober, sedangkan versi `10.1` berisi semua sesi Oktober (365 sesi unik, 50 murid). Hanya versi `10.1` yang dipakai, dan hanya baris bertanggal Oktober.

**Anomali kecil:** 3 baris bergeser kolom (jam masuk ke kolom tanggal), 1 tanggal salah tahun, dan 3 duplikat.

### Privasi
Data berisi **nama lengkap anak**, nama sekolah, dan **foto anak**. Konsekuensinya:
- Nama murid, tutor, dan sekolah diganti ID (`S001`, `T01`, `SCH01`)
- Link foto dan teks bebas (mapel) dihapus dari data publik
- Data mentah dan file mapping disimpan di folder privat yang tidak dipublikasikan

## Keputusan cleaning

> Ringkasan keputusan di `notebooks/01_data_cleaning.ipynb` beserta alasannya. Contoh disamarkan.

### Hasil akhir
| | Jumlah |
|---|---:|
| Sesi bersih | 5.305 |
| Murid | 122 |
| Tutor | 35 |
| Sekolah | 56 (dari 152 variasi penulisan) |
| Mata pelajaran | 24 (dari >2.700 variasi teks) |
| Periode | Apr 2025 – Okt 2026 |

### Sumber & tanggal
| Keputusan | Alasan |
|---|---|
| Oktober 2025 diambil dari rekap tagihan versi `10.1`, hanya baris bertanggal Oktober | Google Form kosong di bulan itu. Rekap versi lama hanya subset, dan file rekap berisi sheet usang |
| Sel datetime di rekap: hari ↔ bulan ditukar. Sel teks: dibaca M/D/Y | Diagnosis dari campuran tipe data (efek *locale*). Hasilnya terbukti: hampir semua baris jatuh di Oktober |
| Tanggal Form divalidasi terhadap `Timestamp` (selisih wajar 0–60 hari) | Ada pembanding alami. Tanggal yang tidak wajar dicoba diperbaiki dengan beberapa kandidat (tahun, bulan, tukar hari/bulan) |
| Perbaikan "bulan disamakan dengan timestamp" tetap diberi `flag_tanggal` | Ini kandidat yang paling spekulatif, jadi keputusan pakai/tidaknya diserahkan ke tahap analisis |

### Identitas (nama → ID)
| Keputusan | Alasan |
|---|---|
| Mapping nama dibuat manual dan diverifikasi, **bukan** *fuzzy matching* otomatis | Dua nama tutor yang hanya beda satu huruf ternyata orang berbeda. Pasangan lain yang juga beda satu huruf ternyata orang yang sama |
| Nama kembar (8 kasus) dipisah berdasarkan kelas/sekolah | Anak berbeda dengan nama panggilan sama |
| Mapping divalidasi terhadap 24 rekap tagihan bulanan | Sumber independen: satu sheet tagihan = satu anak/keluarga. Hasilnya 2 mapping dikoreksi ([detail](#validasi-mapping-nama)) |
| **Master file** sebagai sumber kebenaran ID | ID tidak boleh bergeser saat ada data baru. ID lama tidak pernah diubah atau dipakai ulang |
| Formulir pendaftaran dipakai sebagai sumber identitas tambahan | Diisi orang tua, berisi nama lengkap + panggilan. Hasilnya 2 alias ditemukan dan 1 nama kembar baru dipisah |

### Sumber informasi murid
| Keputusan | Alasan |
|---|---|
| Formulir pendaftaran **tidak** dibaca langsung oleh notebook | Berisi alamat, nomor telepon, dan nama orang tua. Yang disimpan hanya hasil pencocokan (nama baku, tanggal daftar, sumber info) di file privat |
| Pencocokan formulir ↔ murid diverifikasi manual | Nama panggilan sering berbeda, dan ada nama kembar. Dicocokkan lewat nama lengkap, panggilan, sekolah, kelas, dan tanggal daftar vs sesi pertama. 82 dari 95 pendaftar cocok; 13 sisanya tidak punya sesi di data |
| Jawaban dikelompokkan: Instagram, Teman, Keluarga, Grup WhatsApp | "Saudara", "Adik", dan "dari tante" digabung menjadi Keluarga. Jawaban asli tetap disimpan di `sumber_info_detail` |
| Murid tanpa formulir → "Tidak diketahui" (41 murid) | Formulir baru dipakai sejak Juni 2025. Tidak diisi tebakan |

### Sekolah (152 → 56)
| Lapis | Isi |
|---|---|
| 1. Normalisasi | Huruf kapital, tanda baca, prefiks (`sd it` → `SDIT`), singkatan wilayah, nama kota dihapus |
| 2. Mapping manual | 86 varian typo/ejaan → nama baku. Contoh: satu SMP swasta ditulis dengan **7 cara berbeda** |
| 3. Konsolidasi per murid | Satu anak hanya bersekolah di satu tempat per jenjang. Isian minoritas **hanya** diganti kalau terlalu umum (`SDN 3`), beda kelurahan saja, atau sporadis (≤10%). Isian yang spesifik dan konsisten tidak diganti karena mungkin anaknya pindah sekolah |
| 4. Koreksi pemilik data | 7 kasus yang tidak bisa diputuskan otomatis dicek langsung oleh pemilik data, dan diterapkan paling akhir |

Catatan: di kota ini, SDN dibedakan per kelurahan (nomor saja belum spesifik), sedangkan nomor SMPN/SMAN sudah unik per kota.

### Mata pelajaran
| Keputusan | Alasan |
|---|---|
| Kamus = **daftar 24 mapel resmi** bimbel (`reference/kategori_mapel.csv`) | Kategori sesuai cara bisnis memandang layanannya, dan bisa diedit tanpa mengubah kode |
| Multi-label (`mp_*`), ditambah `mapel_utama` = mapel yang disebut pertama | Satu sesi sering berisi beberapa mapel |
| "PR/ujian" dan "semua mapel" dijadikan **aktivitas** (`akt_*`), bukan mapel | Keduanya bisa muncul bersama mapel apa pun |
| Muraja'ah **tidak** digabung dengan Mengaji | 179 sesi hanya berisi Muraja'ah, dan maknanya berbeda (mengulang hafalan vs belajar membaca) |
| Mapel langka (misalnya 1 sesi) tetap di kamus | Menghapusnya membuat sesi jadi "tidak terkategori". Penyederhanaan dilakukan di tahap analisis/model |
| Kata kunci ambigu dicek dan diperbaiki | Contoh salah tangkap: "soal **cerita**" (matematika), "bahasa inggris **warna**" |

### Lain-lain
| Keputusan | Alasan |
|---|---|
| Durasi di-*parse* jadi `jam_mulai`, `jam_selesai`, `durasi_menit`. Hasil yang tidak logis → kosong + flag | Lebih jujur daripada menebak |
| 99 laporan ganda dihapus. 92 kasus dua sesi di hari yang sama dipertahankan | Laporan ganda punya murid, tutor, tanggal, dan jam yang sama. Dua sesi di hari yang sama itu sah (beda jam/tutor/mapel) |
| Output: tabel fakta + 4 tabel dimensi (*star schema*) | Memudahkan dashboard dan menjadi titik awal tabel fitur model |

## Validasi mapping nama

> Pendamping bagian 5 di `notebooks/01_data_cleaning.ipynb`. Semua contoh sengaja **tanpa nama asli**.

### Latar belakang
Nama murid dan tutor di data laporan sesi diisi bebas, sehingga muncul tiga jenis masalah:

| Masalah | Contoh pola (disamarkan) |
|---|---|
| Typo / variasi ejaan | `Rina` vs `Rnia` (nama fiktif) |
| Nama lengkap vs nama panggilan | nama lengkap 3 kata vs panggilan 1 kata |
| **Nama kembar**: anak berbeda dengan nama sama | dua anak bernama sama, satu di TK, satu di SD kelas 3 |

Mapping awal dibuat dari bukti **di dalam data itu sendiri**: kemiripan nama, murid atau tutor yang sama, serta kelas dan sekolah yang konsisten. Kelemahannya, bukti internal ini bisa *circular*. Karena itu, mapping divalidasi lagi dengan **sumber independen**.

### Sumber validasi
**24 file rekap tagihan bulanan** (Mei 2025 – Oktober 2026, total 8.575 baris), yang disusun admin untuk menagih biaya les ke orang tua.

Kunci logikanya: **satu sheet = satu unit tagihan** (satu anak, atau satu keluarga kalau kakak-adik). Admin mengenal setiap keluarga secara langsung, jadi pengelompokan per sheet adalah "kebenaran lapangan" yang tidak bergantung pada ejaan nama.

### Metode
| Yang divalidasi | Pertanyaan | Dianggap terkonfirmasi jika… |
|---|---|---|
| Mapping murid (A → B) | Apakah A dan B anak yang sama? | A tercatat di sheet yang sama dengan B |
| Nama kembar (pisahkan X) | Apakah memang dua anak berbeda? | Kedua profil (kelas/sekolah/tutor) ditagih di **sheet berbeda** |
| Mapping tutor (A → B) | Apakah A dan B tutor yang sama? | A dan B mengajar **murid yang sama** di sheet yang sama |

Proses ini **tidak dimasukkan ke notebook**, karena:
1. Ini validasi satu kali, bukan langkah transformasi data. Hasilnya sudah tertanam di file mapping yang dibaca notebook.
2. Inputnya data privat yang tidak dipublikasikan, jadi notebook akan gagal dijalankan oleh orang lain.
3. Bukti per mapping tetap tercatat di kolom `alasan` pada file mapping privat (jejak audit).

### Hasil
| Kategori | Total | ✅ Terkonfirmasi | 🔧 Dikoreksi | ❔ Tidak bisa dicek* |
|---|---:|---:|---:|---:|
| Mapping murid | 19 | 10 | 1 | 8 |
| Aturan nama kembar | 8 | 6 | 0 (1 aturan dipertajam) | 2 |
| Mapping tutor | 17 | 10 | 0 | 7 |

\* *Tidak bisa dicek* berarti ejaan tersebut tidak muncul di rekap tagihan. Ini wajar: admin biasanya sudah memakai nama yang rapi saat membuat tagihan, sedangkan typo hanya muncul di laporan tutor.

**Koreksi yang dilakukan:**
1. **Satu mapping murid salah arah.** Sebuah nama lengkap awalnya dipetakan ke anak A, karena kelasnya (*belum sekolah*) cocok dengan perjalanan kelas anak A. Rekap ternyata mencatatnya di **sheet anak B**. Mapping dipindahkan ke anak B.
   → *Pelajaran: kecocokan atribut (kelas) saja tidak cukup kuat, karena dua anak bisa sama-sama "belum sekolah" di periode yang sama.*
2. **Satu mapping baru ditemukan.** Sebuah nama lengkap yang awalnya dianggap anak tersendiri ternyata ditagih di sheet yang sama dengan anak lain. Perjalanan kelasnya konsisten: TK B (2025) → Kelas 2 (2026).
3. **Satu aturan nama kembar dipertajam.** Aturan pemisahan awalnya memakai kriteria *jenjang = TK*. Karena koreksi nomor 2 di atas, anak yang dulu TK sekarang digabung ke profil SD, sehingga aturan diganti memakai **nama sekolah** yang lebih spesifik.
4. **Satu mapping tutor naik keyakinan** dari *sedang* ke *tinggi*. Nama panggilan pendek yang ambigu, karena ada dua tutor dengan nama depan sama, terbukti hanya pernah mengajar murid-murid salah satu tutor.

**Dampak ke dataset:**

| | Sebelum | Sesudah |
|---|---:|---:|
| Murid unik | 124 | **123** |
| Mapping berkeyakinan "sedang" | 5 | **2** |

Jumlah sesi tidak berubah (5.305). Yang berubah hanya ke `murid_id` mana beberapa sesi tersebut ditautkan. (Jumlah murid akhir menjadi 122 setelah pencocokan dengan formulir pendaftaran.)

**Pertanyaan terbuka (dikonfirmasi ke pemilik data):**
- Satu sheet bernama "[nama] 2" berisi anak dengan sekolah dan kelas yang sama dengan anak lain yang bernama sama, tapi tutornya berbeda. Untuk sementara dianggap **anak yang sama**.
- Satu anak TK dengan nama panggilan pendek mungkin sama dengan anak TK lain (tutor sama, kelas sama, bulan berdekatan). Untuk sementara dianggap **berbeda**.

### Temuan sampingan: kualitas rekap tagihan
Validasi ini juga menunjukkan bahwa rekap tagihan **tidak layak dipakai mentah-mentah sebagai sumber data sesi**:
- **Sheet usang ikut tersalin.** File bulanan dibuat dengan menyalin file bulan sebelumnya. Akibatnya, ada sheet berisi data satu bulan (September 2025) yang masih ikut di setiap file sampai Oktober 2026.
- **Data salah tempel.** Satu sheet berisi data sesi milik anak lain selama dua bulan, dan data satu bulan milik seorang murid muncul di dua sheet sekaligus.

Karena itu, notebook hanya mengambil rekap untuk bulan yang **tidak ada di Google Form** (Oktober 2025), dan memfilter barisnya **berdasarkan tanggal**, sehingga data usang dan salinan otomatis terbuang.

## Catatan
- **Bulan tidak lengkap:** April 2025 (data mulai 15 Apr) dan Oktober 2026 (data diekspor ±21 Okt).
- **Laporan terlambat:** tutor melapor hingga 30 hari setelah sesi, jadi data dianggap lengkap s.d. **21 Sep 2026**.
- **Tidak ada data pembatalan/absen:** setiap baris adalah sesi yang benar-benar terjadi.
- **Kasus terbuka:** beberapa laporan atas nama yang mirip dua murid lain, dengan kelas yang tidak cocok. Mungkin laporan ganda dengan nama yang salah, atau anak lain.
- File CSV ditulis dengan akhir baris Windows (CRLF) saat notebook dijalankan di Windows. Isinya sama persis dengan versi LF.
