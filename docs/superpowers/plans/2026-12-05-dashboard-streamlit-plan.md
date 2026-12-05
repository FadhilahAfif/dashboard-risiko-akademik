# Dashboard Streamlit Risiko Akademik Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [x]`) syntax for tracking. Kerjakan langsung dalam sesi pengguna; jangan memulai implementasi hanya karena dokumen rencana ini sudah dibuat.

**Goal:** Membangun dashboard Python yang memenuhi ketentuan visualisasi proyek, menjelaskan analisis multisumber, dan menghasilkan prediksi yang konsisten dengan model Colab.

**Architecture:** Colab mengolah data dan melatih model, lalu menghasilkan satu paket data/model yang konsisten. Streamlit lokal membaca tabel hasil pengolahan, menghitung ulang metrik sesuai filter, dan menggunakan pipeline XGBoost tersimpan untuk inferensi tanpa fit ulang. Empat halaman memisahkan analisis historis, sumber tambahan, prediksi, dan evaluasi.

**Tech Stack:** Python; Streamlit; Plotly Express; pandas dan pyarrow; pipeline scikit-learn + XGBoost; joblib. Pengujian memakai unittest bawaan Python dan Streamlit AppTest. Versi runtime diselaraskan dengan metadata model saat implementasi.

**Spec:** [Rancangan dan kontrak data](../specs/2026-12-05-dashboard-streamlit-design.md). Baca kedua dokumen sebelum implementasi; keputusan terinci pada spec tidak diulang seluruhnya di setiap tugas.

## Global Constraints

- Python dan Streamlit; memakai model dari Colab; menyusun rencana dahulu.
- Empat halaman: Ringkasan, Eksplorasi data, Prediksi risiko, Evaluasi model.
- Empat grafik utama berada pada Ringkasan; kartu angka, tabel, dan formulir prediksi tidak dihitung sebagai grafik.
- Model versi pertama: pipes_a["XGBoost"], ID artefak xgboost_holdout_a.
- Batas fitur prediksi: cutoff_day=90, dengan hari prakuliah negatif tetap mengikuti notebook.
- Semua sumber memakai populasi dan label aslinya; risiko aktual, prediksi, dan simulasi dipisahkan.
- Paket pada artifacts/current/; schema_version=1; bundle_id unik untuk setiap ekspor.
- Tidak melakukan fit ulang, mengubah metode pelatihan, atau menambahkan infrastruktur di luar spec.
- Tidak menyalin angka ilustrasi 68%, placeholder grafik, atau hasil simulasi ke aplikasi final.
- Semua jalur aplikasi dihitung dari lokasi app.py, bukan bergantung pada current working directory.

## Review Focus

1. Mahasiswa yang muncul di beberapa mata kuliah: jumlah unik mingguan dihitung ulang, bukan dijumlahkan; diuji pada Tugas 3.
2. Sentinel -1, nilai asli 0, dan minggu tanpa log: nilai kosong tidak menyamar sebagai nilai nol; diuji pada Tugas 3 dan 4.
3. Paket ekspor atau model dari run berbeda: pemeriksaan bundle_id, checksum, skema, dan parity menggagalkan pemakaian yang tidak konsisten; diuji pada Tugas 1, 2, dan 6.
4. Fitur simulasi tidak lengkap, negatif yang sah, atau hasil lama terbaca sebagai hasil draf: validasi tepat dan keluaran diikat pada snapshot masukan terakhir dikirim; diuji pada Tugas 6 dan 7.
5. Filter OULAD ikut mengubah UCI/helpdesk atau angka evaluasi statis: cakupan dipisahkan dan diberi label; diuji pada Tugas 5 dan 8.

## Status akhir dan riwayat persiapan

Status akhir, 5 Desember 2026: Tugas 1–8 selesai. Empat halaman dan sepuluh grafik memakai paket asli; 37 tes lulus, seluruh 8.149 reference cocok kelas dengan selisih skor <=1e-6. Bukti dan batas pemeriksaan tercatat pada ../../verification.md serta ../../streamlit-progress.md. Catatan di bawah merekam keadaan saat persiapan, bukan keadaan aplikasi sekarang.

