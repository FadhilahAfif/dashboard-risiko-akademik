import pandas as pd
import streamlit as st
from dashboard import ui
from dashboard.charts import FEATURE_LABELS
from dashboard.data import BundleError, load_feature_schema
from dashboard.prediction import load_model, validate_features, predict_student, PredictionInputError

manifest = ui.page_context()
st.title("Prediksi risiko mahasiswa")
st.caption("XGBoost · Pengamatan hingga hari ke-90 · Contoh berasal dari holdout Test A.")
try:
    schema = load_feature_schema(ui.BUNDLE_DIR, manifest["bundle_id"])
    model = load_model(ui.BUNDLE_DIR, manifest["bundle_id"])
except BundleError as exc:
    st.error(str(exc))
    st.stop()
reference = ui.table("prediction_reference", manifest).set_index("record_key", drop=False)
if reference.empty:
    st.info("Tidak ada catatan uji untuk demonstrasi prediksi.")
    st.stop()
options = reference.index.tolist()
if st.session_state.get("prediction_record") not in options or st.session_state.get("prediction_bundle") != manifest["bundle_id"]:
    st.session_state["prediction_record"] = options[0]
    st.session_state["prediction_bundle"] = manifest["bundle_id"]


def restore_record():
    row = reference.loc[st.session_state["prediction_record"]]
    for name in schema["feature_order"]:
        value = row[name]
        if name == "mid_avg_score" and value == -1:
            value = 0.
        st.session_state[f"f_{name}"] = (str(value) if name in schema["categorical_features"]
            else int(value) if name in schema["integer_features"] else float(value))
    st.session_state["no_assessment"] = bool(row.mid_submitted_count == 0)
    st.session_state["filled_record"] = row.record_key
    st.session_state["prediction_result"] = None
    st.session_state["prediction_snapshot"] = None


if st.session_state.get("filled_record") != st.session_state["prediction_record"] or any(f"f_{name}" not in st.session_state for name in schema["feature_order"]):
    restore_record()
st.selectbox("Catatan uji", options, key="prediction_record", on_change=restore_record,
    format_func=lambda key: key.replace("|", " · "), help="Mata kuliah · periode · ID mahasiswa. Identitas ini tidak menjadi masukan model.")
st.button("Kembalikan data asli", key="reset_prediction", on_click=restore_record)
original = reference.loc[st.session_state["prediction_record"]]
left, right = st.columns([1.3, 1], gap="large")


def feature_input(name):
    label = FEATURE_LABELS[name]
    if name in schema["categorical_features"]:
        return st.selectbox(label, schema["categories"][name], key=f"f_{name}")
    integer = name in schema["integer_features"]
    limits = {}
    if name == "mid_avg_score":
        limits = dict(min_value=0., max_value=100.)
    elif name == "studied_credits":
        limits = dict(min_value=1)
    elif name == "mid_active_days":
        limits = dict(min_value=0, max_value=schema["max_calendar_active_days"])
    elif name not in {"date_registration", "mid_avg_submit_delay"}:
        limits = dict(min_value=0 if integer else 0.)
    training = schema.get("training_ranges", {}).get(name)
    hint = (f"Rentang latihan: {training['min']:g} sampai {training['max']:g}." if training else "")
    if name in {"date_registration", "mid_avg_submit_delay"}:
        hint += " Nilai negatif berarti sebelum awal kuliah atau sebelum tenggat."
    return st.number_input(label, key=f"f_{name}", step=1 if integer else .1,
                           format="%d" if integer else "%.8f", help=hint, **limits)


