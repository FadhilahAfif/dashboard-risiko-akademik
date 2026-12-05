import copy
import unittest
from pathlib import Path

import numpy as np

from dashboard.data import read_manifest, load_feature_schema, load_table, BundleError
from dashboard.prediction import (PredictionInputError, validate_features, load_model,
                                   predict_student, check_prediction_parity)

ROOT = Path(__file__).resolve().parents[1] / "artifacts/current"


class PredictionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = read_manifest(ROOT)
        cls.schema = load_feature_schema(ROOT, cls.manifest["bundle_id"])
        cls.reference = load_table(ROOT, "prediction_reference", cls.manifest["bundle_id"])
        cls.values = cls.reference.iloc[0][cls.schema["feature_order"]].to_dict()

    def test_real_reference_passes_validation_and_feature_order_is_stable(self):
        frame = validate_features(self.values, self.schema)
        self.assertEqual(list(frame), self.schema["feature_order"])
        self.assertEqual(len(frame), 1)

    def test_invalid_inputs_are_rejected(self):
        changes = [{"mid_total_clicks": -1}, {"mid_active_days": 1.5},
                   {"mid_avg_score": np.nan}, {"mid_avg_score": np.inf},
                   {"code_module": "INVALID"}, {"studied_credits": 0},
                   {"mid_total_clicks": 0, "mid_active_days": 5},
                   {"mid_submitted_count": 0, "mid_avg_score": 80}]
        for change in changes:
            with self.subTest(change=change), self.assertRaises(PredictionInputError):
                validate_features({**self.values, **change}, self.schema)
        missing = dict(self.values)
        del missing["highest_education"]
        with self.assertRaises(PredictionInputError):
            validate_features(missing, self.schema)

    def test_negative_dates_and_preregistration_days_are_valid(self):
        values = {**self.values, "date_registration": -20, "mid_avg_submit_delay": -2,
                  "mid_avg_score": 0, "mid_submitted_count": 1,
                  "mid_total_clicks": 1000, "mid_active_days": 100,
                  "mid_unique_resources": 10, "mid_avg_click_per_event": 2.}
        self.assertEqual(validate_features(values, self.schema).mid_active_days.iloc[0], 100)
        with self.assertRaises(PredictionInputError):
            validate_features({**values, "mid_active_days": 117}, self.schema)
        values.update(mid_submitted_count=0, mid_avg_score=-1, mid_avg_submit_delay=0)
        validate_features(values, self.schema)

    def test_missing_model_and_bad_schema_are_rejected(self):
        import tempfile
        with tempfile.TemporaryDirectory() as folder, self.assertRaises(BundleError):
            load_model(Path(folder), "missing")
        schema = copy.deepcopy(self.schema)
        schema["class_labels"] = {"0": "unknown"}
        with self.assertRaises(PredictionInputError):
            validate_features(self.values, schema)

    def test_positive_class_uses_classes_and_label_uses_predict(self):
        class ReversedModel:
            classes_ = np.array([1, 0])
            def predict(self, frame):
                return np.array([0])
            def predict_proba(self, frame):
                return np.array([[.8, .2]])
        result = predict_student(ReversedModel(), validate_features(self.values, self.schema))
        self.assertEqual(result, {"risk_score": .8, "predicted_class": 0})

    def test_dependency_version_mismatch_rejects_model_before_prediction(self):
        import json
        import shutil
        import tempfile
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "bundle"
            shutil.copytree(ROOT, path)
            manifest = json.loads((path / "manifest.json").read_text())
            manifest["training_versions"]["scikit-learn"] = "0.0.0"
            (path / "manifest.json").write_text(json.dumps(manifest))
            with self.assertRaisesRegex(BundleError, "scikit-learn"):
                load_model(path, manifest["bundle_id"])

    def test_all_real_reference_predictions_match_colab(self):
        model = load_model(ROOT, self.manifest["bundle_id"])
        result = check_prediction_parity(model, self.reference, self.schema)
        self.assertEqual(result["n_checked"], 8149)
        self.assertEqual(result["n_class_mismatches"], 0)
        self.assertLessEqual(result["max_abs_score_error"], 1e-6)


if __name__ == "__main__":
    unittest.main()