Pembaruan tahap pertama, 5 Desember 2026: notebook salinan dan petunjuk menjalankan tersedia di `notebooks/`. Delapan pengujian lokal persiapan ekspor lulus; pelaksanaan penuh di Colab dan paket data/model asli belum tersedia. Karena itu checkbox yang membutuhkan hasil run penuh tetap belum selesai. Lihat `../../colab-progress.md` untuk catatan pemeriksaan.

Pembaruan setelah ZIP pengguna diterima: paket nyata sudah diverifikasi, ditempatkan pada `artifacts/current/`, dan model diuji ulang pada seluruh 8.149 reference. Paket aktif adalah adaptasi Windows dengan ID `20261205T022241Z-c36dfd57-windows`; sumber asli tetap disimpan. Gunakan interpreter `.venv-dashboard\Scripts\python.exe` dan `constraints-model.txt` saat implementasi selanjutnya. Rincian adaptasi serta batas versi Python ada pada `../../colab-progress.md`; hasil pemeriksaan ada pada `../../bundle-validation.json`. Persiapan runtime pada Tugas 2 sudah dilakukan; modul pembacaan aplikasi dan halaman Streamlit belum dibuat.

Root proyek yang diusulkan:

`D:\kuliah(linux)\Afif (088)\semester 5\Praktikum Big Data\pertemuan 15\dashboard-risiko-akademik`

Asumsi yang dipakai: penggunaan awal lokal untuk presentasi; pengguna belum meminta deployment daring. Awali implementasi dengan memastikan lokasi ini tetap diinginkan dan memeriksa AGENTS.md yang berlaku; gunakan lokasi lain jika pengguna memberi instruksi baru. Tidak perlu menanyakan kembali pilihan Streamlit atau kebutuhan model.

## Hasil akhir dan peta berkas

```text
dashboard-risiko-akademik/
  app.py                         entrypoint, konfigurasi halaman, navigasi
  app_pages/
    ringkasan.py                 angka utama dan G1-G4
    eksplorasi.py                sumber tambahan dan G5-G7
    prediksi.py                  form 12 fitur dan hasil inferensi
    evaluasi.py                  metrik dan G8-G10
  dashboard/
    __init__.py
    data.py                      manifest, skema, pemuatan dan validasi artefak
    metrics.py                   filter, agregasi, dan aturan nilai kosong
    charts.py                    pembentukan grafik, label, satuan, warna
    prediction.py                pemuatan pipeline, validasi fitur, inferensi
  notebooks/
    HigherEducation_EWS_Dashboard.ipynb   salinan notebook dan blok ekspor
    README.md                    urutan menjalankan Colab dan mengambil paket
  artifacts/current/
    manifest.json
    data/                        sembilan tabel sesuai kontrak spec
    models/                      pipeline dan feature_schema.json
  tests/
    test_bundle.py
    test_metrics.py
    test_charts.py
    test_prediction.py
    test_pages.py
    test_model_parity.py
  requirements.txt               versi aplikasi yang telah diuji
  constraints-model.txt          versi dependensi pemuatan model
  .gitignore                     .venv, cache, artefak besar hasil ekspor
  README.md                      setup lokal, cara memakai, batas interpretasi
  docs/superpowers/specs/2026-12-05-dashboard-streamlit-design.md
  docs/superpowers/plans/2026-12-05-dashboard-streamlit-plan.md
```

Sembilan tabel berarti gold_students, weekly_activity, uci_students, helpdesk_categories, model_metrics, fairness_summary, fairness_groups, feature_importance, dan prediction_reference. Paket lengkap berisi 12 berkas termasuk dua artefak model/skema dan manifest. Jangan memecah modul lebih jauh sebelum ada kebutuhan nyata.

## Urutan dan dependensi

Tugas 1 -> Tugas 2 -> Tugas 3 -> Tugas 4 -> Tugas 5 -> Tugas 6 -> Tugas 7 -> Tugas 8.

Tugas 1 adalah prasyarat hasil akhir: tanpa pipeline dan data ekspor, aplikasi tidak boleh dinyatakan berfungsi. Fixture kecil buatan untuk unit test boleh dibuat, tetapi tidak menjadi isi dashboard final. Tidak perlu mengunduh ulang jutaan log di laptop jika paket Colab sudah tersedia.

