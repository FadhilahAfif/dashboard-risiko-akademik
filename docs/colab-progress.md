# Pelaksanaan tahap Colab

Cakupan saat ini adalah menyiapkan notebook untuk dijalankan pengguna, bukan mengerjakan seluruh dashboard.

- Ruling: folder ini bukan repositori Git; gunakan folder proyek yang sudah disepakati tanpa membuat repositori/worktree atau commit baru.
- Ruling: pengguna akan menjalankan dataset penuh di Google Colab. Validasi lokal mencakup format notebook, sintaks sel, pengujian fungsi ekspor pada data kecil dengan pipeline asli, dan pembuatan ZIP contoh. Pelaksanaan penuh dan ekspor dataset asli tetap menunggu runtime Colab pengguna.
- Pre-flight: kontrak Tugas 1 dipertahankan untuk loader Tugas 2, metrik Tugas 3, dan inferensi Tugas 6; tidak ada perubahan nama artefak atau fitur.
- Pemeriksaan awal: notebook sumber lokal tersedia; runtime authoring tidak memiliki Spark atau dependensi notebook. Lingkungan lokal terpisah disiapkan hanya untuk pemeriksaan notebook dan ekspor kecil.
- RED: enam tes ekspor gagal dengan alasan notebook belum dibuat; setelah implementasi keenamnya lulus. Ditambahkan pemeriksaan sintaks/format dan eksekusi sel model pada data kecil; keseluruhan delapan tes lulus.
- Notebook siap diserahkan: `notebooks/HigherEducation_EWS_Dashboard.ipynb`, 28 sel, 13 sel kode, tanpa output lama. Sel fungsi ekspor tersemat sehingga tidak memerlukan file lokal pendamping di Colab.
- Pemeriksaan model kecil mencakup tiga model dan dua skenario serta alignment identitas holdout. Pemeriksaan ZIP kecil mencakup 12 berkas, nilai sentinel -1, indeks Parquet, checksum, dan parity model setelah reload.
- Final review: pemeriksa terpisah tidak menemukan bug penting pada urutan sel, identitas uji, kelas positif, audit dua skenario, dan struktur ZIP.
- Status Tugas 1: persiapan notebook selesai; eksekusi penuh dan paket data/model asli masih menunggu Run all di Google Colab oleh pengguna. Tugas 2-8 tidak dijalankan.

## Paket hasil pengguna diterima 5 Desember 2026

- ZIP sumber: `dashboard_bundle_20261205T022241Z-c36dfd57.zip`, 12 berkas, seluruh CRC dan SHA-256 cocok. ZIP asli tetap dipertahankan.
- Paket berisi 32.593 catatan akademik, 321.131 catatan mingguan, 4.424 catatan UCI, 5 kategori helpdesk, dan 8.149 reference holdout. Mahasiswa unik OULAD berjumlah 28.785; jumlah ini berbeda dari catatan akademik.
- Dependensi sains dipasang sesuai manifest pada `.venv-dashboard`. Lingkungan `.venv` sebelumnya tetap khusus pengujian authoring notebook, bukan pemuatan model pengguna.
- Ruling: Python Colab 3.13.16 belum tersedia pada pengelola Python lokal; memakai Python 3.13.14 dengan versi seluruh dependensi model yang sama. Kesesuaian inferensi dibuktikan pada semua 8.149 reference, bukan diasumsikan hanya karena versi minor sama.
- Kendala pertama: snapshot merujuk `dill._dill._load_type` untuk objek slice, tetapi dill belum tercatat pada manifest. Dependensi tambahan dill 0.4.1 dipasang dan dikunci pada constraints-model.txt.
- Kendala kedua: snapshot memory XGBoost dari Linux tidak dapat di-unserialize langsung pada Windows (input stream corrupted), meskipun versi XGBoost sama. Format native Model di dalam snapshot dapat dibaca dengan Booster.load_model.
- Ruling: lakukan pemulihan satu kali melalui `scripts/prepare_windows_bundle.py`, tanpa pelatihan ulang. Pipeline hasil pemulihan dimuat ulang dari disk dan diuji pada seluruh reference sebelum dijadikan model aktif. Format snapshot diperiksa secara ketat; adapter ini bukan konverter pickle umum.
- Salinan sumber hasil ekstrak disimpan pada `artifacts/colab/20261205T022241Z-c36dfd57/`. Paket aktif pada `artifacts/current/` mendapat ID turunan `20261205T022241Z-c36dfd57-windows`, metadata asal, dan checksum model baru. Data serta skema fitur tidak diubah.
- Hasil lokal: 0 klasifikasi berbeda; selisih maksimum skor 2.9802322387695312e-08, di bawah 1e-6. ROC-AUC, recall, precision, F1 dan audit EOD holdout A dihitung ulang dan cocok.
- Pemeriksaan yang bisa diulang: `.venv-dashboard\Scripts\python.exe scripts/verify_bundle.py`. Hasil lengkap tersimpan pada `docs/bundle-validation.json`.
- Status tahap Colab: paket nyata lengkap dan inferensi lokal terverifikasi. Implementasi halaman Streamlit belum dimulai.
