"""Portable unit tests for proper crossings, baseline flags and topology."""

import unittest

import numpy as np

from mesh_audit import screen, topology


class TestMesh(unittest.TestCase):
    def test_crossing_and_gaps(self):
        f = np.array([[0, 1, 2], [3, 4, 5]])
        a = np.array([[0.0, 0.0, 0.0], [0.02, 0.0, 0.0], [0.0, 0.02, 0.0]])
        b = np.array(
            [[0.002, 0.002, -0.005], [0.002, 0.002, 0.003], [0.013, 0.004, 0.003]]
        )
        crossed = np.r_[a, b]
        almost = np.r_[a, b + [0, 0, 0.006]]
        apart = np.r_[a, b + [0, 0, 0.012]]
        clip = screen(np.stack((almost, almost, crossed, apart)), f)
        np.testing.assert_array_equal(
            clip[:, :4], [[0, 0, 0, 0], [0, 0, 0, 0], [1, 1, 0, 1], [0, 0, 0, 0]]
        )
        distant = screen(np.stack((apart, apart, crossed)), f)
        np.testing.assert_array_equal(distant[-1, :4], [1, 1, 1, 1])
        old = screen(np.stack((crossed, apart, crossed)), f)
        np.testing.assert_array_equal(old[-1, :4], [1, 0, 0, 1])
        settled = screen(np.stack((apart, crossed, crossed)), f)
        np.testing.assert_array_equal(settled[-1, :4], [1, 0, 1, 1])
        f[1, 2] = 0
        self.assertEqual(screen(crossed[None], f)[0, 0], 0)

    def test_tetra(self):
        v = np.array(
            [[0.0, 0.0, 0.0], [1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]]
        )
        f = np.array([[1, 2, 3], [0, 2, 1], [0, 1, 3], [0, 3, 2]])
        self.assertEqual(topology(f, 4)["closed"], 1)
        self.assertEqual(topology(f[:-1], 4)["closed"], 0)
        self.assertEqual(topology(np.r_[f, f[:1]], 4)["closed"], 0)
        self.assertEqual(topology(f, 5)["closed"], 0)
        m = screen(np.stack([v, v + 1.0, 2 * v]), f)
        np.testing.assert_allclose(m[:, 4], [1 / 6, 1 / 6, 8 / 6])
        self.assertFalse(m[:, :4].any())


if __name__ == "__main__":
    unittest.main()
