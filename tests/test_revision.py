import unittest
from pathlib import Path
import numpy as np
import pandas as pd
from dashboard import charts, metrics

ROOT = Path(__file__).resolve().parents[1]


class RevisionTests(unittest.TestCase):
    def test_period_risk_preserves_missing_pairs_and_denominators(self):
        frame = pd.DataFrame(dict(code_module=['AAA','AAA','BBB'], code_presentation=['2013B','2013B','2014J'], at_risk=[1,0,1]))
        result = metrics.risk_by_period(frame)
        self.assertEqual(result.n_records.sum(), 3)
        figure = charts.period_risk_chart(result)
        self.assertTrue(np.isnan(np.asarray(figure.data[0].z, dtype=float)[0,1]))
        self.assertEqual(figure.data[0].customdata[0][0][0], 2)

    def test_uci_semesters_keep_zero_and_same_group_denominators(self):
        frame = pd.DataFrame({'Target':['Dropout','Dropout'], 'Curricular units 1st sem (grade)':[0,10], 'Curricular units 2nd sem (grade)':[0,20]})
        result = metrics.uci_semester_trend(frame)
        self.assertEqual(result.mean_grade.tolist(), [5,10])
        self.assertEqual(result.n_records.tolist(), [2,2])

    def test_subgroup_risk_is_weighted_with_sample_counts(self):
        frame=pd.DataFrame({'kelompok_usia':['A','A','B'], 'at_risk':[1,0,0]})
        result=metrics.risk_by_group(frame,'kelompok_usia')
        self.assertEqual(result.n_records.sum(),3)
        self.assertEqual(result.pct_at_risk.tolist(),[50,0])

    def test_confusion_matrix_accounts_for_every_reference_and_roc_auc_matches(self):
        ref=pd.read_parquet(ROOT/'artifacts/current/data/prediction_reference.parquet')
        matrix=charts.confusion_chart(ref)
        self.assertEqual(np.asarray(matrix.data[0].z).sum(),len(ref))
        roc=charts.roc_chart(ref)
        self.assertEqual((roc.data[0].x[0],roc.data[0].y[0]),(0,0))
        self.assertEqual((roc.data[0].x[-1],roc.data[0].y[-1]),(1,1))
        self.assertAlmostEqual(np.trapezoid(roc.data[0].y,roc.data[0].x),.9096423496268291,places=8)

    def test_payment_bars_are_horizontal_and_percentage_base_is_unchanged(self):
        frame=pd.DataFrame({'Tuition fees up to date':[0,1,1], 'Target':['Dropout','Graduate','Enrolled']})
        fig=charts.payment_chart(metrics.uci_payment_composition(frame))
        self.assertTrue(all(t.orientation=='h' for t in fig.data))
        self.assertEqual(tuple(fig.layout.xaxis.range),(0,100))
        self.assertTrue(all(t.width<=.4 for t in fig.data))

    def test_metric_gap_sign_and_ineligible_recall_are_honest(self):
        data=pd.DataFrame({'model_name':['XGBoost']*2,'scenario_id':['holdout_a','temporal_b'],'recall':[.7,.8]})
        fig=charts.model_gap_chart(data,'recall')
        self.assertAlmostEqual(fig.data[0].x[0],10)
        group=pd.DataFrame({'scenario_id':['holdout_a'],'subgroup':['A'],'tpr':[.9],'eligible':[False],'n_positive':[2],'tp':[2],'n_total':[3]})
        recall=charts.group_recall_chart(group)
        self.assertTrue(pd.isna(recall.data[0].x[0]))