### Tugas 1: Hasilkan paket ekspor dari satu run Colab

**Files:** Create `notebooks/HigherEducation_EWS_Dashboard.ipynb`, `notebooks/README.md`, serta `artifacts/current/` sesuai kontrak spec. Tidak mengedit notebook bersama di Google Drive.

**Interfaces:** Consumes variabel notebook `df_gold`, `df_vle_clean`, `df_info_clean`, `df_uci`, `df_hd_clean`, `res_a`, `res_b`, `pipes_a`, `pipes_b`, `X_te_a`, `y_te_a`, `sens_cols`, dan `cat_col`. Produces 12 berkas paket dengan kolom persis seperti spec. Skor reference berasal dari pipeline yang disimpan; kelas positif ditentukan melalui classes_, bukan asumsi urutan yang tidak diperiksa.

- [x] Simpan salinan notebook sumber dan catat URL serta waktu modifikasinya pada README notebook.
- [x] Tambahkan id_student dan record_key ke tabel model sebelum split. Ambil seluruh data model dan identitas dari satu materialisasi df_gold; pertahankan indeks untuk split fitur, target, identitas, dan atribut audit. Identitas tidak masuk num_cols atau cat_cols.
- [x] Tambahkan pemeriksaan ekspor yang gagal jika kunci ganda, identitas reference tidak cocok, fitur tidak sesuai, atau pasangan model-skenario tidak lengkap. Jumlah baris paket dihitung dari run yang sama.
- [x] Bentuk weekly_activity pada granularitas mahasiswa-mata kuliah-periode-minggu dari log bersih minggu 0-16. Tambahkan final_result dari join tiga kunci. Jangan mengekspor weekly_trend_pdf yang sudah kehilangan rincian filter sebagai satu-satunya sumber tren.
- [x] Simpan gold, UCI, seluruh kategori helpdesk, serta tabel performa. Normalisasi nama kolom CSV dan scenario_id sesuai spec; data UCI mempertahankan kolom sumber aslinya.
- [x] Hitung ulang audit khusus XGBoost untuk Test A dan Test B, menggunakan pipeline dan set uji masing-masing. Simpan hitungan sampel, positif, true positive dan kelayakan tiap kelompok. Jika kelompok layak kurang dari dua, simpan eod tidak tersedia.
- [x] Simpan pipeline pipes_a["XGBoost"], skema 12 fitur, seluruh feature importance, dan reference holdout beserta y_pred dan risk_score tanpa membulatkan skor untuk penyimpanan.
- [x] Catat versi Python dan dependensi relevan pemuatan pipeline; catat statistik cleaning dan 5V. Tulis manifest terakhir setelah checksum SHA-256 semua artefak selesai dihitung. Gunakan bundle_id baru setiap ekspor.
- [x] Muat ulang pipeline hasil ekspor di Colab. Periksa kelas reference persis sama dan selisih absolut skor maksimum <=1e-6. Periksa record_key reference adalah subset unik gold dan labelnya cocok.
- [x] Jalankan semua pemeriksaan ekspor sebelum membungkus paket. Unduh paket dari runtime Colab lalu letakkan di artifacts/current/; jangan menganggap gambar/ZIP yang tersimpan di notebook berisi model dan data runtime.

**Verifikasi:** notebook berjalan dari atas ke bawah tanpa error; manifest menyatakan schema_version=1; ada 6 baris metrik, 8 baris ringkasan fairness untuk dua skenario x empat atribut, dan reference lengkap holdout A. Laporan ekspor menunjukkan jumlah kunci ganda 0, identitas tidak cocok 0, kelas tidak cocok 0, skor maksimum berbeda <=1e-6. Bila hasil run berbeda dari output tersimpan lama, gunakan hasil run baru yang konsisten dan catat perubahan.

**Checkpoint:** paket tersedia dan siap dibaca aplikasi. Pengolahan dan inferensi model belum dipindahkan ke Streamlit.

### Tugas 2: Siapkan runtime dan pembacaan paket

