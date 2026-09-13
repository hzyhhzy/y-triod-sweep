"""Regression checks for diagnostics; not a theorem/certificate verifier."""
import json
import unittest
from pathlib import Path

import numpy as np

import diagnose

ROOT = Path(__file__).resolve().parent


class StructureChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = json.loads((ROOT / "diagnostics.json").read_text(encoding="utf-8"))
        cls.tangents = json.loads((ROOT / "tangents.json").read_text(encoding="utf-8"))

    def test_stable_finite_sharp_corner_counts(self):
        expected = {3: 16, 4: 25, 5: 0, 6: 14}
        for row in self.report["rows"]:
            self.assertEqual([r["q"] for r in row["resolutions"]], [64, 128, 256])
            for r in row["resolutions"]:
                self.assertEqual(r["convex_corners_below_degrees"]["30"], expected[row["n"]])
                self.assertEqual(r["sharp_corners_below_30_degrees_at_joint_endpoints_1e_8"], expected[row["n"]])

    def test_holes_are_tiny_and_unstable_not_fractal_evidence(self):
        for row in self.report["rows"]:
            lengths = [r["exterior_length_only"] for r in row["resolutions"]]
            self.assertLess(max(lengths) - min(lengths), 3e-7)
            for r in row["resolutions"]:
                self.assertLess(r["total_hole_area"], 2e-12)
                self.assertTrue(all(b["holes"] == 0 for b in r["tiny_buffer_diagnostic_not_a_replacement_sweep"]))

    def test_exact_midpoint_subdivision(self):
        for n, source in diagnose.SOURCES.items():
            raw, z, f = diagnose.geo.load(source)
            zz, ff = diagnose.midpoint_split(z, f, raw["symmetry_order"])
            c, a = diagnose.full_nodes(raw, z, f)
            cc, aa = diagnose.full_nodes(raw, zz, ff)
            s = np.linspace(0, 1, 977)
            def interpolate(values):
                u = np.linspace(0, 1, len(values))
                return np.interp(s, u, values.real) + 1j * np.interp(s, u, values.imag)
            self.assertLess(np.max(abs(interpolate(c) - interpolate(cc))), 2e-14)
            self.assertLess(np.max(abs(interpolate(a) - interpolate(aa))), 2e-14)
        for row in self.report["rows"]:
            self.assertLess(row["same_motion_midpoint_split"]["symmetric_difference_from_unsplit_q256"], 3e-12)

    def test_tangent_cones_match_detected_openings(self):
        for row in self.tangents["rows"]:
            if row["n"] == 5:
                continue
            angle = float(row["tangent_opening_degrees_40_digits"])
            cone = float(row["three_direction_cone_degrees_40_digits"])
            self.assertGreater(angle, 0)
            self.assertLess(angle, 30)
            self.assertAlmostEqual(angle, cone, places=12)
            for r in row["minimum_chord_opening_by_q"]:
                self.assertLess(abs(r["degrees"] - angle), .0001)


if __name__ == "__main__":
    unittest.main()
