from importlib.metadata import version
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import streamlit as st
from sklearn.pipeline import Pipeline
from xgboost import XGBClassifier

from dashboard.data import BundleError, FEATURES, NUMERIC, CATEGORICAL, artifact_path, read_manifest, load_feature_schema


class PredictionInputError(ValueError):
    pass


def validate_features(values: dict, schema: dict) -> pd.DataFrame:
    try:
        if schema["feature_order"] != FEATURES or set(schema["class_labels"]) != {"0", "1"}:
            raise ValueError("Skema fitur atau arti kelas tidak sesuai")
        if not set(FEATURES).issubset(values):
            raise ValueError("Seluruh 12 fitur harus terisi")
        row = {}
        integers = set(schema["integer_features"])
        for name in NUMERIC:
            value = values[name]
            if isinstance(value, (bool, np.bool_)):
                raise ValueError(f"{name}: masukkan angka, bukan boolean")
            value = float(value)
            if not np.isfinite(value):
                raise ValueError(f"{name}: nilai harus berhingga")
            if name in integers and not value.is_integer():
                raise ValueError(f"{name}: hitungan harus bilangan bulat")
            if name not in {"date_registration", "mid_avg_submit_delay", "mid_avg_score"} and value < 0:
                raise ValueError(f"{name}: nilai tidak boleh negatif")
            row[name] = int(value) if name in integers else value
        for name in CATEGORICAL:
            if values[name] not in schema["categories"][name]:
                raise ValueError(f"{name}: pilih kategori yang tersedia pada model")
            row[name] = values[name]
        if row["studied_credits"] <= 0:
            raise ValueError("Beban kredit harus lebih besar dari nol")
        if row["mid_active_days"] > schema["cutoff_day"] - schema["min_vle_day"] + 1:
            raise ValueError("Hari aktif melebihi rentang kalender pengamatan")
        activity = [row[n] for n in ["mid_active_days", "mid_unique_resources", "mid_avg_click_per_event"]]
        if row["mid_total_clicks"] == 0 and any(v != 0 for v in activity):
            raise ValueError("Klik nol harus disertai hari aktif, sumber unik, dan rata-rata klik nol")
        if row["mid_total_clicks"] > 0 and any(v <= 0 for v in activity):
            raise ValueError("Klik positif membutuhkan hari aktif, sumber unik, dan rata-rata klik positif")
        if row["mid_submitted_count"] == 0:
            if row["mid_avg_score"] != -1 or row["mid_avg_submit_delay"] != 0:
                raise ValueError("Tanpa asesmen: gunakan nilai -1 dan rata-rata keterlambatan 0")
        elif not 0 <= row["mid_avg_score"] <= 100:
            raise ValueError("Nilai asesmen harus berada pada 0–100")
        return pd.DataFrame([row], columns=FEATURES)
    except (KeyError, TypeError, ValueError, OverflowError) as exc:
        raise PredictionInputError(str(exc)) from exc


@st.cache_resource(show_spinner=False)
def load_model(bundle_dir: Path, bundle_id: str):
    manifest = read_manifest(bundle_dir)
    expected = {**manifest.get("training_versions", {}), **manifest.get("runtime_extra_dependencies", {})}
    try:
        for name, expected_version in expected.items():
            if version(name) != expected_version:
                raise BundleError(f"Versi {name} tidak sesuai model. Gunakan .venv-dashboard dan constraints-model.txt.")
        model_format = manifest.get("inference_format", "legacy-joblib")
        if model_format == "xgboost-ubjson-v1":
            prep_path = artifact_path(bundle_dir, "models/preprocessor.joblib", bundle_id)
            native_path = artifact_path(bundle_dir, "models/xgboost.ubj", bundle_id)
            preprocessor = joblib.load(prep_path)
            classifier = XGBClassifier()
            classifier.load_model(native_path)
            classifier.set_params(n_jobs=1, device="cpu")
            model = Pipeline(preprocessor.steps + [("clf", classifier)])
        elif model_format == "legacy-joblib":
            model = joblib.load(artifact_path(bundle_dir, "models/model_pipeline.joblib", bundle_id))
        else:
            raise BundleError("Format model tidak didukung. Pulihkan paket deployment yang lengkap.")
        schema = load_feature_schema(bundle_dir, bundle_id)
        if set(model.classes_) != {0, 1} or list(model.feature_names_in_) != schema["feature_order"]:
            raise BundleError("Model tidak sesuai skema fitur atau kelas.")
        return model
    except BundleError:
        raise
    except Exception as exc:
        raise BundleError(f"Model belum dapat dimuat. Periksa paket deployment dan versi dependensi. ({exc})") from exc


def predict_student(model, features):
    positive = list(model.classes_).index(1)
    return dict(risk_score=float(model.predict_proba(features)[0, positive]),
                predicted_class=int(model.predict(features)[0]))


def check_prediction_parity(model, reference, schema):
    values = reference[schema["feature_order"]]
    scores = model.predict_proba(values)[:, list(model.classes_).index(1)]
    return dict(n_checked=len(reference), n_class_mismatches=int(np.count_nonzero(model.predict(values) != reference.y_pred)),
                max_abs_score_error=float(np.max(np.abs(scores - reference.risk_score))))
