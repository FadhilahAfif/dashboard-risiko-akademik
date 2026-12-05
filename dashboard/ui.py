from datetime import datetime
from zoneinfo import ZoneInfo
import pandas as pd
import streamlit as st
from dashboard.data import BUNDLE_DIR, BundleError, read_manifest, load_table


def number(value):
    return f"{int(value):,}".replace(",", ".")


def percent(value):
    return "—" if value is None else f"{value:.1f}%".replace(".", ",")


def page_context():
    try:
        return read_manifest(BUNDLE_DIR)
    except BundleError as exc:
        st.error(str(exc))
        st.stop()


def table(name, manifest):
    try:
        return load_table(BUNDLE_DIR, name, manifest["bundle_id"])
    except BundleError as exc:
        st.error(str(exc))
        st.stop()


def oulad_filters(gold, manifest):
    options = dict(modules=sorted(gold.code_module.unique()), periods=sorted(gold.code_presentation.unique()))
    if st.session_state.get("filter_bundle") != manifest["bundle_id"]:
        st.session_state["filter_bundle"] = manifest["bundle_id"]
        for name, values in options.items():
            st.session_state[f"filter_{name}"] = list(values)
    def remember(name):
        st.session_state[f"filter_{name}"] = st.session_state[f"_filter_{name}"]
    def reset():
        for name, values in options.items():
            st.session_state[f"filter_{name}"] = list(values)
            st.session_state[f"_filter_{name}"] = list(values)
    with st.sidebar:
        st.divider()
        st.subheader("Filter OULAD")
        for name, label in [("modules", "Mata kuliah"), ("periods", "Periode")]:
            st.session_state[f"_filter_{name}"] = st.session_state[f"filter_{name}"]
            st.multiselect(label, options[name], key=f"_filter_{name}", on_change=remember, args=(name,))
        st.button("Pilih semua / reset", key="reset_filters", on_click=reset, width="stretch")
    return st.session_state["filter_modules"], st.session_state["filter_periods"]


def plot(figure, key):
    with st.container(border=True):
        st.markdown(f"**{figure.layout.title.text}**")
        has_legend = figure.layout.showlegend is not False and len(figure.data) > 1
        figure.update_layout(title=None, margin_t=55 if has_legend else 25)
        st.plotly_chart(figure, width="stretch", key=key, config={"displaylogo": False, "responsive": True})


def source_details(manifest, gold=None):
    with st.expander("Sumber, kualitas data, dan batas interpretasi"):
        try:
            exported = datetime.fromisoformat(manifest["exported_at"]).astimezone(ZoneInfo("Asia/Jakarta"))
            st.write(f"Ekspor data: {exported:%d/%m/%Y, %H:%M} WIB.")
        except (KeyError, TypeError, ValueError):
            st.write("Waktu ekspor tidak tersedia pada metadata.")
        if gold is not None:
            st.write(f"Pilihan OULAD: {number(len(gold))} catatan akademik dari {number(gold.id_student.nunique())} mahasiswa unik. Satu mahasiswa dapat memiliki beberapa mata kuliah atau periode.")
        counts, quality = manifest.get("source_counts", {}), manifest.get("quality", {})
        def metadata_number(value):
            return "tidak tersedia" if value is None else number(value)
        st.write(f"Log LMS seluruh sumber OULAD (tidak mengikuti filter): {metadata_number(counts.get('lms_raw'))} baris mentah → {metadata_number(counts.get('lms_clean'))} setelah cleaning. Duplikat: {metadata_number(quality.get('duplicate_lms_rows'))}.")
        st.write(f"Nilai asesmen kosong pada seluruh data sumber: {metadata_number(quality.get('missing_score'))}; informasi kemiskinan wilayah kosong: {metadata_number(quality.get('missing_imd'))}.")
        st.dataframe(pd.DataFrame({"Karakteristik": ["Volume", "Velocity", "Variety", "Veracity", "Value"],
            "Penjelasan": ["Jutaan log dan catatan akademik; ukuran sumber ditampilkan terpisah.",
                "Log harian historis diolah dalam batch mingguan.", "CSV/Parquet, sampel JSONL, dan teks pengaduan.",
                "Nilai kosong, duplikat, serta cleaning dicatat pada paket sumber.",
                "Analisis risiko akademik, demo prediksi, dan audit selisih recall."]}), hide_index=True, width="stretch")
        st.caption("Sampel JSON adalah turunan log OULAD, bukan sumber mahasiswa atau log unik tambahan. UCI dan helpdesk berasal dari populasi berbeda. Kredit OULAD tidak otomatis setara SKS Indonesia.")
        st.caption("Prediksi ini merupakan demo pada data historis. Split acak dilakukan per catatan; mahasiswa dapat muncul di latihan dan uji pada mata kuliah berbeda. Mahasiswa yang sudah mengundurkan diri sebelum hari ke-90 belum seluruhnya dikeluarkan dari kohort.")
        for name, url in manifest.get("sources", {}).items():
            st.link_button(f"Dataset {name.upper()}", url)
        st.link_button("Notebook analisis kelompok", manifest["source_notebook"])