**Files:** Create `requirements.txt`, `constraints-model.txt`, `.gitignore`, `dashboard/__init__.py`, `dashboard/data.py`, `tests/test_bundle.py`.

**Interfaces:**

- `BundleError(ValueError)` untuk kegagalan paket yang dapat dijelaskan ke pengguna.
- `read_manifest(bundle_dir: Path) -> dict`: membaca manifest, memeriksa schema_version=1 serta model_id dan bundle_id.
- `load_table(bundle_dir: Path, table_name: str, bundle_id: str) -> pd.DataFrame`: table_name berasal dari daftar sembilan tabel kontrak, bukan path bebas dari pengguna.
- `load_feature_schema(bundle_dir: Path, bundle_id: str) -> dict`: membaca skema 12 fitur.
- `verify_artifact(bundle_dir: Path, relative_path: str, expected_sha256: str) -> Path`: path harus tetap di dalam bundle_dir, berkas ada, dan checksum benar.

- [x] Tulis test_bundle dengan fixture paket kecil: manifest versi tidak didukung, kolom wajib hilang, record_key ganda, checksum berbeda, berkas hilang, serta path di luar bundle_dir harus ditolak melalui BundleError. Pembacaan tabel valid harus mempertahankan nilai sentinel dan tipe kunci.
- [x] Jalankan `python -m unittest discover -s tests -p test_bundle.py -v`; pastikan kegagalan awal berasal dari perilaku yang belum diimplementasikan.
- [x] Buat lingkungan Python yang sesuai metadata pelatihan. Kunci versi dependensi pemuatan model pada constraints-model.txt; tambahkan hanya dependensi aplikasi dalam spec. Catat versi yang benar-benar berhasil diuji pada Windows.
- [x] Implementasikan fungsi data dan validasi per artefak. Gunakan cache data dengan bundle_id sebagai pembeda; pemanggil membaca manifest aktif sebelum meminta tabel. Jangan mengubah data tercache ketika melakukan filter.
- [x] Jalankan ulang test_bundle sampai lulus dan lakukan pembacaan paket asli. Berkas yang tidak diperlukan halaman tertentu tidak dimuat hanya untuk memaksa semua dependensi tersedia.

**Verifikasi:** semua unit test paket lulus. Gold asli memenuhi kunci unik dan jumlah manifest; dependensi aplikasi terpasang pada interpreter yang akan menjalankan Streamlit. Tidak ada fallback ke data contoh ketika paket tidak tersedia.

### Tugas 3: Implementasikan metrik yang benar saat difilter

**Files:** Create `dashboard/metrics.py`, `tests/test_metrics.py`.

**Interfaces:**

- `filter_oulad(frame: pd.DataFrame, modules: list[str], periods: list[str]) -> pd.DataFrame`: daftar kosong berarti pilihan kosong; UI Semua memetakannya ke seluruh nilai yang tersedia.
- `overview_metrics(gold: pd.DataFrame) -> dict`: academic_records, unique_students, risk_count, risk_rate, lms_coverage, missing_score_count. Persentase bernilai 0-100; rate untuk penyebut kosong bernilai None.
- `risk_by_module(gold: pd.DataFrame) -> pd.DataFrame`: code_module, n_records, n_at_risk, pct_at_risk.
- `weekly_trend(weekly: pd.DataFrame) -> pd.DataFrame`: week, final_result, total_clicks, active_students, clicks_per_active_student. Hasil berisi minggu 0-16 untuk status yang ada, dengan nilai tidak tersedia pada gap.
- `valid_assessment_scores(gold: pd.DataFrame) -> pd.DataFrame`: hanya mid_avg_score >=0 dan <=100.
- `coverage_by_module(gold: pd.DataFrame) -> pd.DataFrame`: code_module, n_records, n_with_lms, pct_has_lms.
- `uci_payment_composition(uci: pd.DataFrame) -> pd.DataFrame`: payment_status, target, count, pct_within_payment; kategori yang tidak teramati pada grup yang ada memiliki count=0.

