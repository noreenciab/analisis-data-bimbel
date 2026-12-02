# Laporan Temuan Analisis Data Bimbel (Apr 2025 – Okt 2026)

> Laporan untuk pemilik bimbel, ditulis dalam bahasa sehari-hari. Semua murid, tutor, dan sekolah ditulis sebagai ID untuk melindungi privasi anak. Analisis lengkapnya ada di [`notebooks/02_eda.ipynb`](../notebooks/02_eda.ipynb), dan versi interaktifnya di [dashboard](https://dashboard-data-bimbel.streamlit.app/).
>
> Dibuat: 3 Desember 2026.

## Ringkasan

Selama April 2025 – Oktober 2026 bimbel mencatat **5.305 sesi les** dari **122 murid** dan **35 tutor**. Bisnis tumbuh, tetapi ada tiga hal yang perlu perhatian: murid paling sering berhenti di 1–3 bulan pertama, beban per tutor sedang di titik tertinggi, dan sepertiga sesi bergantung pada satu sekolah.

Lima temuan terpenting:

1. **Bisnis tumbuh.** Dari sekitar 200–270 sesi per bulan di pertengahan 2025 menjadi 360–430 sesi per bulan.
2. **Libur sekolah adalah penyebab utama bulan sepi.** Saat libur Lebaran 2026 sesi turun 90%, sedangkan selama puasa (sekolah tetap masuk) hanya turun 21%.
3. **1–3 bulan pertama adalah masa paling rawan.** Separuh murid yang berhenti hanya les sekitar 3 bulan. Murid juga paling banyak berhenti di akhir semester (Desember–Januari, Juni–Juli).
4. **Tutor kewalahan.** Hanya 14 dari 35 tutor yang masih aktif. Rata-rata beban naik ke **31 sesi per tutor** di September 2026, tertinggi selama periode data.
5. **Murid dari rekomendasi teman lebih setia.** 44% dari mereka berhenti, dibanding 63% murid yang datang dari Instagram.

## 1. Pertumbuhan dan musim

Jumlah sesi naik dari sekitar 200–270 per bulan (Mei–Juli 2025) menjadi 360–430 per bulan. Rata-rata sepanjang periode adalah 307 sesi per bulan. Sekitar 76% sesi adalah murid SD dan 14% murid TK. Hampir semua sesi berdurasi 60 menit.

Bulan sepi selalu bertepatan dengan libur sekolah: Juni 2025, Desember 2025, Maret 2026 (paling sepi, 175 sesi), dan Juni–Juli 2026. Di bulan sepi, dua hal turun sekaligus: jumlah murid yang les **dan** seberapa sering mereka les. Contohnya Maret 2026: murid aktif turun dari 44 ke 36, dan rata-rata sesi per murid turun dari 6,8 ke 4,9.

Setelah libur, jumlah sesi cepat pulih. April 2026 dan September 2026 termasuk bulan tersibuk.

![Tren bulanan](figures/02_tren_bulanan.png)

*Grafik 1. Sesi, murid aktif, dan sesi per murid per bulan. Arsiran = libur sekolah dan Ramadan.*

**Artinya untuk bimbel:** penurunan saat libur sekolah adalah pola tahunan yang bisa diperkirakan, bukan tanda bisnis melemah. Bulan-bulan ini bisa direncanakan sejak awal.

## 2. Ramadan dan libur Lebaran 2026

Penurunan di Maret 2026 terutama disebabkan oleh **2 minggu libur sekolah Lebaran (16–27 Maret)**, bukan oleh puasa sebulan penuh. Selama puasa, ketika sekolah tetap masuk, les masih berjalan.

| Periode | Sesi per minggu (median) | Perubahan |
| --- | --- | --- |
| 6 minggu sebelum Ramadan | 87 | |
| Ramadan, sekolah masih masuk (23 Feb – 15 Mar) | 69 | −21% |
| Libur sekolah Lebaran (16–27 Mar) | 8,5 | −90% |
| 6 minggu sesudahnya | 102 | +17% |

![Sesi harian sekitar Ramadan 2026](figures/03b_ramadan_harian.png)

*Grafik 2. Sesi harian akhir Januari – April 2026. Penurunan tajam hanya terjadi saat libur sekolah Lebaran.*

- Di dua minggu libur Lebaran hanya ada 13 dan 4 sesi. Ini dua minggu paling sepi di seluruh data.
- Begitu sekolah masuk lagi (30 Maret), les langsung pulih. Bahkan 6 minggu sesudahnya lebih ramai daripada sebelum Ramadan, kemungkinan karena murid mengejar ketertinggalan atau bersiap ujian.
- Selama puasa jam les bergeser. Sesi malam (pukul 17.00 ke atas) turun dari 24% menjadi 5%, dan les pindah ke pagi dan siang, kemungkinan karena waktu berbuka dan tarawih.
- Semua mapel ikut turun, termasuk mengaji (−62%). Penurunan paling tajam ada di Matematika (−76%).

**Artinya untuk bimbel:** selama Ramadan, tawarkan jadwal pagi dan siang sejak awal. Untuk libur sekolah, bisa dicoba paket khusus, misalnya kelas mengaji intensif atau persiapan semester baru, supaya minggu-minggu libur tidak kosong.

*Catatan: ini baru satu kali Ramadan yang tercatat. Ramadan 2025 terjadi sebelum pencatatan dimulai.*

## 3. Kapan les berlangsung

Waktu tersibuk adalah **Senin–Rabu pukul 13.00–16.00**. Senin, Selasa, dan Rabu masing-masing menampung sekitar 19–20% sesi. Sabtu dan Minggu bersama-sama hanya 12%.

![Heatmap hari dan jam](figures/05_heatmap_hari_jam.png)

*Grafik 3. Jumlah sesi per hari × jam mulai. Makin gelap = makin sibuk.*

- Ada dua "shift": siang (13.00–16.00) dan malam (sekitar 18.00). Pukul 17.00 hampir kosong, kemungkinan karena waktu istirahat, mandi, dan salat.
- Jam les mengikuti jam pulang sekolah. **TK** banyak les pukul 10.00–13.00, **SD** pukul 14.00–15.00 dan 18.00, sedangkan **SMP** pukul 15.00–16.00 dan 19.00.

![Jam les per jenjang](figures/06_jam_per_jenjang.png)

*Grafik 4. Jam mulai les per jenjang (persen sesi di tiap jenjang).*

**Artinya untuk bimbel:** tutor paling sulit dicari untuk slot Senin–Rabu siang. Saat merekrut, prioritaskan tutor yang bisa mengajar di jam itu. Slot pagi dan akhir pekan masih longgar, sehingga bisa ditawarkan (misalnya dengan potongan harga) untuk meratakan beban.

## 4. Mapel yang dicari per jenjang

Layanan Al-Qur'an (mengaji dan muraja'ah) adalah layanan terbesar. Jadi bimbel ini bukan hanya bimbel akademik, tetapi juga bimbel mengaji.

