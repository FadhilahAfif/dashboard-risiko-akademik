# Verifikasi dashboard Streamlit

Pemeriksaan selesai pada 5 Desember 2026 di Windows, Python 3.13.14, Streamlit 1.68.0, dan Plotly 7.2.0. Aplikasi lokal: http://127.0.0.1:8501/. Cara menjalankan ulang tersedia pada [README](../README.md).

## Paket dan ketepatan hasil

Paket aktif `20261205T022241Z-c36dfd57-windows` berasal dari ZIP pengguna `20261205T022241Z-c36dfd57`. ZIP asli tidak diubah; adaptasi memulihkan snapshot XGBoost Linux menjadi pipeline yang dapat dibaca Windows tanpa fit ulang. Checksum semua artefak diperiksa. Waktu ekspor sumber tercantum pada manifest.

| Tabel | Baris |
| --- | ---: |
| gold_students | 32.593 |
| weekly_activity | 321.131 |
| uci_students | 4.424 |
| helpdesk_categories | 5 (total 273 pengaduan) |
| model_metrics | 6 |
| fairness_summary | 8 |
| fairness_groups | 36 |
| feature_importance | 22 |
| prediction_reference | 8.149 |

Gold berisi 28.785 mahasiswa unik dan 17.208 catatan dengan hasil Fail/Withdrawn. Duplikasi kunci akademik, ketidakcocokan identitas reference, dan ketidakcocokan fitur reference semuanya 0. Seluruh 8.149 prediksi reference memiliki kelas identik dengan Colab; selisih skor maksimum `2.9802322387695312e-08`, di bawah toleransi `1e-6`. Metrik dan fairness Test A dihitung ulang oleh verifier. Bukti terstruktur: [bundle-validation.json](bundle-validation.json).

## Pengujian otomatis

Perintah `.venv-dashboard\Scripts\python.exe -m unittest discover -s tests -v` menghasilkan **37 tes lulus**, tanpa kegagalan atau skip, dalam 10,369 detik.

| Area | Tes | Cakupan utama |
| --- | ---: | --- |
| Ekspor notebook | 8 | Kontrak ekspor, identitas, evaluasi, parity, dan ZIP pada data kecil |
| Pembacaan paket | 5 | Skema, checksum, jalur, kolom, kunci, sentinel, dan ID cache |
| Metrik | 6 | Penyebut berbobot, mahasiswa tumpang tindih, filter, gap, nilai 0/-1, komposisi |
| Grafik | 5 | Empat grafik utama, batas histogram, status, sumber tambahan, audit |
| Prediksi | 7 | Dua belas fitur, validasi, kelas positif, versi, model hilang, seluruh reference asli |
| UI AppTest | 6 | Navigasi, filter, sumber terpisah, submit/edit/reset, input tidak sah, metadata opsional |

Tes notebook lokal memakai fixture kecil; pelaksanaan penuh Colab dilakukan pengguna dan hasil ZIP aslinya kemudian diverifikasi. Tidak ada klaim menjalankan ulang seluruh proses Colab di laptop.

Pemeriksaan penerimaan tambahan mencocokkan hitungan UI untuk satu modul/periode, beberapa modul/periode, dan pilihan kosong terhadap agregasi sumber, lalu reset. ID paket baru menghasilkan objek model baru, sehingga cache model sebelumnya tidak dipakai. Aplikasi juga dicoba melalui AppTest dari working directory lain dan tetap menemukan artefak.

Histogram berisi 25.710 nilai valid, termasuk seluruh 244 nilai tepat 100. Jumlah seluruh bin sama dengan jumlah nilai valid. Sebanyak 6.883 sentinel kosong dikeluarkan; nilai 0 tetap disertakan.

## Pemeriksaan browser

- Empat halaman dapat dibuka. Ringkasan menampilkan empat grafik berisi data; total sepuluh grafik tersedia melalui halaman lainnya.
- Lebar laptop sekitar 1366px dan layar sempit 390px diperiksa. Kolom menjadi bertumpuk pada layar sempit; navigasi sidebar dapat dibuka. Judul evaluasi yang terlalu panjang diringkas dan diperiksa ulang. Histogram dan boxplot final diperiksa setelah perbaikan batas bin.
- Prediksi nyata untuk catatan `BBB|2013B|486391` menghasilkan skor risiko 23,1% dan kelas 0. Mengganti nilai asesmen dari 86,75 menjadi 20 lalu submit menghasilkan 96,0% dan kelas 1, berlabel simulasi. Reset memulihkan data asli dan membersihkan hasil.
- UCI dan helpdesk memakai populasi masing-masing; evaluasi tetap mencakup kedua skenario. Filter OULAD tidak mengubah cakupan tersebut. Pengujian AppTest memeriksa 4.424 catatan UCI, 273 pengaduan, dan tiga grafik evaluasi setelah filter OULAD berubah.
- Sumber yang tidak tersedia diberi pesan; model yang hilang menghentikan prediksi tanpa menghalangi empat grafik analisis. Metadata sumber opsional yang tidak ada ditulis “tidak tersedia”.

## Waktu pada laptop ini

Pengukuran satu proses AppTest, bukan waktu jaringan atau render browser: pemanggilan pertama 2,275 detik; rerun hangat 0,324 detik. Satu inferensi hangat 0,0078 detik. Sasaran rerun hangat di bawah 2 detik dan prediksi di bawah 1 detik terpenuhi. Angka ini bukan benchmark lintas perangkat.

## Review dan batas hasil

Review independen menemukan batas histogram nilai 100, jumlah mahasiswa unik pada rincian sumber yang belum mengikuti filter, metadata opsional yang dapat gagal atau terbaca sebagai nol, serta dokumen verifikasi yang belum tersedia. Semuanya ditangani; perbaikan perilaku disertai tes regresi yang gagal sebelum perbaikan dan lulus setelahnya. Tidak ada temuan yang sengaja ditunda.

Dashboard memenuhi bagian visualisasi minimal empat grafik melalui tren LMS, perbandingan mata kuliah, histogram, dan boxplot pada Ringkasan. Kartu angka serta form prediksi tidak dihitung sebagai grafik. Ini tidak menyatakan seluruh penugasan selesai: laporan jurnal dan pemeriksaan referensi tetap merupakan pekerjaan kelompok yang terpisah.

Data historis dari OULAD, UCI, dan helpdesk berasal dari populasi berbeda. Model mempertahankan kohort dan metode notebook; belum divalidasi untuk keputusan kampus nyata atau sebagai prediksi yang terkalibrasi. Simulasi perubahan fitur tidak membuktikan dampak intervensi. Versi ini berjalan lokal dan tidak mencakup hosting daring.
