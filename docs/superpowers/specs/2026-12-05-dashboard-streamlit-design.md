# Rancangan dashboard Streamlit risiko akademik mahasiswa

Tanggal: 5 Desember 2026. Status: implementasi lokal selesai dan diverifikasi dengan paket asli; bukti pada ../../verification.md.

Dashboard menjelaskan hasil proyek Sistem Peringatan Dini Risiko Akademik Mahasiswa dan mendemonstrasikan model yang sudah dilatih di Colab. Pengguna utamanya adalah kelompok penyusun proyek dan dosen saat presentasi. Keberhasilannya ditandai oleh grafik yang menjawab pertanyaan analisis, prediksi yang sama dengan Colab, dan aplikasi yang dapat dijalankan ulang dari petunjuk yang disertakan.

## Keputusan dan batas pekerjaan

Keputusan pengguna: Python dan Streamlit; memakai model dari Colab; menyusun rencana dahulu. Empat halaman yang digunakan: Ringkasan, Eksplorasi data, Prediksi risiko, dan Evaluasi model. Empat grafik utama berada pada Ringkasan.

Keputusan teknis dalam rencana ini: mulai dengan aplikasi lokal di Windows; gunakan Plotly untuk grafik; baca berkas hasil ekspor dari disk; gunakan XGBoost dari Test A untuk prediksi; gunakan bahasa Indonesia. Pilihan ini dapat direvisi sebelum implementasi. Hosting daring merupakan pekerjaan lanjutan, bukan syarat versi pertama.

Versi pertama tidak menambahkan login, database, API terpisah, unggah model, pelatihan ulang dari dashboard, prediksi batch melalui unggahan, pengiriman notifikasi, atau SHAP. Pengolahan besar tetap di Colab. Tidak mengubah metode pelatihan atau memperkenalkan model baru hanya untuk membangun dashboard.

## Sumber dan ketentuan proyek

