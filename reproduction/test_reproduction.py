"""Regression tests for the numerical cache and the paired decision analysis."""
import unittest

import numpy as np
import pandas as pd

from contacts import DATA, choose, distances, holm, signflip
from run import reproduce


class DecisionRules(unittest.TestCase):
    def test_ties_use_centrality_then_index(self):
        s = np.array([[1, 1, 1, 1, 1], [0, 1, 0, 1, 0], [1, 0, 0, 0, 1]])
        np.testing.assert_array_equal(choose(s), [2, 1, 0])

    def test_distance_scale_and_policy(self):
        xyz = np.zeros((1, 5, 3))
        xyz[0, :, 0] = np.arange(5)
        d = distances(xyz, xyz[:, 2])
        np.testing.assert_allclose(d, [[0.25, 0.0625, 0.0, 0.0625, 0.25]])
        np.testing.assert_allclose(d, distances(3 * xyz, 3 * xyz[:, 2]))
        self.assertEqual(choose(np.array([[0, 1, 0, 0, 0]]) - d).item(), 1)

    def test_scan_statistics(self):
        self.assertEqual(signflip([1, 1, 1, 0]), 0.25)
        self.assertEqual(signflip([-1, 0, 1]), 1.0)
        p = pd.Series([0.5, 0.01, 0.05])
        np.testing.assert_allclose(holm(p).reindex(p.index), [0.5, 0.03, 0.1])


class Reproduction(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tables, cls.primary, cls.policy = reproduce()

    def test_coverage_and_separation(self):
        dev = pd.read_csv(DATA / "development.csv")
        self.assertEqual((dev.k.nunique(), dev.category.nunique()), (20, 10))
        self.assertEqual((dev.demo_j >= 0).sum(), 32)
        self.assertTrue(set(dev.category).isdisjoint(self.primary.category))
        self.assertEqual(len(self.primary), 50400)
        self.assertEqual(len(self.policy), 21600)
        self.assertEqual(self.primary.k.nunique(), 30)
        self.assertEqual(self.primary[self.primary.alt == 0].query("ratio == 10").k.nunique(), 30)
        self.assertEqual(self.tables["donors"].k.nunique(), 30)
        self.assertTrue((self.tables["donors"].k != self.tables["donors"].donor).all())

    def test_main_table(self):
        main = self.tables["main"].set_index("input")
        self.assertEqual(len(main), 13)
        np.testing.assert_allclose(main.loc["GDWS"], [78.9, 6.5, 56.1, 77.8, 6.9, 59.4, 78.3, 6.5, 58.9])
        np.testing.assert_allclose(main.loc[["GA", "GF", "GS"], "decoder_carry"], [65.6, 63.9, 83.9])
        vis = self.tables["visual_paired"].dropna(subset=["holm"])
        self.assertEqual(len(vis), 6)
        np.testing.assert_allclose(vis.holm, [0.00390625, 0.001953125] + [0.0078125] * 4)

    def test_score_ablation(self):
        rows = self.tables["policy"].set_index(["batch", "backend", "method"])
        expected = {
            ("primary", "dp3", "H"): (110, 86),
            ("primary", "dp3", "H_score"): (140, 107),
            ("primary", "act", "H"): (117, 95),
            ("primary", "act", "H_score"): (141, 106),
            ("primary", "dp3", "center_score"): (138, 102),
            ("primary", "dp3", "logistic"): (144, 105),
            ("4x_both", "act", "H_score"): (321, 250),
            ("4x_both", "dp3", "logistic"): (333, 285),
        }
        for idx, counts in expected.items():
            row = rows.loc[idx]
            self.assertEqual((row.carries, row.deliveries), counts)
        paired = self.tables["policy_paired"].dropna(subset=["holm16"])
        self.assertEqual(len(paired), 16)
        subset = paired[(paired.reference == "H") & (paired.endpoint == "local")]
        self.assertEqual(subset.net.tolist(), [30, 24])
        np.testing.assert_allclose(subset.holm16, [0.001953125, 0.05859375])


if __name__ == "__main__":
    unittest.main()