- [x] Tulis test risiko berbobot: satu catatan berisiko pada modul A dan sembilan tidak berisiko pada B menghasilkan risk_rate=10.0, bukan 50.0. Penyebut kosong menghasilkan None.
- [x] Tulis test mahasiswa bertumpang tindih: satu id_student pada dua modul dalam minggu dan status yang sama dengan klik 10 dan 20 menghasilkan total_clicks=30, active_students=1, clicks_per_active_student=30.0.
- [x] Tulis test nilai [-1,0,80]: catatan valid berjumlah 2 dan mean nilai valid 40; sentinel tetap ada di input asli. Tulis test minggu yang hilang menjadi gap, bukan nol.
- [x] Tulis test filter gabungan modul/periode, daftar kosong, filter tidak memutasi input, dan komposisi pembayaran yang menjumlah 100% dalam tiap grup tersedia.
- [x] Jalankan `python -m unittest discover -s tests -p test_metrics.py -v`; lalu implementasikan fungsi dan jalankan ulang sampai lulus.
- [x] Cocokkan hasil tanpa filter dengan agregasi notebook pada paket asli. Referensi historis: 32.593 catatan dan 17.208 at_risk; angka ini hanya pemeriksaan terhadap versi lama, bukan konstanta aplikasi. Jika bundle baru berubah, cocokkan dengan hasil run bundle tersebut.

**Checkpoint:** metrik bisa dipakai seluruh halaman tanpa menghitung ulang rumus secara berbeda pada UI.

### Tugas 4: Bangun Ringkasan dengan empat grafik utama

**Files:** Create `app.py`, `app_pages/ringkasan.py`, `dashboard/charts.py`, `tests/test_charts.py`, dan awal `tests/test_pages.py`.

**Interfaces:** `charts.py` menghasilkan `plotly.graph_objects.Figure` melalui `weekly_activity_chart(trend)`, `risk_chart(risk)`, `score_histogram(scores)`, dan `score_boxplot(scores)`. Fungsi grafik menerima hasil metrik/data yang sudah difilter; tidak membaca artefak sendiri. `ringkasan.py` memakai antarmuka Tugas 2 dan 3. `app.py` menentukan APP_ROOT, BUNDLE_DIR, konfigurasi halaman dan navigasi.

- [x] Tulis test_charts untuk empat figure: judul/satuan benar, rentang histogram 0-100 dengan bin tetap 5, urutan status Distinction/Pass/Fail/Withdrawn konsisten, dan gap tren tidak dihubungkan. Tulis AppTest awal untuk halaman tanpa exception dengan paket fixture lengkap.
- [x] Jalankan test_charts dan test_pages untuk mendapatkan kegagalan awal yang sesuai sebelum mengisi UI.
- [x] Bangun Ringkasan dengan tiga angka utama dan G1-G4 persis pada spec. Gunakan layout dua grafik per baris pada laptop dan reflow satu kolom bila sempit; semua empat grafik berada pada halaman yang sama.
- [x] Tambahkan filter modul/periode, opsi Semua dan reset, simpan pilihan dalam state. Gunakan filter yang sama untuk gold dan weekly. Rincian nilai kosong dan jumlah catatan harus mengikuti pilihan aktif.
- [x] Tambahkan konteks sumber/periode, label batas hari ke-90 pada tren, dan ringkasan temuan berdasarkan filter. Jangan menambahkan klaim sebab-akibat atau skor ilustrasi.
- [x] Tambahkan pesan kosong ketika pilihan tidak memiliki catatan atau nilai valid; angka tidak tersedia ditampilkan sebagai tanda kosong, bukan pembagian nol.
- [x] Jalankan ulang pengujian. Buka aplikasi lokal dan lihat keempat grafik nyata, termasuk setelah filter dan reset.

**Verifikasi:** hitungan kartu dan grafik cocok dengan hasil Tugas 3, terdapat 4 grafik yang terbaca pada Ringkasan, histogram/boxplot tidak memuat -1, dan filter kosong tidak memunculkan exception. Lulus tes struktur figure belum membuktikan tampilan; pemeriksaan browser tetap diperlukan.

### Tugas 5: Tambahkan eksplorasi multisumber dan evaluasi

