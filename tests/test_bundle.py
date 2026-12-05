import hashlib
import json
import logging
import tempfile
import unittest
from pathlib import Path

import pandas as pd

logging.getLogger("streamlit").setLevel(logging.ERROR)
from dashboard.data import BundleError, load_table, read_manifest, verify_artifact, load_feature_schema

ROOT = Path(__file__).resolve().parents[1]


class BundleTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "data").mkdir()
        self.frame = pd.DataFrame({"code_module": ["AAA"], "code_presentation": ["2013B"],
            "id_student": [1], "record_key": ["AAA|2013B|1"], "final_result": ["Fail"],
            "at_risk": [1], "has_lms_activity": [0], "mid_avg_score": [-1.]})
        self.manifest = {"schema_version": 1, "bundle_id": "test-a", "model_id": "xgboost_holdout_a",
                         "counts": {"gold_students": 1}, "artifacts": {}}

    def save(self):
        path = self.root / "data/gold_students.parquet"
        self.frame.to_parquet(path, index=False)
        self.manifest["artifacts"]["data/gold_students.parquet"] = {"sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
        self.manifest["counts"]["gold_students"] = len(self.frame)
        (self.root / "manifest.json").write_text(json.dumps(self.manifest))

    def test_bad_manifest_version_is_rejected(self):
        self.manifest["schema_version"] = 99
        self.save()
        with self.assertRaises(BundleError):
            read_manifest(self.root)

    def test_missing_file_bad_hash_and_escaping_path_are_rejected(self):
        for path, digest in [("data/missing.csv", "abc"), ("../outside.txt", "abc")]:
            with self.subTest(path=path), self.assertRaises(BundleError):
                verify_artifact(self.root, path, digest)
        self.save()
        with self.assertRaises(BundleError):
            verify_artifact(self.root, "data/gold_students.parquet", "wrong")

    def test_loader_rejects_missing_required_columns(self):
        self.save()
        with self.assertRaises(BundleError):
            load_table(self.root, "gold_students", "test-a")

    def test_source_bundle_is_valid_and_preserves_sentinel(self):
        bundle = ROOT / "artifacts/current"
        manifest = read_manifest(bundle)
        frame = load_table(bundle, "gold_students", manifest["bundle_id"])
        self.assertEqual(len(frame), 32593)
        self.assertTrue(frame.record_key.is_unique)
        self.assertTrue(frame.mid_avg_score.eq(-1).any())
        schema = load_feature_schema(bundle, manifest["bundle_id"])
        self.assertEqual(len(schema["feature_order"]), 12)

    def test_duplicate_keys_rejected_and_bundle_change_refreshes_cache(self):
        source = ROOT / "artifacts/current"
        mf = read_manifest(source)
        gold = load_table(source, "gold_students", mf["bundle_id"]).iloc[:1].copy()
        self.frame = pd.concat([gold, gold], ignore_index=True)
        self.save()
        with self.assertRaises(BundleError):
            load_table(self.root, "gold_students", "test-a")
        self.frame = gold.copy()
        self.manifest["bundle_id"] = "test-b"
        self.save()
        self.assertEqual(len(load_table(self.root, "gold_students", "test-b")), 1)


if __name__ == "__main__":
    unittest.main()
