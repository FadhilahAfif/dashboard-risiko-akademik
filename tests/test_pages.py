import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import pandas as pd
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]


class PageTests(unittest.TestCase):
    def app(self):
        app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=25).run()
        self.assertFalse(app.exception)
        return app

    def test_overview_six_charts_and_empty_filter_reset(self):
        app = self.app()
        self.assertEqual(len(app.get("plotly_chart")), 6)
        self.assertEqual(app.metric[0].value, "32.593")
        app.multiselect(key="_filter_modules").set_value([]).run()
        self.assertFalse(app.exception)
        self.assertEqual(app.metric[0].value, "0")
        self.assertTrue(app.info)
        app.button(key="reset_filters").click().run()
        self.assertEqual(app.metric[0].value, "32.593")

    def test_filters_survive_navigation_without_changing_other_sources(self):
        app = self.app()
        app.multiselect(key="_filter_modules").set_value(["AAA"]).run()
        self.assertEqual(app.metric[0].value, "748")
        app.switch_page("app_pages/eksplorasi.py").run()
        app.radio(key="source_choice").set_value("UCI").run()
        self.assertFalse(app.exception)
        self.assertEqual(app.metric[0].value, "4.424")
        app.radio(key="source_choice").set_value("Helpdesk").run()
        self.assertEqual(app.metric[0].value, "273")
        app.switch_page("app_pages/evaluasi.py").run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.get("plotly_chart")), 7)
        app.switch_page("app_pages/ringkasan.py").run()
        self.assertEqual(app.metric[0].value, "748")
        source_text = next(item.value for item in app.markdown if "mahasiswa unik" in item.value)
        self.assertIn("748 catatan", source_text)

    def test_prediction_submit_edit_hidden_feature_and_reset(self):
        reference = pd.read_parquet(ROOT / "artifacts/current/data/prediction_reference.parquet")
        row = reference.query("mid_submitted_count > 0 and mid_avg_score > 0").iloc[0]
        app = self.app().switch_page("app_pages/prediksi.py").run()
        self.assertFalse(app.exception)
        app.selectbox(key="prediction_record").select(row.record_key).run()
        app.button(key="predict_submit").click().run()
        self.assertFalse(app.exception)
        result = app.session_state["prediction_result"]
        self.assertEqual(result["predicted_class"], int(row.y_pred))
        self.assertAlmostEqual(result["risk_score"], float(row.risk_score), places=6)
        changed_credits = int(row.studied_credits) + 30
        app.number_input(key="f_studied_credits").set_value(changed_credits)
        app.button(key="predict_submit").click().run()
        self.assertEqual(app.session_state["prediction_snapshot"]["studied_credits"], changed_credits)
        app.button(key="reset_prediction").click().run()
        self.assertIsNone(app.session_state["prediction_result"])
        self.assertEqual(app.number_input(key="f_studied_credits").value, int(row.studied_credits))

    def test_missing_model_disables_prediction_only(self):
        import dashboard.ui as ui
        with tempfile.TemporaryDirectory() as folder:
            bundle = Path(folder) / "bundle"
            shutil.copytree(ROOT / "artifacts/current", bundle)
            (bundle / "models/xgboost.ubj").unlink()
            with patch.object(ui, "BUNDLE_DIR", bundle):
                app = self.app()
                self.assertEqual(len(app.get("plotly_chart")), 6)
                app.switch_page("app_pages/prediksi.py").run()
                self.assertFalse(app.exception)
                self.assertTrue(app.error)

    def test_invalid_submit_clears_old_result_and_no_assessment_maps_sentinel(self):
        app = self.app().switch_page("app_pages/prediksi.py").run()
        app.button(key="predict_submit").click().run()
        self.assertIsNotNone(app.session_state["prediction_result"])
        app.number_input(key="f_mid_total_clicks").set_value(0)
        app.number_input(key="f_mid_active_days").set_value(5)
        app.button(key="predict_submit").click().run()
        self.assertTrue(app.error)
        self.assertIsNone(app.session_state["prediction_result"])
        app.button(key="reset_prediction").click().run()
        app.checkbox(key="no_assessment").set_value(True)
        app.button(key="predict_submit").click().run()
        self.assertFalse(app.exception)
        self.assertEqual(app.session_state["prediction_snapshot"]["mid_avg_score"], -1.)
        self.assertEqual(app.session_state["prediction_snapshot"]["mid_submitted_count"], 0)

    def test_optional_source_metadata_does_not_crash_or_fabricate_zero(self):
        import json
        import dashboard.ui as ui
        with tempfile.TemporaryDirectory() as folder:
            bundle = Path(folder) / "bundle"
            shutil.copytree(ROOT / "artifacts/current", bundle)
            manifest_path = bundle / "manifest.json"
            manifest = json.loads(manifest_path.read_text())
            for field in ["exported_at", "source_counts", "quality"]:
                manifest.pop(field, None)
            manifest["bundle_id"] += "-missing-optional-metadata"
            manifest_path.write_text(json.dumps(manifest))
            with patch.object(ui, "BUNDLE_DIR", bundle):
                app = self.app()
                text = " ".join(item.value for item in app.markdown)
                self.assertIn("tidak tersedia", text)
                self.assertNotIn("Log LMS seluruh sumber: 0", text)

    def test_revision_sources_and_evaluation_controls(self):
        app = self.app().switch_page("app_pages/eksplorasi.py").run()
        self.assertEqual(len(app.get("plotly_chart")), 3)
        for value in ["kelompok_usia", "tingkat_kemiskinan_wilayah"]:
            app.selectbox(key="eda_group").select(value).run()
            self.assertFalse(app.exception)
        app.radio(key="source_choice").set_value("UCI").run()
        self.assertEqual(len(app.get("plotly_chart")), 3)
        app.switch_page("app_pages/evaluasi.py").run()
        self.assertEqual([tab.label for tab in app.tabs], ["Performa", "Kesalahan prediksi", "Keadilan", "Pengaruh fitur"])
        app.selectbox(key="gap_metric").select("recall").run()
        app.selectbox(key="fairness_attribute").select("tingkat_kemiskinan_wilayah").run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.get("plotly_chart")), 7)


if __name__ == "__main__":
    unittest.main()