| Jenjang | Mapel utama |
| --- | --- |
| Pra-sekolah & TK | Calistung (baca-tulis-hitung): 95% sesi pra-sekolah, 78% sesi TK. Mengaji muncul di sekitar 23% sesi TK |
| SD | Paling beragam: Mengaji 26%, Matematika 25%, Muraja'ah 16%, Bahasa Inggris 14%. Sekitar 36% sesi berisi lebih dari satu mapel |
| SMP | Matematika (56%) dan Bahasa Inggris. Hampir selalu satu mapel per sesi |
| SMA | Sains, Sosial, dan Matematika (jumlah murid sedikit) |

![Mapel per jenjang](figures/07_kelompok_per_jenjang.png)

*Grafik 5. Kelompok mapel utama per jenjang (persen per baris).*

Porsi **Calistung menyusut tajam** di paruh kedua 2026, dari 20–40% sesi di 2025 menjadi sekitar 6% di September 2026. Penyebabnya kemungkinan murid TK lama sudah naik ke SD, sementara murid TK baru yang masuk sedikit.

![Komposisi mapel per bulan](figures/09_komposisi_mapel_bulanan.png)

*Grafik 6. Porsi kelompok mapel per bulan. Porsi Calistung menyusut di 2026.*

**Artinya untuk bimbel:** untuk murid SD, tutor yang bisa mengajar mengaji **dan** mapel umum paling fleksibel. Perlu dicek juga apakah promosi untuk orang tua anak TK perlu diperkuat.

## 5. Murid baru, murid berhenti, dan lama bertahan

Masa paling rawan adalah **1–3 bulan pertama**. Dari murid yang berhenti, 43% berhenti dalam 2 bulan aktif atau kurang. Murid yang melewati masa itu cenderung bertahan lama, bahkan lebih dari setahun.

![Bulan aktif per murid](figures/12_bulan_aktif.png)

*Grafik 7. Berapa bulan murid aktif les. Banyak murid berhenti setelah 1–2 bulan.*

Dalam laporan ini, murid dianggap **berhenti** jika tidak ada sesi selama 45 hari atau lebih. Angka 45 hari dipilih karena hampir semua jeda les normal (95%) hanya 2 minggu atau kurang, dan 45 hari cukup panjang untuk menutup libur sekolah. Dengan aturan ini, 75 dari 122 murid sudah berhenti dan 47 masih aktif di akhir data.

