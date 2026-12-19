"""Small analytic tests. The real mesh check uses calibrate.py --verify SCAN."""
import unittest

import numpy as np

from calibrate import reference_row
from probes import probe, spring_constants, weights


class DirectResponse(unittest.TestCase):
    def test_two_patches_three_parallel_springs(self):
        base = np.array([[0., 0., 0.], [0.01, 0., 0.], [0., 0., 0.01]])
        vertices = np.vstack([base, base + [0., 0.03, 0.]])
        ids = np.arange(6).reshape(2, 3)
        tips = vertices[ids].mean(1)
        c, residual = probe(vertices, ids.T, np.full(3, 100.), ids, tips)
        self.assertAlmostEqual(c, 1000 / 300, places=10)
        self.assertEqual(residual, 0.)

    def test_station_weights(self):
        probes = np.arange(36).reshape(6, 2, 3) * 0.001
        points = np.array([[0., 0., 0.], [0.1, -0.1, 0.]])
        w = weights(points, probes)
        np.testing.assert_allclose(w.sum(1), 1.)
        np.testing.assert_allclose(w, weights(points, probes[:, ::-1]))

    def test_material_intervention(self):
        g = dict(vertices=np.array([[-1., 0., 0.], [0., 0., 0.], [1., 0., 0.]]),
                 edge_ids=np.array([[0, 1], [1, 2]]), edge_types=["wall", "wall"])
        for ratio in (4, 10):
            left = spring_constants(g, "L", ratio)
            right = spring_constants(g, "R", ratio)
            np.testing.assert_allclose(left, right[::-1])
            self.assertAlmostEqual(left[0] / left[1], ratio)

    def test_cache_mapping(self):
        self.assertEqual(reference_row("apricot-1", "R", 10), 1)
        self.assertEqual(reference_row("endive-1", "L", 10), 40)
        self.assertEqual(reference_row("endive-2", "R", 4), 163)
        with self.assertRaises(ValueError):
            reference_row("apricot-1", "R", 4)


if __name__ == "__main__":
    unittest.main()
