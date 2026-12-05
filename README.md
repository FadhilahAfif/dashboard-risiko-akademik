# Dashboard risiko akademik mahasiswa

Aplikasi Streamlit lokal untuk proyek Big Data Analytics. Empat halaman menyajikan 10 grafik berbasis paket Colab dan demo prediksi XGBoost dengan preprocessing aslinya. Ringkasan memuat empat grafik yang memenuhi cakupan tren, perbandingan kategori, dan distribusi.

## Isi repositori GitHub

Repositori menyimpan source code, notebook ekspor, pengujian, konfigurasi, dokumentasi, serta **data dan model siap pakai di `artifacts/current/`**. Paket berisi 12 berkas dengan ukuran total sekitar 4,1 MB. Clone repo atau unduh ZIP repositori sudah menyertakan paket tersebut; tidak perlu mengunduh ZIP Colab atau melatih model lagi. Lingkungan Python dan berkas sementara tetap dikecualikan.

## Buka dashboard

Panduan berikut untuk Windows. Clone repo atau unduh ZIP repositori lalu ekstrak. Pasang Python 3.13, buka PowerShell pada folder proyek, dan jalankan setup satu kali:

```powershell
py -3.13 -m venv .venv-dashboard
.\.venv-dashboard\Scripts\python.exe -m pip install -r requirements.txt
```

