# Academic EWS — Dashboard Risiko Akademik Mahasiswa

Dashboard interaktif untuk mengeksplorasi risiko akademik mahasiswa, membandingkan hasil analisis dari beberapa sumber, dan mencoba prediksi model **XGBoost**. Proyek ini menggunakan **Python, Streamlit, dan Plotly**, dengan pengolahan data serta pelatihan model dilakukan melalui Google Colab.

Data hasil pengolahan dan model siap pakai sudah tersedia di repositori. Pengguna tidak perlu menjalankan ulang Colab untuk membuka dashboard.

## Preview

![Halaman Ringkasan Academic EWS menampilkan indikator akademik, filter mata kuliah dan periode, tren aktivitas LMS, serta komposisi hasil akhir mahasiswa.](docs/images/dashboard-preview.png)

*Halaman Ringkasan: empat indikator utama, filter OULAD, dan dua dari enam grafik analisis.*

## Fitur

| Halaman | Isi utama |
| --- | --- |
| **Ringkasan** | Empat indikator dan enam grafik: aktivitas LMS mingguan, komposisi hasil akhir, risiko per mata kuliah, heatmap mata kuliah × periode, histogram nilai, dan boxplot nilai. |
| **Eksplorasi data** | Tujuh grafik dari OULAD, UCI, dan Helpdesk: cakupan LMS, beban kredit, risiko subkelompok, pembayaran, distribusi nilai, perbandingan semester, dan pengaduan. |
| **Prediksi risiko** | Pemilihan catatan uji, inferensi XGBoost dengan 12 fitur, simulasi perubahan masukan, dan reset ke data asli. |
| **Evaluasi model** | Empat tab berisi perbandingan performa, confusion matrix dan ROC, audit keadilan, serta pengaruh fitur global. |

Filter mata kuliah dan periode berlaku pada analisis OULAD. Data UCI, Helpdesk, dan hasil evaluasi tetap menggunakan cakupan masing-masing. Secara keseluruhan tersedia **20 grafik** di tiga halaman analisis; halaman prediksi berisi formulir dan hasil inferensi.

## Menjalankan dashboard

### Prasyarat

- Windows dengan **Python 3.13**. Lingkungan yang telah diuji memakai Python 3.13.14.
- Koneksi internet untuk mengunduh repositori dan memasang dependensi pada setup pertama.
- Git jika menggunakan perintah clone. Alternatifnya, pilih **Code → Download ZIP** di GitHub lalu ekstrak.

### 1. Ambil repositori

```powershell
git clone https://github.com/FadhilahAfif/dashboard-risiko-akademik.git
cd dashboard-risiko-akademik
```

Jika menggunakan Download ZIP, buka PowerShell di folder hasil ekstrak yang berisi `app.py`.

### 2. Siapkan lingkungan Python

Jalankan satu kali dari folder proyek:

```powershell
py -3.13 -m venv .venv-dashboard
.\.venv-dashboard\Scripts\python.exe -m pip install -r requirements.txt
```

`requirements.txt` menyertakan versi dependensi model melalui `constraints-model.txt`. Gunakan lingkungan ini agar pipeline tersimpan dapat dimuat dengan versi yang sesuai.

### 3. Jalankan aplikasi

Klik dua kali **[Mulai Dashboard.cmd](Mulai%20Dashboard.cmd)**, atau jalankan:

```powershell
.\.venv-dashboard\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501
```