- **Murid baru** datang 0–11 per bulan, paling banyak di Juli–Agustus (awal tahun ajaran) dan Januari (awal semester).
- **Murid berhenti** paling banyak di Desember 2025, Januari 2026, dan Juni–Juli 2026, yaitu saat rapor dibagikan. Kemungkinan orang tua mengevaluasi les di waktu ini.
- Murid yang mulai di **TK** paling sering berhenti (70%). Ini wajar karena les Calistung biasanya selesai setelah anak bisa membaca.

![Murid baru dan berhenti](figures/11_murid_baru_berhenti.png)

*Grafik 8. Murid baru vs murid berhenti per bulan. Bar "berhenti" di Agustus–September 2026 masih bisa bertambah karena data belum lengkap.*

Grafik terakhir di bagian ini membagi murid per kelompok waktu mulai (per 3 bulan), lalu menunjukkan berapa persen yang masih les di bulan ke-1, ke-2, dan seterusnya. Penurunan terbesar selalu terjadi di bulan ke-1 sampai ke-3.

![Retensi per kelompok waktu mulai](figures/13_kohort.png)

*Grafik 9. Persen murid yang masih les di bulan ke-n sejak mulai, per kelompok waktu mulai (3 bulanan). Kelompok April–Juni 2025 banyak berisi murid lama, sehingga tampak lebih setia.*

**Artinya untuk bimbel:** hubungi orang tua secara aktif di bulan pertama (misalnya laporan perkembangan singkat), dan sekali lagi menjelang pembagian rapor. Untuk murid TK yang sudah lancar membaca, tawarkan lanjutan, misalnya mengaji atau pendampingan PR SD.

## 6. Dari mana murid mengenal bimbel

**Instagram mendatangkan murid paling banyak, tetapi murid dari rekomendasi teman lebih setia.** Data ini diambil dari formulir pendaftaran, hanya untuk 87 murid yang mulai sejak Juni 2025.

| Sumber | Murid yang berhenti | Lama les (median) |
| --- | --- | --- |
| Teman | 44% | 6 bulan aktif |
| Instagram | 63% | 3 bulan aktif |

![Sumber info](figures/14_sumber_info.png)

*Grafik 10. Jumlah murid baru per sumber info (murid yang mulai sejak Juni 2025).*

- Instagram mendatangkan 49 murid (56%) dan teman 27 murid (31%). Keluarga (3) dan grup WhatsApp (1) hanya sedikit.
- Jumlah murid per sumber masih puluhan, sehingga selisih beberapa murid saja bisa mengubah persentasenya. Anggap ini sebagai petunjuk, bukan kepastian.

**Artinya untuk bimbel:** program referral (misalnya potongan harga untuk orang tua yang mengajak teman) layak dicoba. Instagram tetap penting untuk menjangkau keluarga baru. Pastikan juga formulir pendaftaran selalu diisi, supaya sumber murid baru tetap tercatat.

## 7. Tutor: beban dan ketergantungan

Beban per tutor sedang di titik tertinggi: **rata-rata 31 sesi per tutor di September 2026**. Sebelumnya biasanya 15–25 sesi. Penyebabnya, jumlah tutor aktif turun ke 12–14 orang tepat saat jumlah sesi sedang tinggi.

![Tutor aktif dan beban per bulan](figures/16_tutor_bulanan.png)

*Grafik 11. Tutor aktif dan beban rata-rata per tutor per bulan.*

- **Pergantian tutor tinggi.** Hanya 14 dari 35 tutor yang masih aktif di akhir data. Tutor paling banyak berhenti di Desember 2025 dan Juli 2026 (akhir semester), sama seperti pola murid.
- **Sesi terpusat pada sedikit tutor.** 5 tutor memegang 37% dari semua sesi, dan 10 tutor memegang 61%. Tutor paling aktif adalah T15 (472 sesi, 15 murid) dan T09 (466 sesi, aktif selama 18 bulan penuh).
- **Tutor baru langsung mendapat beban berat.** T34 mulai Agustus 2026 dan sudah memegang 13 murid, dengan 97 sesi di September saja.
- Kehilangan satu tutor utama langsung terasa. Dua tutor di 10 besar (T07 dan T13) berhenti bersamaan di akhir Desember 2025.

![Tutor dengan sesi terbanyak](figures/15_tutor_teraktif.png)

*Grafik 12. Tutor dengan sesi terbanyak (ID tutor).*

![Konsentrasi sesi](figures/17_konsentrasi.png)

*Grafik 13. Porsi sesi kumulatif: makin melengkung ke atas, makin terpusat sesi pada sedikit tutor atau murid.*

