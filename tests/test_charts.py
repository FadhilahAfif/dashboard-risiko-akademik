import unittest
import numpy as np
import pandas as pd
from dashboard.charts import (weekly_activity_chart, risk_chart, score_histogram,
    score_boxplot, fairness_chart)
from dashboard.metrics import weekly_trend


class ChartTests(unittest.TestCase):
    def test_weekly_chart_keeps_gaps_and_cutoff(self):
        trend = weekly_trend(pd.DataFrame({"week": [0, 2], "final_result": ["Pass"] * 2,
            "id_student": [1, 1], "total_clicks": [10, 20]}))
        fig = weekly_activity_chart(trend)
        self.assertFalse(fig.data[0].connectgaps)
        self.assertTrue(np.isnan(fig.data[0].y[1]))
        self.assertEqual(fig.layout.shapes[0].x0, 13)

    def test_distribution_has_fixed_bins_and_outcome_order(self):
        scores = pd.DataFrame({"mid_avg_score": [0, 100], "final_result": ["Pass", "Fail"]})
        hist = score_histogram(scores)
        self.assertIsNotNone(hist.data[0].y)
        self.assertEqual(sum(hist.data[0].y), 2)
        self.assertEqual(tuple(hist.layout.xaxis.range), (0, 100))
        box = score_boxplot(scores)
        self.assertEqual(tuple(box.layout.xaxis.categoryarray), ("Distinction", "Pass", "Fail", "Withdrawn"))

    def test_histogram_counts_zero_bin_boundary_and_perfect_score(self):
        fig = score_histogram(pd.DataFrame({"mid_avg_score": [0., 5., 100.]}))
        self.assertIsNotNone(fig.data[0].y, "Histogram harus menyediakan hitungan bin yang dapat diverifikasi")
        counts = list(fig.data[0].y)
        self.assertEqual(len(counts), 20)
        self.assertEqual(sum(counts), 3)
        self.assertEqual((counts[0], counts[1], counts[-1]), (1, 1, 1))

    def test_risk_axis_uses_full_percentage_and_hover_denominator(self):
        fig = risk_chart(pd.DataFrame({"code_module": ["AAA"], "n_records": [100],
                                      "n_at_risk": [30], "pct_at_risk": [30.]}))
        self.assertEqual(tuple(fig.layout.xaxis.range), (0, 100))
        self.assertIn("customdata", fig.data[0].hovertemplate)

    def test_missing_eod_remains_missing_and_threshold_is_visible(self):
        frame = pd.DataFrame({"scenario_id": ["holdout_a", "temporal_b"],
            "attribute": ["jenis_kelamin"] * 2, "eod": [np.nan, .05]})
        fig = fairness_chart(frame)
        self.assertTrue(np.isnan(fig.data[0].y[0]))
        self.assertEqual(fig.layout.shapes[0].y0, .05)


if __name__ == "__main__":
    unittest.main()