Buka **[http://127.0.0.1:8501](http://127.0.0.1:8501)** di browser. Biarkan terminal tetap terbuka selama aplikasi digunakan; tekan **Ctrl+C** untuk menghentikannya.

Untuk penggunaan berikutnya, cukup jalankan `Mulai Dashboard.cmd`. Setup dependensi tidak perlu diulang selama lingkungannya masih tersedia.

## Deploy ke Streamlit Community Cloud

Gunakan repository `FadhilahAfif/dashboard-risiko-akademik`, branch `feat/dashboard-analysis-revision`, entrypoint `app.py`, dan Python **3.13** pada Advanced settings. Secrets aplikasi tidak diperlukan. Data, model, `requirements.txt`, dan `packages.txt` sudah disiapkan.

Setelah deploy, periksa halaman Ringkasan dan jalankan satu prediksi untuk memastikan model berhasil dimuat.

## Data dan model

Paket aktif pada [`artifacts/current/`](artifacts/current/) berisi **13 berkas**, dengan ukuran total sekitar **4,1 MB**:

- Sembilan tabel Parquet/CSV untuk visualisasi, evaluasi, dan referensi prediksi.
- Model XGBoost native UBJSON dan preprocessing sklearn yang digunakan saat pelatihan.
- Skema 12 fitur dan manifest berisi sumber, versi, jumlah baris, serta checksum.

| Sumber | Data yang digunakan dashboard |
| --- | --- |
| [OULAD](https://archive.ics.uci.edu/dataset/349/open+university+learning+analytics+dataset) | 32.593 catatan akademik, 28.785 mahasiswa unik, dan 321.131 baris aktivitas mingguan. |
| [UCI Student Dropout and Academic Success](https://archive.ics.uci.edu/dataset/697/predict+students+dropout+and+academic+success) | 4.424 catatan mahasiswa untuk analisis status studi, pembayaran, dan nilai semester. |
| [University Students Complaints](https://huggingface.co/datasets/alaminxpro/university-students-complaints) | 273 pengaduan pada split train, diringkas menjadi lima kategori. |

Catatan akademik memiliki granularitas **mahasiswa × mata kuliah × periode**. Satu mahasiswa dapat memiliki beberapa catatan. Ketiga sumber berasal dari populasi berbeda dan tidak digabung sebagai mahasiswa yang sama.

Model demo menggunakan **XGBoost Test A**, dengan fitur pengamatan hingga hari ke-90. Kelas **1** berarti *Fail/Withdrawn*, sedangkan kelas **0** berarti *Pass/Distinction*.

Paket yang disertakan memakai model native UBJSON beserta preprocessing terpisah, tanpa pelatihan ulang. ZIP Colab terpisah dan jutaan log mentah tidak diperlukan untuk menjalankan dashboard. Hasil pengujian Linux tersedia pada [laporan validasi deployment](docs/cloud-validation.json).

## Mencoba prediksi dan simulasi

1. Buka **Prediksi risiko** dan pilih catatan uji. Seluruh 12 fitur terisi dari data aslinya.
2. Tekan **Prediksi risiko** untuk menjalankan model.
3. Ubah fitur utama atau rincian fitur, lalu kirim kembali untuk mencoba simulasi.
4. Gunakan **Kembalikan data asli** untuk memulihkan fitur dan membersihkan hasil sebelumnya.

Hasil mengacu pada **masukan terakhir yang dikirim**. Perubahan di formulir belum memengaruhi skor sebelum submit. Opsi **Belum ada asesmen** memetakan nilai ke −1, jumlah asesmen ke 0, dan rata-rata keterlambatan ke 0.

Label hasil akhir aktual tetap milik catatan asli saat simulasi. Saran tindak lanjut berasal dari aturan pendamping dan bukan penjelasan sebab dari model.

## Struktur proyek

```text
├── app.py                    # Konfigurasi dan navigasi aplikasi
├── app_pages/                # Empat halaman Streamlit
├── dashboard/                # Pembacaan data, metrik, grafik, dan inferensi
├── artifacts/current/        # Paket data dan model siap pakai
├── notebooks/                # Notebook Colab dan panduan ekspor
├── scripts/                  # Verifikasi paket dan adaptasi model Windows
├── tests/                    # Pengujian data, grafik, UI, dan prediksi
├── docs/                     # Hasil verifikasi dan gambar preview
├── requirements.txt          # Dependensi aplikasi
├── constraints-model.txt     # Versi dependensi model
└── Mulai Dashboard.cmd       # Launcher Windows
```

## Verifikasi dan pengujian

Periksa checksum paket, konsistensi data, dan seluruh prediksi reference:

```powershell
.\.venv-dashboard\Scripts\python.exe scripts/verify_bundle.py
```

Untuk menjalankan pengujian, pasang dependensi pengembangan:

```powershell
.\.venv-dashboard\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv-dashboard\Scripts\python.exe -m unittest discover -s tests -v
```

Versi dashboard ini telah melewati **46 pengujian**. Seluruh **8.149 prediksi reference** menghasilkan kelas yang sama dengan Colab, dengan selisih skor maksimum sekitar **2,98 × 10⁻⁸**.

Rincian tersedia pada [hasil verifikasi](docs/verification.md) dan [laporan validasi paket](docs/bundle-validation.json).

## Membuat ulang paket dari Colab

Gunakan [panduan notebook](notebooks/README.md) jika ingin menjalankan ulang pengolahan dan pelatihan. [Notebook sumber kelompok](https://colab.research.google.com/drive/1MDy5iXbdNHWdp5IG1_r0YfyiRhd00-5e) menjadi acuan analisis proyek.

Saat mengganti paket, gunakan data dan model dari **run yang sama**. Jangan mencampurkan tabel, skema, atau pipeline antar-run. Paket `-portable-v1` yang sudah disertakan tidak perlu diadaptasi ulang.

<details>
<summary>Adaptasi snapshot Colab untuk Windows</summary>

Untuk snapshot XGBoost 3.4.1 yang sesuai dengan format ekspor proyek, ekstrak ZIP Colab ke `artifacts/current/` dan simpan ZIP sumber pada root proyek dengan nama aslinya. Setelah dependensi terpasang, jalankan:

```powershell
.\.venv-dashboard\Scripts\python.exe scripts/prepare_windows_bundle.py
.\.venv-dashboard\Scripts\python.exe scripts/verify_bundle.py
```

Adapter ini khusus format snapshot yang telah diperiksa pada proyek, bukan konverter model umum. Setelah pipeline legacy berhasil dimuat di Windows, jalankan `scripts/prepare_cloud_bundle.py` untuk menghasilkan model native dan preprocessing portable, lalu ulangi verifikasi. Prosedur ini tidak diperlukan untuk paket portable yang sudah disertakan.

</details>

## Penyelesaian masalah

| Kendala | Langkah pemeriksaan |
| --- | --- |
| `py -3.13` tidak ditemukan | Pastikan Python 3.13 dan Python Launcher terpasang. |
| Dependensi atau versi model tidak sesuai | Jalankan pemasangan `requirements.txt` menggunakan interpreter `.venv-dashboard`. |
| Data atau model tidak ditemukan | Pastikan seluruh folder `artifacts/current/` ikut terunduh dan `manifest.json` berada langsung di dalamnya. |
| Port 8501 sedang digunakan | Gunakan dashboard yang sudah berjalan, atau hentikan server lama melalui terminalnya. |
| Grafik kosong setelah mengubah filter | Pilih kombinasi mata kuliah/periode yang tersedia, atau gunakan **Pilih semua / reset**. |

## Batas interpretasi

Dashboard merupakan demonstrasi analisis data historis untuk proyek Big Data. Skor model belum dibuktikan terkalibrasi dan simulasi perubahan fitur tidak membuktikan dampak suatu intervensi. Split Test A dilakukan per catatan, sehingga mahasiswa yang sama dapat muncul pada latihan dan uji melalui mata kuliah berbeda. Kohort juga belum membatasi seluruh mahasiswa yang masih aktif pada hari ke-90.

Kredit OULAD mengikuti satuan sumber dan tidak otomatis setara SKS Indonesia. Hasil dashboard perlu dibaca bersama konteks dataset dan tidak digunakan sebagai satu-satunya dasar keputusan akademik.
