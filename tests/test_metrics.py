import unittest
import pandas as pd

from dashboard.metrics import (filter_oulad, overview_metrics, risk_by_module,
    weekly_trend, valid_assessment_scores, uci_payment_composition)


class MetricsTests(unittest.TestCase):
    def setUp(self):
        self.gold = pd.DataFrame({"code_module": ["AAA"] + ["BBB"] * 9,
            "code_presentation": ["2013B"] * 10, "id_student": range(10),
            "at_risk": [1] + [0] * 9, "has_lms_activity": [1] * 10,
            "mid_avg_score": [-1, 0, 80] + [50] * 7})

    def test_total_risk_uses_records_not_average_of_module_percentages(self):
        self.assertEqual(overview_metrics(self.gold)["risk_rate"], 10.)
        self.assertEqual(risk_by_module(self.gold).n_at_risk.sum(), 1)

    def test_empty_selection_is_empty_and_rate_is_unavailable(self):
        filtered = filter_oulad(self.gold, [], ["2013B"])
        self.assertTrue(filtered.empty)
        self.assertIsNone(overview_metrics(filtered)["risk_rate"])

    def test_filters_intersect_without_mutating_source(self):
        result = filter_oulad(self.gold, ["AAA"], ["2013B"])
        self.assertEqual(len(result), 1)
        self.assertEqual(len(self.gold), 10)
        self.assertTrue(filter_oulad(self.gold, ["AAA"], ["2014J"]).empty)

    def test_missing_score_is_excluded_but_zero_is_valid(self):
        result = valid_assessment_scores(self.gold.iloc[:3])
        self.assertEqual(result.mid_avg_score.tolist(), [0, 80])
        self.assertEqual(result.mid_avg_score.mean(), 40)

    def test_weekly_denominator_deduplicates_student_across_modules(self):
        frame = pd.DataFrame({"week": [0, 0], "final_result": ["Pass", "Pass"],
                              "id_student": [1, 1], "total_clicks": [10, 20]})
        result = weekly_trend(frame)
        first = result.query("week == 0").iloc[0]
        self.assertEqual(first.active_students, 1)
        self.assertEqual(first.clicks_per_active_student, 30.)
        self.assertTrue(pd.isna(result.query("week == 1").iloc[0].clicks_per_active_student))

    def test_payment_percentages_sum_within_group_and_include_zero_categories(self):
        frame = pd.DataFrame({"Tuition fees up to date": [0, 0, 1],
                              "Target": ["Dropout", "Graduate", "Graduate"]})
        result = uci_payment_composition(frame)
        self.assertEqual(result.groupby("payment_status").pct_within_payment.sum().tolist(), [100., 100.])
        self.assertEqual(len(result), 6)


if __name__ == "__main__":
    unittest.main()
