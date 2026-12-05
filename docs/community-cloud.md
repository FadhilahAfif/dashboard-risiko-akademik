# Deploy ke Streamlit Community Cloud

Repositori menyertakan data, preprocessing yang sudah dilatih, dan model XGBoost native UBJSON. Deployment menjalankan inferensi CPU; tidak memerlukan Colab, GPU, database, atau secrets aplikasi.

## Konfigurasi deployment

Pada [Streamlit Community Cloud](https://share.streamlit.io/), masuk menggunakan akun yang memiliki akses ke repositori GitHub, lalu pilih **Create app / Deploy an app** dan gunakan:

| Pengaturan | Nilai |
| --- | --- |
| Repository | `FadhilahAfif/dashboard-risiko-akademik` |
| Branch | `feat/dashboard-analysis-revision` |
| Main file path | `app.py` |
| Python pada Advanced settings | **3.13** |
| Secrets | Kosong; aplikasi ini tidak memerlukan secrets |

Branch tersebut memuat revisi dashboard dan paket portable. Jika perubahan sudah digabung ke `main`, branch deployment dapat disesuaikan ke `main`.

Tekan **Deploy**, tunggu pemasangan dependensi selesai, kemudian periksa log build jika ada kegagalan. Community Cloud menggunakan `requirements.txt` dan `packages.txt` pada root repositori. Jangan memakai `requirements-dev.txt` untuk deployment biasa, dan jangan mengaktifkan virtual environment Windows di server.

## Pemeriksaan setelah deploy

1. Ringkasan menampilkan 32.593 catatan, 28.785 mahasiswa unik, dan enam grafik pada pilihan seluruh data.
2. Eksplorasi UCI menampilkan 4.424 catatan dan Helpdesk menampilkan 273 pengaduan.
3. Evaluasi menampilkan empat tab, termasuk confusion matrix dan ROC XGBoost Test A.
4. Pada Prediksi risiko, pilih catatan asli dan submit. Pastikan skor/kelas muncul; ubah satu fitur, submit kembali, lalu reset.

Uji otomatis memeriksa seluruh 8.149 reference, sedangkan alur di atas memeriksa antarmuka pada instance Cloud yang sebenarnya. Hasil pengujian Linux lokal tidak dengan sendirinya berarti aplikasi sudah diterbitkan di Community Cloud.

## Berkas model untuk server

Paket ini telah diuji pada Windows dan container Linux dengan Python 3.13. Di Linux, 46 tes lulus, seluruh 8.149 kelas dan skor reference identik dengan Colab, endpoint kesehatan Streamlit merespons `ok`, dan submit prediksi melalui browser menghasilkan skor 23,1% untuk catatan `BBB|2013B|486391`. Container pengujian dibatasi 1 GiB memori dan 2 CPU; ini bukan jaminan kapasitas atau performa instance Community Cloud.

Laporan parity Linux: [cloud-validation.json](cloud-validation.json). Pengujian dilakukan lokal menggunakan Linux; instance Community Cloud belum diterbitkan.

| Berkas | Fungsi |
| --- | --- |
| `artifacts/current/models/preprocessor.joblib` | Pipeline preprocessing sklearn yang sudah dilatih, tanpa snapshot XGBoost |
| `artifacts/current/models/xgboost.ubj` | XGBClassifier dalam format native UBJSON |
| `artifacts/current/models/feature_schema.json` | Urutan 12 fitur, kategori, dan aturan validasi |
| `artifacts/current/manifest.json` | Format inferensi, ID paket, versi, dan checksum |

Loader menyusun kembali pipeline untuk inferensi tanpa memanggil `fit`. Versi dependensi tetap dikunci. Berkas native dan preprocessing wajib berasal dari paket yang sama; `.gitattributes` mempertahankan byte artefak agar checksum tidak berubah saat checkout.

Untuk membuat ulang paket portable dari pipeline legacy yang sudah dapat dimuat di lingkungan lokal, jalankan `scripts/prepare_cloud_bundle.py`. Skrip memeriksa parity sebelum mengganti paket aktif dan menyimpan backup lokal. Jangan menjalankannya ulang pada paket portable yang sudah disertakan.

## Jika deployment gagal

| Gejala | Pemeriksaan |
| --- | --- |
| Paket Python gagal dipasang | Pilih Python 3.13 dan periksa error pertama pada build log. Pastikan `requirements.txt` serta `constraints-model.txt` tersedia. |
| `libgomp.so.1` tidak ditemukan | Pastikan `packages.txt` berisi `libgomp1` ikut terunggah pada branch deployment. |
| Berkas model hilang atau checksum salah | Pastikan seluruh `artifacts/current/` ada pada branch yang dipilih; jangan hanya mengunggah `app.py`. |
| Grafik tampil tetapi prediksi gagal | Periksa versi dependensi dan keberadaan kedua artefak model portable. Jangan melonggarkan pemeriksaan versi/checksum untuk melewati error. |
| Tampilan masih versi lama | Periksa nama branch dan commit yang digunakan deployment. |

Referensi: [organisasi berkas](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/file-organization), [dependensi Linux](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/app-dependencies), dan [konfigurasi deployment](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy).