with left:
    st.subheader("Masukan model")
    with st.form("risk_form"):
        no_assessment = st.checkbox("Belum ada asesmen sampai hari ke-90", key="no_assessment",
            help="Jika dipilih, nilai dipetakan ke penanda kosong, jumlah asesmen ke 0, dan keterlambatan ke 0.")
        draft = {}
        a, b = st.columns(2)
        with a:
            draft["code_module"] = feature_input("code_module")
            draft["mid_total_clicks"] = feature_input("mid_total_clicks")
        with b:
            draft["mid_avg_score"] = feature_input("mid_avg_score")
            draft["mid_active_days"] = feature_input("mid_active_days")
        st.caption("Opsi belum ada asesmen mengabaikan isian nilai, jumlah asesmen, dan keterlambatan.")
        with st.expander("Delapan fitur lainnya", expanded=False):
            others = [name for name in schema["feature_order"] if name not in draft]
            a, b = st.columns(2)
            for index, name in enumerate(others):
                with a if index % 2 == 0 else b:
                    draft[name] = feature_input(name)
        submitted = st.form_submit_button("Prediksi risiko", key="predict_submit", type="primary", width="stretch")
    if submitted:
        st.session_state["prediction_result"] = None
        st.session_state["prediction_snapshot"] = None
        if no_assessment:
            draft.update(mid_avg_score=-1., mid_submitted_count=0, mid_avg_submit_delay=0.)
        try:
            features = validate_features(draft, schema)
            st.session_state["prediction_result"] = predict_student(model, features)
            st.session_state["prediction_snapshot"] = features.iloc[0].to_dict()
        except PredictionInputError as exc:
            st.error(f"Periksa masukan: {exc}")
        except Exception:
            st.error("Prediksi belum dapat dihitung. Periksa paket model dan jalankan pemeriksaan model lokal.")

with right:
    st.subheader("Hasil prediksi")
    result, snapshot = st.session_state["prediction_result"], st.session_state["prediction_snapshot"]
    if result is None:
        st.info("Kirim masukan melalui tombol Prediksi risiko untuk melihat hasil model.")
    else:
        simulated = any(snapshot[name] != original[name] for name in schema["feature_order"])
        with st.container(border=True):
            st.caption("Simulasi masukan" if simulated else "Data asli pada set uji")
            st.metric("Skor kelas risiko", ui.percent(result["risk_score"] * 100))
            st.write("**Terindikasi berisiko**" if result["predicted_class"] == 1 else "**Tidak terindikasi berisiko oleh model**")
            st.caption("Kelas risiko = Fail / Withdrawn. Skor belum dibuktikan sebagai probabilitas yang terkalibrasi.")
        st.caption("Hasil untuk masukan terakhir dikirim. Perubahan isian dalam form baru diproses setelah tombol ditekan.")
        actual = "Fail / Withdrawn" if int(original.y_true) == 1 else "Pass / Distinction"
        st.write(f"Hasil akhir aktual catatan asli: **{actual}**.")
        if simulated:
            st.caption("Label aktual tetap milik catatan asli; tidak menyatakan hasil akhir skenario simulasi.")
        with st.expander("Masukan yang menghasilkan skor ini"):
            st.dataframe(pd.DataFrame({"Fitur": [FEATURE_LABELS[n] for n in schema["feature_order"]],
                "Nilai": [str(snapshot[n]) for n in schema["feature_order"]]}), hide_index=True, width="stretch")
        st.markdown("**Usulan tindak lanjut**")
        suggestions = []
        if result["predicted_class"] == 1:
            suggestions.append("Tinjau aktivitas dan perkembangan asesmen bersama dosen wali.")
        if snapshot["mid_submitted_count"] == 0:
            suggestions.append("Periksa pengumpulan asesmen dan kelengkapan data nilai.")
        if snapshot["mid_total_clicks"] == 0:
            suggestions.append("Periksa akses LMS dan kemungkinan aktivitas belajar di luar LMS.")
        if not suggestions:
            suggestions.append("Lanjutkan pemantauan aktivitas dan asesmen secara berkala.")
        for suggestion in suggestions:
            st.write("• " + suggestion)
        st.caption("Saran merupakan aturan pendamping, bukan penjelasan sebab dari model. Perubahan skor simulasi tidak membuktikan efek intervensi.")