- PDF tugas: `D:\kuliah(linux)\Afif (088)\semester 5\Big Data\pertemuan 15\15. Project.pdf`.
- [Notebook sumber HigherEducation EWS](https://colab.research.google.com/drive/1MDy5iXbdNHWdp5IG1_r0YfyiRhd00-5e). Versi yang diperiksa: modifikasi 4 Desember 2026 pukul 10:09:11 UTC; 17 sel. Periksa kembali sebelum mengekspor jika notebook berubah.
- Sketsa terdahulu hanya acuan navigasi. Grafik ilustrasi dan angka prediksi 68% tidak menjadi data atau logika aplikasi.

Ketentuan dashboard: minimal 4 grafik yang menunjukkan tren, perbandingan kategori, dan distribusi. Kartu angka, tabel, dan formulir prediksi tidak dihitung sebagai grafik. Semua grafik final menggunakan data hasil pengolahan, memiliki label dan satuan yang terbaca.

Ketentuan proyek di luar implementasi dashboard tetap berlaku: tahapan pengumpulan sampai rekomendasi, karakteristik 5V minimal 2 sumber, laporan format jurnal maksimal 12 halaman termasuk pustaka, minimal 20 referensi jurnal/buku 2021-2026, presentasi pertemuan 15, pengumpulan PDF pertemuan 16, serta source code untuk UAS praktikum. Dashboard mendukung bagian visualisasi dan rekomendasi; tidak otomatis menyelesaikan laporan dan pemeriksaan referensi.

## Pilihan pendekatan

| Pendekatan | Kesesuaian dan konsekuensi | Keputusan |
| --- | --- | --- |
| Streamlit dengan model dan berkas lokal | Mendukung alur analisis serta demo prediksi dalam satu aplikasi Python | Dipilih pengguna |
| Dash | Alternatif Python dengan pengaturan interaksi melalui callback; tidak diperlukan untuk cakupan yang disepakati | Tidak dipilih |

Alur sistem: notebook Colab -> paket data dan model -> validasi lokal -> aplikasi Streamlit -> grafik atau inferensi. Aplikasi tidak membaca jutaan log mentah untuk setiap interaksi.

## Halaman dan grafik

### Ringkasan

Tujuan: menjelaskan besarnya risiko historis, variasi antarmata kuliah, aktivitas belajar, dan sebaran nilai. Tampilan awal memakai seluruh mata kuliah dan seluruh periode OULAD. Filter mata kuliah dan periode berada di sidebar dan berlaku pada seluruh komponen OULAD di halaman ini.

Tiga angka utama: jumlah catatan akademik; persentase hasil akhir berisiko beserta jumlahnya; persentase catatan dengan aktivitas LMS sampai hari ke-90. Label catatan akademik berarti mahasiswa x mata kuliah x periode, bukan mahasiswa unik. Jumlah mahasiswa unik tersedia pada rincian sumber. Volume log mentah tidak dijadikan angka yang seolah mengikuti filter jika belum dihitung pada cakupan tersebut.

| ID | Grafik | Sumbu dan kelompok | Pertanyaan |
| --- | --- | --- | --- |
| G1 | Garis tren aktivitas LMS mingguan | X minggu 0-16; Y total klik / mahasiswa aktif unik pada minggu dan status tersebut; garis menurut final_result | Bagaimana pola aktivitas menurut hasil akhir studi? |
| G2 | Batang risiko aktual per mata kuliah | X kode mata kuliah; Y persentase at_risk=1 dari semua catatan mata kuliah pada filter; tooltip pembilang dan penyebut | Di mana proporsi risiko lebih besar? |
| G3 | Histogram nilai asesmen sampai hari ke-90 | X mid_avg_score 0-100; Y jumlah catatan bernilai valid; 20 bin dengan lebar tetap 5 | Bagaimana bentuk distribusi nilai? |
| G4 | Boxplot nilai menurut status akhir | X Distinction, Pass, Fail, Withdrawn; Y mid_avg_score valid 0-100 | Bagaimana median, variasi, dan pencilan berbeda antarkelompok? |

G1 dapat memuat minggu setelah hari ke-90 sebagai analisis deskriptif. Tandai awal minggu indeks 13 sebagai hari 91, yaitu setelah batas masukan model. Jangan mengartikan seluruh seri minggu 0-16 sebagai fitur prediksi. Jangan memberi label minggu ke-4 sebagai titik kritis yang sudah terbukti tanpa analisis pendukung.

Untuk G3 dan G4, keluarkan sentinel -1 dari distribusi, tampilkan jumlah catatan tanpa nilai secara terpisah, dan pertahankan nilai 0 sebagai nilai valid. Semua grafik menampilkan keadaan kosong yang wajar setelah filter.

Sediakan ringkasan temuan pendek yang dihitung dari pilihan aktif: misalnya proporsi risiko tertinggi beserta jumlah catatannya. Usulan tindak lanjut ditulis sebagai hal yang perlu ditinjau, bukan bukti bahwa suatu faktor menyebabkan kegagalan studi.

### Eksplorasi data

Tujuan: menunjukkan dukungan beberapa sumber dan kualitas data. Gunakan pilihan sumber lokal halaman, dengan tampilan berikut.

| Sumber | Tampilan | Cakupan filter |
| --- | --- | --- |
| OULAD | G5 batang cakupan LMS per mata kuliah, jumlah nilai tidak tersedia, rincian catatan terpilih | Mata kuliah dan periode OULAD |
| UCI | G6 batang bertumpuk 100% status studi menurut status pembayaran; tabel jumlah tiap kategori | Seluruh dataset UCI; tidak mengikuti filter OULAD |
| Helpdesk | G7 batang horizontal jumlah pengaduan menurut kategori, semua kategori berurutan jumlah menurun | Split train helpdesk yang dipakai notebook; tidak mengikuti filter OULAD |

Sumber tidak digabungkan sebagai identitas mahasiswa yang sama. Sebut pembayaran sebagai biaya kuliah pada dataset UCI, bukan transaksi UKT asli kampus pengguna. Beban studi OULAD disebut kredit OULAD, tanpa mengklaim setara dengan SKS Indonesia. ID yang dipakai adalah id_student asli; NIM dan payment_reg_id buatan notebook tidak diperlakukan sebagai identitas kampus nyata.

Rincian sumber menampilkan waktu ekspor, jumlah baris, proses cleaning singkat, definisi 5V dari notebook, dan tautan dataset/notebook. Sampel JSON 200.000 baris adalah turunan log OULAD, bukan sumber mahasiswa baru dan tidak ditambahkan ke jumlah mahasiswa atau log unik.

### Prediksi risiko

Model versi pertama: `pipes_a["XGBoost"]`, ID artefak `xgboost_holdout_a`. Ini pilihan untuk kesesuaian dengan audit pada notebook yang diperiksa, bukan klaim unggul pada semua skenario. Simpan pipeline yang mencakup preprocessing dan classifier; aplikasi hanya melakukan transformasi dan prediksi, tanpa fit ulang.

Alur pengguna:

1. Pilih catatan pada holdout Test A dengan identitas gabungan mata kuliah, periode, dan id_student. Selector memakai sampel uji yang ikut diekspor, terpisah dari filter analisis.
2. Dua belas fitur terisi dari catatan tersebut. Empat isian umum ditampilkan dahulu: mata kuliah, rata-rata nilai, total klik, dan hari aktif. Delapan lainnya tetap dapat disunting dalam bagian rincian.
3. Tekan Prediksi risiko. Tampilkan skor kelas 1 dari pipeline dan klasifikasi asli pipeline. Arti kelas 1 adalah Fail atau Withdrawn; kelas 0 adalah Pass atau Distinction. Hindari label pasti aman dan jangan menyebut skor sebagai probabilitas yang telah dikalibrasi.
4. Untuk catatan asli, tampilkan hasil akhir aktual sebagai pembanding dengan label yang jelas. Saat isian diubah, tampilkan sebagai simulasi; hasil aktual tidak ditulis ulang menjadi hasil simulasi.
5. Keluaran diberi label Hasil untuk masukan terakhir dikirim dan disertai ringkasan snapshot 12 fitur yang diproses. Isian yang diubah di dalam form belum menjadi masukan baru sampai tombol ditekan. Pergantian catatan dan tombol Kembalikan data asli membatalkan keluaran sebelumnya; reset memulihkan seluruh 12 fitur, bukan hanya empat isian utama.

Saran pendamping adalah aturan tampilan sederhana: hasil kelas 1 -> usulkan peninjauan dosen wali; tidak ada asesmen -> usulkan pemeriksaan pengumpulan/data nilai; aktivitas nol -> usulkan peninjauan akses LMS. Saran ini bukan keluaran model yang menjelaskan sebab. Perubahan isian dan perubahan skor tidak membuktikan efek intervensi.

Skema fitur mengikuti urutan asli `num_cols + cat_cols`:

| Urutan | Fitur | Makna dan validasi |
| --- | --- | --- |
| 1 | num_of_prev_attempts | Bilangan bulat >=0 |
| 2 | studied_credits | Kredit OULAD; bilangan bulat >0 |
| 3 | date_registration | Hari relatif registrasi; nilai negatif dan pengisian 0 mengikuti notebook |
| 4 | mid_total_clicks | Bilangan bulat >=0 |
| 5 | mid_active_days | Bilangan bulat >=0; batas hari mengikuti rentang tanggal agregasi sebenarnya |
| 6 | mid_unique_resources | Bilangan bulat >=0 |
| 7 | mid_avg_click_per_event | Bilangan riil >=0 |
| 8 | mid_avg_score | 0-100 jika ada asesmen; -1 hanya untuk tanpa nilai |
| 9 | mid_submitted_count | Bilangan bulat >=0 |
| 10 | mid_avg_submit_delay | Bilangan riil hari; negatif berarti sebelum tenggat |
| 11 | code_module | Kategori dari skema model |
| 12 | highest_education | Kategori dari encoder model |

Masukan harus terisi dan berhingga. Jika total klik nol maka hari aktif, sumber unik, dan rata-rata klik harus nol; jika total klik positif maka tiga fitur tersebut harus positif. Jika jumlah asesmen nol, nilai=-1 dan rata-rata keterlambatan=0; jika jumlah asesmen positif, nilai harus 0-100. Fitur bilangan bulat tidak boleh dibulatkan diam-diam. Sertakan rentang latihan sebagai petunjuk, bukan batas validitas universal.

Agregasi notebook memakai date<=90 dan mencakup hari prakuliah negatif. Karena itu jangan memakai batas keras mid_active_days<=90 atau <=91 seperti isian sketsa terdahulu. Simpan tanggal log paling awal yang benar-benar tercakup pada manifest; batas kalender maksimum adalah 90-min_vle_day+1. Atribut sensitif, final_result, at_risk, dan code_presentation tidak ditambahkan sebagai masukan model.

### Evaluasi model

Tujuan: menilai performa dan perbedaan recall antarkelompok pada skenario uji yang sudah ditentukan.

- G8: diagram batang berkelompok tiga model dan dua skenario untuk ROC-AUC, dengan pilihan metrik Recall. Tabel menyediakan ROC-AUC, Recall, Precision, F1, dan ukuran data uji. Skala metrik 0-1.
- G9: diagram batang EOD empat atribut sensitif, Test A dan Test B berdampingan, garis ambang 0,05. Label status: di bawah ambang atau perlu ditinjau, bukan klaim adil secara keseluruhan.
- G10: sepuluh fitur dengan importance tertinggi pada XGBoost Test A, dihitung dari pipeline tersimpan. Keterangan: pengaruh global model, bukan alasan khusus suatu prediksi.
- Rincian TPR per subkelompok menyertakan jumlah sampel dan jumlah positif aktual. Kelompok dengan positif aktual <20 tidak ikut EOD, mengikuti notebook. EOD tidak tersedia jika kurang dari dua kelompok memenuhi syarat; jangan menggantinya dengan nol.

Test A: stratified holdout 75/25, random_state=42, stratify=at_risk. Test B: code_presentation=2014J untuk uji dan periode lain untuk latihan. Audit XGBoost Test B memakai pipeline XGBoost yang dilatih pada latihan Test B, bukan pipeline Test A. Hanya pipeline Test A yang dipakai demo inferensi.

Evaluasi adalah snapshot seluruh set uji masing-masing skenario. Filter mata kuliah/periode Ringkasan tidak mengubah angka evaluasi. Catatan pengambilan data dan label di halaman harus membuat cakupan ini jelas. Jika pelatihan ulang menghasilkan angka berbeda, ekspor ulang paket yang konsisten dan tampilkan hasil baru; jangan memaksakan angka output lama.

## Kontrak paket ekspor Colab

Satu run menghasilkan satu paket lengkap. Tambahkan blok ekspor pada salinan notebook; jangan menimpa notebook bersama tanpa instruksi pengguna. Nama kolom yang dinormalisasi berikut digunakan aplikasi dan penguji.

| Berkas relatif | Isi dan granularitas |
| --- | --- |
| data/gold_students.parquet | df_gold dan record_key; unik pada code_module, code_presentation, id_student; seluruh fitur prediksi, final_result, at_risk, has_lms_activity dan atribut audit dipertahankan |
| data/weekly_activity.parquet | Satu baris per kunci akademik dan week 0-16; total_clicks dan final_result; cukup rinci untuk filter dan hitung ulang mahasiswa unik |
| data/uci_students.parquet | Salinan df_uci dengan kolom sumber asli; sekurangnya Tuition fees up to date dan Target |
| data/helpdesk_categories.csv | category, count; semua kategori dari df_hd_clean; bukan teks keluhan individual |
| data/model_metrics.csv | scenario_id, model_name, roc_auc, recall, precision, f1, n_train, n_test; 3 model x 2 skenario |
| data/fairness_summary.csv | scenario_id, model_name, attribute, tpr_max, tpr_min, eod, eligible_groups |
| data/fairness_groups.csv | scenario_id, model_name, attribute, subgroup, n_total, n_positive, tp, tpr, eligible; termasuk kelompok yang dikecualikan |
| data/feature_importance.csv | model_id, feature_name, importance; seluruh fitur hasil transformasi, disortir saat tampilan |
| data/prediction_reference.parquet | Semua catatan holdout Test A: record_key, id_student, code_presentation, 12 fitur (termasuk code_module), y_true, y_pred, risk_score; keluaran dari pipeline yang akan diekspor |
| models/model_pipeline.joblib | Pipeline lengkap pipes_a["XGBoost"]; berasal dari paket ekspor sendiri |
| models/feature_schema.json | schema_version, feature_order, jenis numerik/kategori, categories, sentinel, cutoff_day=90, batas kalender, dan arti kelas |
| manifest.json | bundle_id, schema_version=1, exported_at, URL notebook/dataset, counts, periode, daftar artefak beserta SHA-256, model_id, skenario, random_state, versi Python dan dependensi pelatihan |

Gunakan scenario_id `holdout_a` dan `temporal_b`; model_name `XGBoost`, `LightGBM`, `MLP Neural Net`. record_key adalah gabungan lengkap ketiga kunci, bukan NIM buatan. Urutan asli dan indeks pemisahan data dipertahankan pada saat pelatihan: identitas dimasukkan ke tabel model sebelum split, namun tidak menjadi fitur. Jangan menyambungkan hasil prediksi ke df_gold berdasarkan posisi baris dari pemanggilan toPandas terpisah.

Paket diletakkan pada `artifacts/current/` di folder aplikasi. bundle_id bersifat unik dan isinya tidak berubah; ekspor pengganti harus memakai bundle_id baru. Manifest memuat jumlah sumber, log sebelum/sesudah cleaning, missing, rentang tanggal log, serta keterangan 5V yang sudah ada di notebook. Setiap berkas data dimuat dan divalidasi saat halaman yang memerlukannya dibuka. Hilangnya model menonaktifkan prediksi tanpa menyembunyikan grafik yang datanya masih lengkap.

weekly_trend_pdf yang ada sudah terlalu teragregasi untuk filter per mata kuliah dan periode. Ekspor ulang dari df_vle_clean yang digabung ke info, lalu kelompokkan per mahasiswa-mata kuliah-periode-minggu. Saat filter beberapa mata kuliah, jumlah mahasiswa aktif dihitung ulang dengan distinct id_student per minggu/status; jangan menjumlahkan jumlah unik antargrup.

## Ketepatan analisis dan keterbatasan

- Risiko aktual = jumlah at_risk=1 / jumlah catatan akademik pada pilihan aktif. Jangan merata-ratakan persentase mata kuliah tanpa bobot.
- Rata-rata klik mingguan hanya mencakup mahasiswa aktif yang memiliki log. Tidak mewakili seluruh mahasiswa terdaftar; nyatakan penyebut pada label/tooltip.
- Minggu tanpa baris data bukan otomatis nol. Beri gap untuk nilai tidak tersedia, bukan menghubungkan atau mengisi nol tanpa dasar.
- Nilai -1 tetap masuk pipeline sebagai sentinel asli, tetapi tidak masuk histogram, boxplot, atau rata-rata nilai yang ditampilkan.
- Pembagian acak Test A adalah per catatan; mahasiswa yang mengambil beberapa mata kuliah dapat ada pada latihan dan uji. Jangan menamainya evaluasi mahasiswa baru yang sepenuhnya terpisah.
- Notebook tidak mengecualikan seluruh mahasiswa yang sudah Withdrawn sebelum cutoff. Klaim versi pertama adalah demo prediksi pada dataset historis; evaluasi intervensi prospektif bagi mahasiswa yang masih aktif memerlukan perancangan ulang kohort di luar pekerjaan dashboard ini.
- Paket model tidak menjamin berlaku untuk data kampus pengguna. Semua sumber dan periode historis harus tetap terlihat.

## Implementasi dan penerimaan

Struktur aplikasi sederhana: satu entrypoint, empat modul halaman, modul pembacaan/validasi paket, perhitungan metrik, grafik, dan inferensi. Gunakan st.navigation/st.Page, cache data untuk berkas dan cache resource untuk pipeline; cache dibedakan menurut bundle_id. Tidak melakukan fit atau memodifikasi pipeline yang dicache. Form hanya menghitung prediksi setelah dikirim.

Dependensi aplikasi: Streamlit, Plotly, pandas, pyarrow, scikit-learn, XGBoost, joblib, serta dependensi transitif yang cocok dengan model. LightGBM tidak diperlukan untuk memuat pipeline XGBoost; hasil evaluasinya tetap dibaca sebagai data. Dependensi Colab tetap mengikuti notebook. Versi dikunci setelah versi pelatihan dan kompatibilitas Windows diverifikasi, bukan ditebak pada tahap rencana.

Selesai ketika empat grafik Ringkasan memakai data asli; G5-G10 serta tabel sumber benar; prediksi ulang seluruh reference cocok dengan Colab (kelas persis dan skor toleransi absolut 1e-6); filter, nilai kosong, dan berkas hilang tidak menampilkan data palsu; empat halaman terbaca pada laptop dan lebar sempit; petunjuk setup dan ekspor dapat diikuti. Kekurangan paket inti harus menghentikan halaman terkait dengan pesan yang jelas, tanpa angka contoh atau fallback prediksi.

Target kenyamanan pada laptop pengguna, untuk dikonfirmasi saat implementasi: halaman tersimpan/cache selesai dalam sekitar 2 detik dan satu prediksi hangat sekitar 1 detik. Ini sasaran pengujian, bukan performa yang sudah diukur.

## Referensi teknis

- [Navigasi multipage Streamlit](https://docs.streamlit.io/develop/concepts/multipage-apps/page-and-navigation).
- [Form Streamlit](https://docs.streamlit.io/develop/concepts/architecture/forms).
- [Caching Streamlit](https://docs.streamlit.io/develop/concepts/architecture/caching).
- [Pengujian aplikasi Streamlit](https://docs.streamlit.io/develop/concepts/app-testing).
- [Persistensi model scikit-learn](https://scikit-learn.org/stable/model_persistence.html): lingkungan pemuatan harus cocok dengan lingkungan pelatihan; model joblib hanya berasal dari artefak tepercaya kelompok sendiri.
- [Plotly Express](https://plotly.com/python/plotly-express/).

Rencana pengerjaan terdapat pada `../plans/2026-12-05-dashboard-streamlit-plan.md`.
