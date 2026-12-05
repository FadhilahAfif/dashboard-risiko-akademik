# Verifikasi dashboard Streamlit

Snapshot verifikasi 5 Desember 2026: Windows, Python 3.13.14, Streamlit 1.68.0, dan Plotly 7.2.0. Cara mereproduksi pemeriksaan tersedia pada [README](../README.md). Data/model yang diverifikasi disertakan dalam repositori pada `artifacts/current/`; tes integrasi menggunakannya secara langsung.

## Paket dan ketepatan hasil

Paket `20261205T022241Z-c36dfd57-portable-v1` berasal dari ekspor Colab `20261205T022241Z-c36dfd57`. Paket memakai model XGBoost native UBJSON dan preprocessing sklearn terpisah, tanpa fit ulang. Checksum semua artefak diperiksa. Waktu ekspor sumber tercantum pada manifest.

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

Perintah `.venv-dashboard\Scripts\python.exe -m unittest discover -s tests -v` menghasilkan **46 tes lulus**, tanpa kegagalan atau skip.

| Area | Tes | Cakupan utama |
| --- | ---: | --- |
| Ekspor notebook | 8 | Kontrak ekspor, identitas, evaluasi, parity, dan ZIP pada data kecil |
| Pembacaan paket | 5 | Skema, checksum, jalur, kolom, kunci, sentinel, dan ID cache |
| Metrik | 6 | Penyebut berbobot, mahasiswa tumpang tindih, filter, gap, nilai 0/-1, komposisi |
| Grafik | 5 | Empat grafik utama, batas histogram, status, sumber tambahan, audit |
| Prediksi | 7 | Dua belas fitur, validasi, kelas positif, versi, model hilang, seluruh reference asli |
| UI AppTest | 7 | Navigasi, filter, sumber terpisah, submit/edit/reset, input tidak sah, metadata opsional |
| Revisi analisis | 6 | Heatmap dan penyebut, nilai UCI, subkelompok, confusion matrix/ROC, bar pembayaran, kelayakan audit |

Tes notebook memakai data kecil; verifikasi paket di atas memakai hasil ekspor run penuh Colab.

Pemeriksaan tambahan mencocokkan hitungan UI untuk satu modul/periode, beberapa modul/periode, dan pilihan kosong terhadap agregasi sumber. Cache model diperiksa dengan ID paket baru; pemuatan artefak juga diperiksa dari working directory lain.

Histogram berisi 25.710 nilai valid, termasuk seluruh 244 nilai tepat 100. Jumlah seluruh bin sama dengan jumlah nilai valid. Sebanyak 6.883 sentinel kosong dikeluarkan; nilai 0 tetap disertakan.

## Cakupan visualisasi dan interaksi

- Empat halaman dapat dibuka. Ringkasan menampilkan enam grafik berisi data; total dua puluh grafik tersedia melalui halaman lainnya.
- Tampilan diperiksa pada lebar sekitar 1366px dan 390px. Kolom menjadi bertumpuk pada layar sempit; navigasi sidebar dapat dibuka.
- Form prediksi diperiksa dengan data reference, perubahan fitur, submit, dan reset. Simulasi diberi label terpisah; reset memulihkan data asli dan membersihkan hasil.
- UCI dan helpdesk memakai populasi masing-masing; evaluasi tetap mencakup kedua skenario. Filter OULAD tidak mengubah cakupan tersebut. Pengujian AppTest memeriksa 4.424 catatan UCI, 273 pengaduan, dan tujuh grafik evaluasi setelah filter OULAD berubah.
- Sumber yang tidak tersedia diberi pesan; model yang hilang menghentikan prediksi tanpa menghalangi empat grafik analisis. Metadata sumber opsional yang tidak ada ditulis “tidak tersedia”.

## Deployment

Paket portable mempertahankan preprocessing dan kelas prediksi dari run asli. Hasil pemeriksaan Linux tersedia pada [laporan validasi deployment](cloud-validation.json).

Dua tes tambahan memeriksa format model native, pemuatan preprocessing tanpa snapshot XGBoost, serta kegagalan yang jelas jika model native hilang. Total 46 tes lulus pada Windows dan Linux. Pada Linux, kelas dan skor seluruh reference identik dengan Colab; laporan tersedia pada [cloud-validation.json](cloud-validation.json).

## Batas interpretasi

Dashboard memenuhi bagian visualisasi minimal empat grafik melalui tren LMS, perbandingan mata kuliah, histogram, dan boxplot pada Ringkasan. Kartu angka serta form prediksi tidak dihitung sebagai grafik. Ini tidak menyatakan seluruh penugasan selesai: laporan jurnal dan pemeriksaan referensi tetap merupakan pekerjaan kelompok yang terpisah.

Data historis dari OULAD, UCI, dan helpdesk berasal dari populasi berbeda. Model mempertahankan kohort dan metode notebook; belum divalidasi untuk keputusan kampus nyata atau sebagai prediksi yang terkalibrasi. Simulasi perubahan fitur tidak membuktikan dampak intervensi. Versi ini berjalan lokal dan tidak mencakup hosting daring.
