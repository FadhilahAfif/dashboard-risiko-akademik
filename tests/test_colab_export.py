"""Exercise the export code embedded in the delivered notebook, using tiny data."""
import copy
import ast
import contextlib
import io
import tempfile
import unittest
import zipfile
from pathlib import Path

import nbformat
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from xgboost import XGBClassifier


ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK = ROOT / "notebooks" / "HigherEducation_EWS_Dashboard.ipynb"
NUM = ["num_of_prev_attempts", "studied_credits", "date_registration",
       "mid_total_clicks", "mid_active_days", "mid_unique_resources",
       "mid_avg_click_per_event", "mid_avg_score", "mid_submitted_count",
       "mid_avg_submit_delay"]
CAT = ["code_module", "highest_education"]


def notebook_helpers():
    if not NOTEBOOK.exists():
        raise AssertionError("Notebook ekspor belum dibuat")
    nb = nbformat.read(NOTEBOOK, as_version=4)
    namespace = {}
    cells = [c for c in nb.cells if "dashboard-export-helpers" in c.metadata.get("tags", [])]
    if len(cells) != 1:
        raise AssertionError("Notebook harus memiliki satu sel fungsi ekspor mandiri")
    exec(compile(cells[0].source, str(NOTEBOOK), "exec"), namespace)
    return namespace


def fixture_bundle(api):
    n = 12
    gold = pd.DataFrame({
        "id_student": np.arange(101, 101 + n),
        "code_module": ["AAA", "BBB"] * 6,
        "code_presentation": ["2013B"] * 8 + ["2014J"] * 4,
        "highest_education": ["A Level"] * n,
        "num_of_prev_attempts": [0] * n, "studied_credits": [60] * n,
        "date_registration": [-10] * n,
        "mid_total_clicks": [0, 80] * 6, "mid_active_days": [0, 15] * 6,
        "mid_unique_resources": [0, 5] * 6, "mid_avg_click_per_event": [0., 2.] * 6,
        "mid_avg_score": [-1., 80.] * 6, "mid_submitted_count": [0, 2] * 6,
        "mid_avg_submit_delay": [0., -2.] * 6,
        "final_result": ["Fail", "Pass"] * 6,
        "at_risk": [1, 0] * 6, "has_lms_activity": [0, 1] * 6,
    })
    gold["record_key"] = api["make_record_keys"](gold)
    prep = ColumnTransformer([
        ("num", StandardScaler(), NUM),
        ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), CAT),
    ])
    model = Pipeline([("prep", prep), ("clf", XGBClassifier(
        n_estimators=4, max_depth=2, random_state=42, n_jobs=1))])
    model.fit(gold[NUM + CAT], gold.at_risk)
    reference = gold.iloc[[0, 3, 8]].copy()
    reference["y_true"] = reference.at_risk
    reference["y_pred"] = model.predict(reference[NUM + CAT])
    reference["risk_score"] = model.predict_proba(reference[NUM + CAT])[:, 1]
    reference = reference[["record_key", "id_student", "code_presentation"] + NUM + CAT
                          + ["y_true", "y_pred", "risk_score"]]
    weekly = gold.iloc[[1, 3]][["record_key", "id_student", "code_module", "code_presentation", "final_result"]].copy()
    weekly["week"] = 0
    weekly["total_clicks"] = [10, 20]
    tables = {
        "gold_students": gold,
        "weekly_activity": weekly,
        "uci_students": pd.DataFrame({"Tuition fees up to date": [0, 1], "Target": ["Dropout", "Graduate"]}),
        "helpdesk_categories": pd.DataFrame({"category": ["Academic"], "count": [3]}),
        "model_metrics": pd.DataFrame([
            dict(scenario_id=s, model_name=m, roc_auc=.8, recall=.7, precision=.6, f1=.65, n_train=9, n_test=3)
            for s in ["holdout_a", "temporal_b"]
            for m in ["XGBoost", "LightGBM", "MLP Neural Net"]]),
        "fairness_summary": pd.DataFrame([
            dict(scenario_id=s, model_name="XGBoost", attribute=a, tpr_max=np.nan,
                 tpr_min=np.nan, eod=np.nan, eligible_groups=0)
            for s in ["holdout_a", "temporal_b"]
            for a in ["kelompok_pembanding", "jenis_kelamin", "kelompok_usia", "tingkat_kemiskinan_wilayah"]]),
        "fairness_groups": pd.DataFrame([dict(scenario_id="holdout_a", model_name="XGBoost",
            attribute="kelompok_usia", subgroup="0-35", n_total=3, n_positive=0,
            tp=0, tpr=np.nan, eligible=False)]),
        "feature_importance": pd.DataFrame({"model_id": ["xgboost_holdout_a"], "feature_name": ["num__mid_avg_score"], "importance": [1.]}),
        "prediction_reference": reference,
    }
    schema = {"schema_version": 1, "feature_order": NUM + CAT,
              "numeric_features": NUM, "categorical_features": CAT,
              "cutoff_day": 90, "min_vle_day": -25,
              "categories": {"code_module": ["AAA", "BBB"], "highest_education": ["A Level"]},
              "class_labels": {"0": "Pass/Distinction", "1": "Fail/Withdrawn"}}
    return tables, model, schema