**Files:** Create `app_pages/eksplorasi.py`, `app_pages/evaluasi.py`; modify `app.py`, `dashboard/charts.py`, `tests/test_charts.py`, `tests/test_pages.py`.

**Interfaces:** tambahkan fungsi figure `coverage_chart(coverage)`, `payment_chart(composition)`, `complaints_chart(categories)`, `model_comparison_chart(metrics, metric: str)`, `fairness_chart(summary)`, dan `importance_chart(importance)`. metric hanya `roc_auc` atau `recall`. Kolom masukan mengikuti spec; importance disaring model_id=xgboost_holdout_a.

- [x] Tulis test sumber: perubahan pilihan OULAD tidak mengubah jumlah UCI/helpdesk. Tulis test evaluasi: data kedua skenario tetap lengkap meskipun filter analisis berubah; EOD yang tidak tersedia tidak menjadi nol; nilai tepat 0,05 berstatus perlu ditinjau.
- [x] Jalankan pengujian terkait untuk memastikan perilaku yang ditambahkan belum tersedia.
- [x] Implementasikan pilihan sumber lokal Eksplorasi dan G5-G7, beserta tabel hitungan pembayaran, jumlah pengaduan, rincian cleaning, 5V, serta tautan sumber. Hitungan kategori helpdesk mencakup semua kategori.
- [x] Implementasikan Evaluasi dengan G8-G10, tabel 6 baris performa, pilihan metrik ROC-AUC/Recall, dan rincian kelompok fairness beserta hitungannya. Bandingkan Test A/B bersamaan pada grafik; jangan menyatakan model terbaik tunggal jika metrik berbeda.
- [x] Jelaskan cakupan evaluasi yang tetap, arti EOD dan batas 0,05, kelompok tidak layak, serta feature importance yang bersifat global. Jangan menghitung ulang audit berdasarkan filter yang tidak memiliki sampel uji terhubung.
- [x] Hubungkan tiga halaman yang sudah ada ke navigasi entrypoint dan jalankan ulang tes serta cek browser.

**Verifikasi:** G5-G10 memakai artefak yang tepat, tabel model memiliki enam pasangan unik, grafik EOD menggunakan XGBoost yang tepat per skenario, dan perubahan filter OULAD tidak mengubah sumber lain atau snapshot evaluasi.

### Tugas 6: Muat model dan pastikan parity inferensi

**Files:** Create `dashboard/prediction.py`, `tests/test_prediction.py`, `tests/test_model_parity.py`; modify `constraints-model.txt` bila hasil pemeriksaan lingkungan mengharuskan.

**Interfaces:**

- `PredictionInputError(ValueError)` untuk kesalahan fitur yang dapat dijelaskan pada form.
- `load_model(bundle_dir: Path, bundle_id: str) -> Pipeline`: cache resource, validasi checksum dan versi; tidak memanggil fit.
- `validate_features(values: dict, schema: dict) -> pd.DataFrame`: menghasilkan satu baris dalam feature_order setelah validasi tipe, kategori, nilai berhingga, sentinel, dan konsistensi lintas fitur.
- `predict_student(model: Pipeline, features: pd.DataFrame) -> dict`: risk_score float 0-1 dan predicted_class int dari model.predict; cari indeks kelas 1 melalui model.classes_. Jangan menentukan label dari skor yang sudah dibulatkan.
- `check_prediction_parity(model: Pipeline, reference: pd.DataFrame, schema: dict) -> dict`: n_checked, n_class_mismatches, max_abs_score_error; reference diprediksi ulang sebagai batch fitur asli, tanpa mengubah sentinel.

