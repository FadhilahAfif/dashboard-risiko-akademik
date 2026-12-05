# Menjalankan notebook Colab untuk dashboard

Gunakan `HigherEducation_EWS_Dashboard.ipynb`. Notebook ini mandiri: tidak perlu mengunggah file Python, folder tmp, atau test dari proyek lokal. Data publik diunduh oleh notebook; akun Hadoop lokal dan folder dataset laptop tidak diperlukan.

## Langkah menjalankan

1. Buka [Google Colab](https://colab.research.google.com/).
2. Pilih File → Upload notebook / Unggah notebook, lalu pilih `HigherEducation_EWS_Dashboard.ipynb` dari folder ini.
3. Gunakan runtime Python 3 / CPU. GPU tidak diperlukan untuk konfigurasi model yang dipakai.
4. Pilih Runtime → Run all / Jalankan semua. Biarkan semua sel selesai, mulai pemasangan paket sampai unduhan terakhir. Bila pemasangan paket meminta restart, restart runtime lalu jalankan semua lagi.
5. Pastikan sel ekspor menampilkan `EKSPOR DASHBOARD LULUS PEMERIKSAAN`, jumlah reference yang diuji, kelas berbeda = 0, dan selisih maksimum skor <= 0,000001.
6. Simpan ZIP yang diunduh oleh sel terakhir: `dashboard_bundle_<waktu-id>.zip`. Jangan mengganti isinya sebelum dipakai dashboard.

Notebook ini memuat pengolahan jutaan log LMS dan pelatihan enam kombinasi model/skenario. Waktu pelaksanaan bergantung koneksi serta sumber daya Colab. Notebook tidak menampilkan angka hasil lama sebagai hasil run baru.

## Hasil yang diperlukan untuk Streamlit

ZIP dashboard berisi tepat 12 berkas:

```text
manifest.json
data/gold_students.parquet
data/weekly_activity.parquet
data/uci_students.parquet
data/helpdesk_categories.csv
data/model_metrics.csv
data/fairness_summary.csv
data/fairness_groups.csv
data/feature_importance.csv
data/prediction_reference.parquet
models/model_pipeline.joblib
models/feature_schema.json
```

Pipeline sudah mencakup preprocessing dan XGBoost Test A. Manifest menyimpan waktu ekspor, sumber, ukuran tabel, checksum, versi paket, dan hasil pemeriksaan model. Data tiga sumber tetap terpisah. Reference memakai identitas uji yang sama dengan split pelatihan dan label kelas positif Fail/Withdrawn.

Repo sudah menyertakan paket siap pakai, sehingga notebook tidak perlu dijalankan untuk membuka dashboard. Jika mengganti paket dengan hasil run baru, letakkan isi ZIP langsung di `artifacts/current/`. File `manifest.json`, folder `data/`, dan folder `models/` harus berada di dalam `current/`, tanpa satu lapisan folder bundle tambahan. Untuk hasil ekspor baru, ikuti petunjuk adaptasi Windows dan ekspor portable pada [README proyek](../README.md). Paket siap pakai di repo sudah memakai model native untuk deployment.

Grafik jurnal tetap tersimpan terpisah pada `/content/project_bigdata/grafik_jurnal_300dpi.zip`; file tersebut hanya berisi gambar, sehingga bukan pengganti ZIP dashboard. Jika diperlukan, unduh melalui panel Files Colab.

## Jika proses berhenti

- Unduhan ZIP tidak muncul: buka panel Files → `project_bigdata` → `dashboard_exports`, lalu unduh ZIP dashboard terbaru secara manual. Fungsi unduh browser mengikuti [implementasi resmi Google Colab](https://github.com/googlecolab/colabtools/blob/main/google/colab/files.py).
- Runtime terputus atau kehabisan RAM: gunakan runtime baru, tutup notebook lain yang memakai runtime tersebut, lalu jalankan semua. Jangan menggabungkan tabel dari run lama dengan model run baru.
- Sel data gagal mengakses UCI atau Hugging Face: simpan traceback dan nama sel. Tidak diperlukan token Hugging Face untuk dataset publik pada notebook sumber; peringatan tentang akses tanpa token berbeda dari kegagalan unduhan.
- Pemeriksaan ekspor gagal: jangan memakai ZIP run sebelumnya sebagai hasil run ini. Simpan traceback lengkap sel yang gagal untuk diperiksa.
- Berkas hilang setelah runtime terputus: data `/content` bersifat sementara. Jalankan ulang notebook dan unduh hasil ketika selesai.

## Perubahan terhadap notebook kelompok

Sumber: [HigherEducation EWS Clean Final](https://colab.research.google.com/drive/1MDy5iXbdNHWdp5IG1_r0YfyiRhd00-5e), snapshot modifikasi 4 Desember 2026 pukul 10:09:11 UTC. File di Drive tidak diubah.

Analisis dan enam kelompok grafik dipertahankan. Salinan ini menambahkan identitas gabungan sebelum split, preprocessing tersendiri setiap model, ekspor tren per mahasiswa-minggu, audit XGBoost dengan hitungan kelompok, dan ZIP terverifikasi. Label kredit, biaya kuliah, serta ambang EOD diperjelas. Pengurutan catatan dan versi paket dapat mengubah angka dibanding output lama; dashboard akan memakai hasil run baru yang konsisten.

## Validasi hasil ekspor

Notebook disimpan tanpa output. Jalankan seluruh sel untuk menghasilkan hasil analisis dan paket dari satu run yang konsisten. Delapan tes ekspor lokal memeriksa format, sintaks, pipeline, Parquet/CSV/ZIP, serta pelatihan tiga model pada dua skenario menggunakan data kecil.

Paket run penuh `20261205T022241Z-c36dfd57` telah diverifikasi dan diadaptasi untuk Windows tanpa pelatihan ulang. Seluruh 8.149 prediksi reference cocok kelas dengan hasil Colab. Lihat [hasil verifikasi](../docs/verification.md). Setiap run baru tetap harus lulus pemeriksaan ekspornya sendiri.