class ColabExportTests(unittest.TestCase):
    def setUp(self):
        self.api = notebook_helpers()

    def test_keys_reject_duplicate_academic_records(self):
        frame = pd.DataFrame({"code_module": ["AAA"] * 2, "code_presentation": ["2013B"] * 2, "id_student": [1, 1]})
        with self.assertRaisesRegex(ValueError, "duplikat|duplicate"):
            self.api["make_record_keys"](frame)

    def test_fairness_excludes_small_positive_groups_and_keeps_counts(self):
        sensitive = pd.DataFrame({"group": ["A"] * 20 + ["B"] * 20 + ["C"] * 19})
        actual = np.ones(59, dtype=int)
        predicted = np.array([1] * 20 + [1] * 10 + [0] * 10 + [1] * 19)
        summary, groups = self.api["fairness_tables"](actual, predicted, sensitive, "holdout_a")
        self.assertEqual(summary.iloc[0].eod, .5)
        self.assertEqual(summary.iloc[0].eligible_groups, 2)
        small = groups.set_index("subgroup").loc["C"]
        self.assertEqual(small.n_positive, 19)
        self.assertFalse(small.eligible)

    def test_fairness_with_one_eligible_group_is_not_zero(self):
        summary, _ = self.api["fairness_tables"](
            np.ones(21), np.ones(21), pd.DataFrame({"group": ["A"] * 20 + ["B"]}), "holdout_a")
        self.assertTrue(pd.isna(summary.iloc[0].eod))

    def test_reordered_reference_joins_by_identity_and_rejects_wrong_feature(self):
        tables, _, schema = fixture_bundle(self.api)
        tables["prediction_reference"] = tables["prediction_reference"].iloc[::-1]
        self.api["validate_export_tables"](tables, schema)
        tables["prediction_reference"].iloc[0, tables["prediction_reference"].columns.get_loc("mid_avg_score")] = 25
        with self.assertRaisesRegex(ValueError, "fitur|feature"):
            self.api["validate_export_tables"](tables, schema)

    def test_model_mismatch_does_not_publish_a_zip(self):
        tables, model, schema = fixture_bundle(self.api)
        tables["prediction_reference"]["risk_score"] = 0.
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaisesRegex(ValueError, "parity|skor"):
                self.api["write_dashboard_bundle"](tables, model, schema, {"source_notebook": "test-fixture"}, Path(folder))
            self.assertEqual(list(Path(folder).glob("*.zip")), [])

    def test_export_roundtrip_has_complete_archive_and_matching_predictions(self):
        tables, model, schema = fixture_bundle(self.api)
        with tempfile.TemporaryDirectory() as folder:
            result = self.api["write_dashboard_bundle"](tables, model, schema, {"source_notebook": "test-fixture"}, Path(folder))
            manifest = result["manifest"]
            self.assertEqual(manifest["model_checks"]["n_class_mismatches"], 0)
            self.assertLessEqual(manifest["model_checks"]["max_abs_score_error"], 1e-6)
            self.assertEqual(manifest["counts"]["gold_students"], 12)
            self.assertEqual(len(manifest["artifacts"]), 11)
            with zipfile.ZipFile(result["zip_path"]) as archive:
                self.assertEqual(len(archive.namelist()), 12)
                self.assertIn("manifest.json", archive.namelist())
                self.assertIn("models/model_pipeline.joblib", archive.namelist())
            gold = pd.read_parquet(result["bundle_dir"] / "data/gold_students.parquet")
            self.assertEqual(gold.loc[0, "mid_avg_score"], -1.)
            self.assertNotIn("__index_level_0__", gold.columns)

    def test_notebook_cells_compile_without_saved_execution_results(self):
        notebook = nbformat.read(NOTEBOOK, as_version=4)
        nbformat.validate(notebook)
        for index, cell in enumerate(notebook.cells):
            if cell.cell_type == "code":
                clean = "\n".join(line for line in cell.source.splitlines() if not line.startswith("%pip "))
                ast.parse(clean, filename=f"cell-{index}")
                self.assertEqual(cell.outputs, [])
                self.assertIsNone(cell.execution_count)

    def test_modeling_cell_keeps_heldout_identity_aligned(self):
        tables, _, _ = fixture_bundle(self.api)
        gold = pd.concat([tables["gold_students"]] * 20, ignore_index=True)
        gold["id_student"] = np.arange(1, len(gold) + 1)
        gold["record_key"] = self.api["make_record_keys"](gold)
        gold["kelompok_pembanding"] = ["A", "A", "B", "B"] * 60
        gold["jenis_kelamin"] = ["M", "F"] * 120
        gold["kelompok_usia"] = ["0-35"] * 240
        gold["tingkat_kemiskinan_wilayah"] = ["30-40%"] * 240
        namespace = {**self.api, "gold_pdf": gold, "display": lambda frame: None}
        notebook = nbformat.read(NOTEBOOK, as_version=4)
        cell = next(c for c in notebook.cells if "dashboard-modeling" in c.metadata.get("tags", []))
        with contextlib.redirect_stdout(io.StringIO()):
            exec(compile(cell.source, str(NOTEBOOK), "exec"), namespace)
        self.assertEqual(len(namespace["res_all"]), 6)
        heldout = namespace["pdf_model"].loc[namespace["X_te_a"].index]
        self.assertEqual(len(heldout), 60)
        np.testing.assert_array_equal(heldout.at_risk, namespace["y_te_a"])
        self.assertTrue(heldout.record_key.is_unique)
        reference_keys = heldout.record_key.tolist()
        self.assertEqual(len(set(reference_keys)), 60)


if __name__ == "__main__":
    unittest.main()