- [x] Tulis test validasi: input kurang satu fitur, NaN/inf, kategori tidak dikenal, hitungan pecahan/negatif, nilai di luar 0-100 tanpa sentinel sah, dan kombinasi asesmen atau LMS tidak konsisten harus ditolak. Metadata yang mendefinisikan kelas atau fitur salah juga ditolak.
- [x] Tulis test negatif yang sah: date_registration dan mid_avg_submit_delay negatif diterima; mid_avg_score=-1 dengan jumlah asesmen 0 diterima. Uji mid_active_days=100 tetap diterima bila cutoff=90 dan min_vle_day=-25 dengan fitur lain konsisten; nilai melebihi 116 ditolak pada kondisi kalender tersebut.
- [x] Gunakan stub model dalam unit test untuk memastikan pemetaan kelas positif tidak bergantung indeks kolom 1 dan tidak pernah fit ulang. Predicted_class harus memakai keluaran predict.
- [x] Tulis test hilangnya berkas model dan versi tidak cocok: inferensi gagal jelas tanpa menghasilkan skor contoh. Grafik yang tidak membutuhkan model tetap dapat dibuka.
- [x] Jalankan test_prediction, implementasikan fungsi minimal, lalu jalankan ulang sampai lulus.
- [x] Jalankan test_model_parity pada seluruh reference dari paket asli: n_class_mismatches=0 dan max_abs_score_error<=1e-6. Jika paket belum tersedia, uji integrasi ini harus jelas berstatus belum dijalankan; jangan melaporkannya lulus karena di-skip.

**Verifikasi:** paket model berhasil dimuat pada Windows dengan versi yang cocok dan seluruh reference lulus parity. Jika tidak cocok, perbaiki lingkungan atau ekspor ulang paket; jangan melonggarkan pemeriksaan agar tampak lulus.

### Tugas 7: Sambungkan halaman prediksi dan simulasi

**Files:** Create `app_pages/prediksi.py`; modify `app.py`, `tests/test_pages.py`.

**Interfaces:** consumes prediction_reference untuk selector, feature_schema, load_model, validate_features dan predict_student. State menyimpan record_key, nilai asli, serta snapshot 12 fitur dan hasil submit terakhir. Draf form baru dikirim pada submit. Tidak menyimpan perubahan ke dataset asli.

- [x] Tulis AppTest alur memilih satu record reference -> form terisi 12 fitur -> submit -> kelas/skor cocok reference. Tulis test edit salah satu fitur rincian agar benar-benar ikut inferensi, bukan diabaikan.
- [x] Tulis test pergantian record dan reset yang mengembalikan seluruh 12 fitur serta membersihkan hasil lama. Tulis test bahwa hasil dan ringkasan fitur berasal dari snapshot submit terakhir, bukan draf atau record lain. Jangan menuntut perubahan UI saat draf st.form belum dikirim, karena perubahan tersebut belum sampai ke Python.
- [x] Implementasikan form menggunakan schema dan kategori asli encoder. Sediakan kontrol tanpa asesmen yang memetakan sentinel -1 dan jumlah asesmen 0 dengan jelas; jangan memaksa pengguna mengartikan -1 sebagai nilai ujian negatif.
- [x] Tambahkan pilihan catatan holdout, penyuntingan empat fitur utama dan delapan rincian, tombol prediksi, serta tombol reset data asli. Semua perubahan form dikirim bersamaan saat submit; hasil menyebut masukan terakhir yang diproses sehingga tidak seolah mengikuti draf yang belum dikirim.
- [x] Tampilkan skor model, klasifikasi, identitas catatan, label asli hanya sebagai pembanding, dan penanda simulasi bila fitur berbeda. Sertakan saran pendamping sesuai aturan spec.
- [x] Ketika model hilang atau validasi gagal, tampilkan pesan yang menjelaskan langkah perbaikan, jangan tampilkan hasil lama sebagai prediksi baru. Halaman analisis tetap tersedia.
- [x] Jalankan ulang test_pages dan test_model_parity, lalu lakukan satu demonstrasi browser dengan catatan asli, edit simulasi, dan reset.

**Verifikasi:** keempat halaman dapat dibuka; prediksi berasal dari pipeline asli; fitur tersembunyi tidak memakai default sembarang; prediksi berbeda dari label aktual dan saran aturan; dataset sumber tidak berubah.

### Tugas 8: Verifikasi akhir dan siapkan serah terima praktikum

**Files:** Create `README.md`, `docs/verification.md`; finalize `requirements.txt`, `notebooks/README.md`. Tidak menulis ulang atau memodifikasi dokumen PDF tugas.