**Artinya untuk bimbel:** rekrutmen tutor baru sebaiknya menjadi prioritas, terutama tutor yang bisa mengajar Senin–Rabu siang. Pertimbangkan juga cara mempertahankan tutor utama, misalnya insentif atau jadwal yang tidak terlalu padat, karena kehilangan satu tutor berarti kehilangan banyak sesi.

*Catatan: laporan September 2026 belum 100% masuk, jadi beban sebenarnya bisa sedikit lebih tinggi.*

## 8. Asal sekolah murid

Satu SD swasta, **SCH06**, menyumbang **sekitar 30% dari seluruh sesi**: 24 murid, dilayani 22 tutor berbeda. Murid berasal dari 56 sekolah, tetapi 30 sekolah di antaranya hanya punya 1 murid.

| Sekolah | Jenjang | Negeri/swasta | Jumlah murid |
| --- | --- | --- | --- |
| SCH06 | SD | Swasta | 24 |
| SCH07 | SD | Negeri | 7 |
| SCH04 | SD | Swasta | 5 |
| SCH05 | SD | Swasta | 5 |
| SCH03 | TK | Swasta | 5 |

*Nama sekolah ditulis sebagai ID.*

- Sekitar 67% murid bersekolah di sekolah swasta.
- 10 murid paling rajin les (8% murid) menyumbang 33% sesi. Semuanya murid SD, 9 di antaranya sudah les sejak awal pencatatan, dan 4 di antaranya bersekolah di SCH06. Enam dari sepuluh terutama belajar mengaji atau muraja'ah.

**Artinya untuk bimbel:** kemungkinan besar bimbel menyebar dari mulut ke mulut di komunitas orang tua SCH06. Menjaga kepuasan orang tua di sana sangat penting, karena masalah di satu komunitas bisa berdampak besar. Cara yang sama (referral antarorang tua) bisa dicoba di sekolah yang sudah punya 3–5 murid, seperti SCH07, SCH04, dan SCH05.

## 9. Rekomendasi

Dua langkah paling mendesak adalah **merekrut tutor** dan **menjaga murid baru di 3 bulan pertama**. Langkah lain bisa dijalankan bertahap.

| Prioritas | Langkah | Dasar temuan |
| --- | --- | --- |
| 1 | Rekrut tutor baru, terutama untuk Senin–Rabu pukul 13.00–16.00 | Beban 31 sesi per tutor (tertinggi); hanya 14 tutor aktif (bagian 3 & 7) |
| 2 | Hubungi orang tua murid baru secara rutin di bulan pertama, misalnya laporan perkembangan singkat | 43% murid yang berhenti hanya bertahan 2 bulan aktif atau kurang (bagian 5) |
| 3 | Evaluasi bersama orang tua menjelang pembagian rapor (Desember dan Juni) | Murid paling banyak berhenti di akhir semester (bagian 5) |
| 4 | Coba program referral untuk orang tua | Murid dari teman lebih setia; SCH06 tumbuh dari mulut ke mulut (bagian 6 & 8) |
| 5 | Siapkan paket libur sekolah dan jadwal pagi selama Ramadan | Libur Lebaran −90%, sesi malam saat puasa turun drastis (bagian 2) |
| 6 | Tawarkan lanjutan untuk murid TK yang sudah lancar membaca, dan cek promosi untuk orang tua anak TK | 70% murid TK berhenti; porsi Calistung turun ke 6% (bagian 4 & 5) |
| 7 | Pertahankan tutor utama, misalnya lewat insentif | 5 tutor memegang 37% sesi (bagian 7) |

## 10. Catatan tentang data

- **Sumber:** laporan sesi dari tutor (Google Form) ditambah rekap tagihan Oktober 2025, dari 15 April 2025 sampai 21 Oktober 2026. Setiap baris adalah sesi yang benar-benar terjadi. Pembatalan dan ketidakhadiran tidak tercatat.
- **Bulan tidak lengkap:** April 2025 dan Oktober 2026 hanya terekam sebagian, jadi tidak dipakai di grafik tren bulanan.
- **Laporan terlambat:** tutor bisa melapor hingga 30 hari setelah sesi, sehingga data September–Oktober 2026 mungkin belum lengkap.
- **Jumlah murid kecil (122):** persentase per kelompok bisa berubah banyak hanya karena beberapa murid. Anggap angka per kelompok sebagai petunjuk.
- **Penyebab** yang ditulis "kemungkinan" adalah dugaan dari pola data. Yang sudah dikonfirmasi pemilik: bimbel tidak punya libur resmi, dan penurunan saat libur terjadi karena orang tua menghentikan les sementara.
- **ID:** murid (S001…), tutor (T01…), dan sekolah (SCH01…) ditulis dengan ID untuk melindungi privasi anak.
- **Dashboard interaktif:** [dashboard-data-bimbel.streamlit.app](https://dashboard-data-bimbel.streamlit.app/).