Setelah setup selesai, klik dua kali **Mulai Dashboard.cmd**. Untuk penggunaan berikutnya cukup jalankan berkas itu. Biarkan jendela terminalnya terbuka, lalu buka [dashboard lokal](http://127.0.0.1:8501/). Tutup server dengan Ctrl+C pada terminalnya. Jika port 8501 sedang dipakai oleh dashboard yang sudah berjalan, gunakan tab tersebut atau hentikan server lama terlebih dahulu.

Pilihan lewat PowerShell, dari folder proyek:

```powershell
.\.venv-dashboard\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501
```

File utama aplikasi adalah `app.py`. Proses besar dan pelatihan tidak dijalankan ulang saat membuka aplikasi; data dibaca dari `artifacts/current/` dan dicache berdasarkan ID paket.

## Isi halaman

| Halaman | Yang dapat dilakukan |
| --- | --- |
| Ringkasan | Memeriksa tiga angka utama dan empat grafik: tren LMS mingguan, risiko per mata kuliah, histogram nilai, dan boxplot nilai menurut hasil akhir |
| Eksplorasi data | Memeriksa cakupan LMS, pembayaran biaya kuliah UCI, kategori pengaduan, serta rincian sumber, cleaning, dan 5V |
| Prediksi risiko | Memilih catatan holdout, menjalankan model, mengubah 12 fitur untuk simulasi, lalu mengembalikan data asli |
| Evaluasi model | Membandingkan tiga model pada dua skenario, memeriksa EOD dan hitungan kelompok, serta melihat importance global 10 fitur |

Filter mata kuliah dan periode hanya memengaruhi analisis OULAD. Tombol Pilih semua / reset mengembalikannya ke seluruh data. Pilihan kosong menghasilkan pesan kosong. Data UCI, helpdesk, dan evaluasi tetap memakai cakupan masing-masing. Catatan akademik adalah mahasiswa x mata kuliah x periode, bukan mahasiswa unik.

## Menggunakan prediksi

1. Buka Prediksi risiko, pilih catatan uji berdasarkan mata kuliah, periode, dan ID.
2. Tekan Prediksi risiko untuk mencoba data asli. Nilai dan kategori fitur terisi dari catatan terpilih.
3. Untuk simulasi, ubah fitur utama atau bagian Delapan fitur lainnya, lalu kirim kembali.
4. Opsi Belum ada asesmen memetakan nilai ke -1, jumlah asesmen ke 0, dan keterlambatan ke 0. Isian ketiga fitur itu diabaikan ketika opsi tersebut aktif.
5. Tombol Kembalikan data asli memulihkan seluruh fitur dan membersihkan hasil sebelumnya.

Hasil selalu menyebut masukan terakhir yang dikirim. Isian di dalam form yang belum dikirim belum memengaruhi skor. Label hasil akhir aktual tetap milik catatan asli, termasuk saat menampilkan simulasi. Skor kelas risiko belum dibuktikan terkalibrasi; kelas 1 berarti Fail/Withdrawn dan kelas 0 berarti Pass/Distinction. Saran tindak lanjut adalah aturan pendamping, bukan penjelasan sebab dari model.

## Menyiapkan lingkungan baru

Gunakan Python 3.13. Versi yang telah diuji adalah Python 3.13.14 dengan dependensi model yang sama seperti Colab. File requirements.txt memasukkan constraints-model.txt, termasuk dill yang diperlukan snapshot Colab.

Jika uv tersedia, dari folder proyek:

```powershell
uv venv --python 3.13 .venv-dashboard
uv pip install --python .venv-dashboard/Scripts/python.exe -r requirements.txt
```

Gunakan interpreter dari `.venv-dashboard` untuk menjalankan aplikasi agar versi dependensinya sesuai dengan model.

Paket aktif sudah disertakan: `manifest.json`, sembilan tabel di `data/`, dan model/skema di `models/`, langsung di dalam `artifacts/current/`. Checksum paket dipertahankan oleh aturan `.gitattributes`. Jangan mencampurkan data dari satu run dengan model run lain. Jika mengganti paket, gunakan ID bundle baru dan mulai ulang aplikasi.

### Model Colab dan Windows

Paket yang telah diuji berasal dari `dashboard_bundle_20261205T022241Z-c36dfd57.zip`. Snapshot XGBoost aslinya tidak bisa langsung dipulihkan pada Windows. Paket hasil adaptasi memiliki ID turunan berakhiran `-windows`; pipeline dipulihkan dari native Model dan diuji ulang pada seluruh 8.149 reference, tanpa pelatihan ulang.

Untuk pemakaian biasa, gunakan paket Windows yang sudah ada di repo; tidak perlu menjalankan adapter. [Notebook Colab](notebooks/README.md) diperlukan hanya jika ingin membuat paket baru. Jika mengganti paket dengan ZIP Colab asli, ekstrak ke `artifacts/current/`, simpan ZIP pada root proyek, pasang dependensi, lalu jalankan satu kali:

```powershell
.\.venv-dashboard\Scripts\python.exe scripts/prepare_windows_bundle.py
.\.venv-dashboard\Scripts\python.exe scripts/verify_bundle.py
```

Adapter ini khusus snapshot XGBoost 3.4.1 yang telah diperiksa, bukan konverter model umum. Tidak perlu menjalankannya ulang pada paket `-windows`. Semua berkas model adalah hasil notebook kelompok sendiri; aplikasi tidak menyediakan unggahan model bebas. Paket yang dibagikan telah diuji pada Windows; sistem operasi lain belum diverifikasi.

## Pemeriksaan dan pengujian

Untuk memeriksa paket serta seluruh prediksi reference:

```powershell
.\.venv-dashboard\Scripts\python.exe scripts/verify_bundle.py
```

Hasil disimpan pada `docs/bundle-validation.json`. Untuk menjalankan pengujian kode, grafik, UI, dan notebook, pasang dependensi pengembangan lalu jalankan:

```powershell
uv pip install --python .venv-dashboard/Scripts/python.exe -r requirements-dev.txt
.\.venv-dashboard\Scripts\python.exe -m unittest discover -s tests -v
```

Hasil verifikasi dan cakupan pengujian ada pada [docs/verification.md](docs/verification.md).

## Alur presentasi

Ringkasan empat grafik -> filter mata kuliah/periode -> sumber UCI dan helpdesk -> perbandingan model dan audit EOD -> prediksi data asli -> simulasi -> reset -> usulan peninjauan dosen wali.

Data OULAD, UCI, dan helpdesk berasal dari populasi berbeda. Beban studi OULAD memakai kredit sumber, bukan konversi SKS Indonesia. Model menunjukkan kinerja historis; kohort belum dirancang ulang untuk hanya mahasiswa yang masih aktif pada hari ke-90. Dashboard tidak dengan sendirinya menyelesaikan laporan jurnal, rekomendasi penelitian, atau pemeriksaan 20 referensi tugas.
