"""Evaluate joint tangent openings at 80 decimal working precision.

The formulas are analytic. The selected boundary-source pairing is a
numerical identification, not an interval-certified topology proof.
"""
import json
from pathlib import Path

import mpmath as mp

ROOT = Path(__file__).resolve().parent
mp.mp.dps = 80


def main():
    report = json.loads((ROOT / "diagnostics.json").read_text(encoding="utf-8"))
    results = []
    for row in report["rows"]:
        if not row["resolutions"][-1]["sharpest"]:
            results.append({"n": row["n"], "note": "No exterior opening below 30 degrees in this diagnostic."})
            continue
        tip = row["resolutions"][-1]["sharpest"][0]
        raw = json.loads((ROOT.parent / row["candidate"]).read_text(encoding="utf-8"), parse_float=mp.mpf)
        n, sym = raw["n_arms"], raw["symmetry_order"]
        z = [mp.mpc(*p) for p in raw["sector_knots_re_im"]]
        f = raw["sector_orientation_fractions"]
        omega = mp.exp(-2j * mp.pi / sym); delta = 2 * mp.pi / (n * sym)
        c = [zz * omega**k for k in range(sym) for zz in z] + [z[0]]
        a = [(ff + k) * delta for k in range(sym) for ff in f[:-1]] + [2 * mp.pi / n]
        dc = [b - aa for aa, b in zip(c, c[1:])]
        da = [b - aa for aa, b in zip(a, a[1:])]
        j, arm = tip["joint"], tip["arm"]
        u = mp.exp(1j * (a[j] + arm * 2 * mp.pi / n))
        vp = dc[j - 1] + 1j * da[j - 1] * u
        vn = dc[j] + 1j * da[j] * u
        pairs = {"previous_endpoint_vs_next_endpoint": (-vp, vn),
                 "inward_ray_vs_previous_endpoint": (-u, -vp),
                 "inward_ray_vs_next_endpoint": (-u, vn)}
        p, q = pairs[tip["closest_joint_tangent_pair"]]
        angle = abs(mp.arg(q / p)) * 180 / mp.pi
        directions = sorted(mp.arg(v) % (2 * mp.pi) for v in (-u, -vp, vn) if abs(v) > 0)
        gaps = [b - aa for aa, b in zip(directions, directions[1:] + [directions[0] + 2 * mp.pi])]
        cone = 2 * mp.pi - max(gaps)
        # When cone < pi, both incident swept sectors lie in this wedge;
        # the full union may still have other contributors, hence visibility
        # remains a separately checked numerical fact.
        results.append({"n": n, "joint": j, "arm": arm,
                        "source_pair": tip["closest_joint_tangent_pair"],
                        "tangent_opening_degrees_40_digits": mp.nstr(angle, 40),
                        "three_direction_cone_degrees_40_digits": mp.nstr(cone * 180 / mp.pi, 40),
                        "cone_is_acute": bool(cone < mp.pi / 2),
                        "wedge_width_over_axial_distance_limit": mp.nstr(2 * mp.tan(cone / 2), 30),
                        "minimum_chord_opening_by_q": [{"q": r["q"], "degrees": r["sharpest"][0]["opening_degrees_chord"]}
                                                       for r in row["resolutions"]],
                        "status": "80-digit evaluation of tangent formula; topology pairing is numerical"})
    output = {"working_decimal_digits": 80, "rows": results}
    (ROOT / "tangents.json").write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