- [x] Jalankan `python -m unittest discover -s tests -v` pada lingkungan final dengan paket asli. Catat hasil unit test, UI test, dan parity secara terpisah, termasuk jumlah reference yang diperiksa.
- [x] Jalankan aplikasi dari root proyek dengan `python -m streamlit run app.py`. Periksa membuka app.py lewat working directory lain tetap menemukan artefak dengan benar.
- [x] Periksa keempat halaman pada lebar laptop sekitar 1366px dan lebar sempit sekitar 390px: judul, legend, tooltip, tabel, dan form tidak terpotong. Catat pengamatan browser, bukan hanya keberhasilan tes struktur.
- [x] Periksa empat grafik Ringkasan tanpa filter, satu mata kuliah/periode, beberapa mata kuliah, dan pilihan kosong. Periksa pembilang/penyebut serta jumlah nilai kosong, lalu reset.
- [x] Periksa sumber UCI/helpdesk dan evaluasi tetap pada cakupannya setelah filter OULAD berubah. Periksa skenario audit, arti kelas, batas hari ke-90, serta label kredit dan pembayaran sesuai sumber.
- [x] Uji data/model tidak tersedia dan paket baru dengan bundle_id baru. Aplikasi harus memberi pesan yang tepat dan cache tidak mempertahankan data/model paket sebelumnya.
- [x] Ukur waktu buka hangat dan satu prediksi pada laptop; bandingkan dengan sasaran 2 detik dan 1 detik. Jika belum tercapai, cari pemuatan/komputasi berulang yang nyata sebelum menambah infrastruktur. Catat waktu awal terpisah dari waktu hangat.
- [x] Tulis README berisi prasyarat interpreter, setup lingkungan, pemasangan requirements/constraints, penempatan paket, perintah menjalankan, arti halaman, dan penyelesaian masalah model/versi. Tulis juga cara mereproduksi ekspor bila runtime Colab sudah habis.
- [x] Siapkan urutan demo: Ringkasan empat grafik -> filter -> sumber tambahan -> evaluasi dua skenario -> prediksi record asli -> simulasi -> reset -> rekomendasi. Pastikan source code dan petunjuk reproduksi siap dikumpulkan sesuai instruksi praktikum.
- [x] Tandai checkbox selesai hanya berdasarkan hasil yang benar-benar dijalankan. Catat keterbatasan dataset historis dan kohort pada README dan rincian sumber, bukan klaim sistem siap dipakai untuk keputusan kampus nyata.

**Definition of done:** seluruh kriteria penerimaan spec terpenuhi dengan paket asli, seluruh pengujian yang diwajibkan lulus tanpa skip yang menyamarkan prasyarat, dan urutan demo dapat diulang. Hosting daring, laporan jurnal lengkap, dan validasi 20 referensi tidak termasuk hasil akhir pekerjaan dashboard.

## Bukti minimum sebelum menyatakan selesai

| Pemeriksaan | Bukti yang harus dicatat |
| --- | --- |
| Paket sumber | bundle_id, waktu ekspor, checksum, jumlah tiap tabel |
| Ketepatan angka | Kecocokan tanpa filter dan sampel filter dengan hasil agregasi sumber |
| Ketentuan grafik | G1-G4 lengkap, terisi, dan terbaca di satu halaman |
| Prediksi | Seluruh reference cocok kelas dan toleransi skor 1e-6 |
| Keadilan | Skenario/model sesuai; EOD dan sampel kelompok dapat ditelusuri |
| Interaksi | Filter, navigasi, reset, submit, dan keadaan kosong bekerja |
| Reproduksi | Setup lokal dan ekspor ulang dijelaskan serta dicoba |

## Catatan serah terima

Implementasi selesai dengan data/model Colab asli. Jalankan Mulai Dashboard.cmd dari root proyek; petunjuk reproduksi tersedia pada README.md. Paket Windows teradaptasi dipakai tanpa melatih ulang model.

Review implementasi independen selesai dan semua temuan ditangani. Penyimpangan kecil dari peta awal: dashboard/ui.py menampung kontrol bersama; parity digabung pada test_prediction.py; AppTest memakai paket asli. Folder bukan repositori Git sehingga tidak dibuat worktree atau commit. Rincian bukti terdapat pada ledger pelaksanaan.
