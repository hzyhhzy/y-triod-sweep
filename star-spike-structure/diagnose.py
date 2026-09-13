"""Finite-scale diagnostics for spikes in fixed regular-star motions.

Refines the boundary evaluator, NOT the motion. Counts are diagnostics and
cannot prove optimality or fractality. All source candidates stay untouched.
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import shapely
from scipy.spatial import cKDTree
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parent
WORK = ROOT.parent
sys.path.insert(0, str(WORK / "multi-shape-envelope-search"))
import geometry as geo

SOURCES = {
    3: WORK / "multi-shape-envelope-search/retained/rays3.json",
    4: WORK / "n4-envelope-search/joint40_from20.json",
    5: WORK / "multi-shape-envelope-search/retained/rays5.json",
    6: WORK / "multi-shape-envelope-search/retained/rays6.json",
}


def polygons(g):
    if g.geom_type == "Polygon":
        return [g]
    return [p for part in getattr(g, "geoms", []) for p in polygons(part)]


def full_nodes(raw, z, f):
    n = raw["n_arms"]; sym = raw["symmetry_order"]
    om = np.exp(-2j * np.pi / sym); delta = 2 * np.pi / (n * sym)
    c = np.r_[np.concatenate([z * om**k for k in range(sym)]), z[0]]
    a = np.r_[np.concatenate([(f[:-1] + k) * delta for k in range(sym)]), 2 * np.pi / n]
    return c, a


def angle_between(a, b):
    if abs(a) < 1e-20 or abs(b) < 1e-20:
        return None
    return float(abs(np.angle(b / a)) * 180 / np.pi)


def source_analysis(raw, z, f):
    c, a = full_nodes(raw, z, f)
    n = raw["n_arms"]; dc = np.diff(c); da = np.diff(a)
    u = np.exp(1j * (a[:-1, None] + 2 * np.pi * np.arange(n)[None, :] / n))
    tips = c[:-1, None] + u
    tree = cKDTree(np.column_stack((tips.real.ravel(), tips.imag.ravel())))
    # Every PL ray map is analytic on a compact parameter rectangle.
    # Interior critical-envelope cusp candidates satisfy dc dot u = 0.
    cusp_candidates = []
    for j in range(len(z)):
        for arm in range(n):
            if abs(da[j]) < 1e-15 or abs(dc[j]) < 1e-15:
                continue
            start = a[j] + 2 * np.pi * arm / n
            lo, hi = sorted((start, start + da[j]))
            phase = np.angle(dc[j]) + np.pi / 2
            for k in range(math.ceil((lo - phase) / np.pi), math.floor((hi - phase) / np.pi) + 1):
                theta = phase + k * np.pi
                t = (theta - start) / da[j]
                radius = float(np.imag(np.conj(dc[j]) * np.exp(1j * theta)) / da[j])
                if 1e-12 < t < 1 - 1e-12 and 0 < radius < 1:
                    point = c[j] + t * dc[j] + radius * np.exp(1j * theta)
                    cusp_candidates.append({"interval": j, "arm": arm, "t": float(t), "radius": radius,
                                            "point": [float(point.real), float(point.imag)]})
    return c, a, dc, da, u, tree, cusp_candidates


def boundary_metrics(g, raw, source):
    c, a, dc, da, u, tree, cusp_candidates = source
    n = raw["n_arms"]
    samples = []
    for poly in polygons(shapely.orient_polygons(g)):
        p = np.asarray(poly.exterior.coords)[:-1]
        z = p[:, 0] + 1j * p[:, 1]
        incoming = z - np.roll(z, 1)
        outgoing = np.roll(z, -1) - z
        lengths = np.minimum(abs(incoming), abs(outgoing))
        turn = np.angle(outgoing / np.where(abs(incoming) > 0, incoming, 1))
        opening = 180 - turn * 180 / np.pi
        mask = (opening < 30) & (turn > 0) & (lengths > 1e-9)
        for index in np.flatnonzero(mask):
            point = p[index]
            distance, endpoint = tree.query(point)
            interval, arm = divmod(int(endpoint), n)
            direction = u[interval, arm]
            prev_velocity = dc[interval - 1] + 1j * da[interval - 1] * direction
            next_velocity = dc[interval] + 1j * da[interval] * direction
            possible = {
                "previous_endpoint_vs_next_endpoint": angle_between(-prev_velocity, next_velocity),
                "inward_ray_vs_previous_endpoint": angle_between(-direction, -prev_velocity),
                "inward_ray_vs_next_endpoint": angle_between(-direction, next_velocity),
            }
            match = min((key for key in possible if possible[key] is not None),
                        key=lambda key: abs(possible[key] - opening[index]))
            samples.append({"point": point.tolist(), "opening_degrees_chord": float(opening[index]),
                            "adjacent_edge_min_length": float(lengths[index]),
                            "nearest_joint_endpoint_distance": float(distance),
                            "joint": interval, "arm": arm,
                            "closest_joint_tangent_pair": match,
                            "joint_tangent_opening_degrees": possible[match]})
    samples.sort(key=lambda v: v["opening_degrees_chord"])
    counts = {str(angle): sum(p["opening_degrees_chord"] < angle for p in samples)
              for angle in (30, 10, 1, .1, .01, .001)}
    cusp_rows = [{**row, "distance_to_boundary": float(shapely.distance(shapely.Point(row["point"]), g.boundary))}
                 for row in cusp_candidates]
    hole_polygons = [shapely.Polygon(r) for p in polygons(g) for r in p.interiors]
    buffered = []
    for radius in (1e-10, 1e-9, 1e-8):
        b = g.buffer(radius, quad_segs=8)
        buffered.append({"radius": radius, "area_increment": float(b.area - g.area),
                         "boundary_length": float(b.length), "holes": sum(len(p.interiors) for p in polygons(b))})
    return {
        "area": float(g.area), "boundary_length": float(g.length),
        "exterior_length_only": float(sum(p.exterior.length for p in polygons(g))),
        "total_hole_area": float(sum(h.area for h in hole_polygons)),
        "maximum_hole_area": float(max((h.area for h in hole_polygons), default=0)),
        "tiny_buffer_diagnostic_not_a_replacement_sweep": buffered,
        "polygon_components": len(polygons(g)), "holes": sum(len(p.interiors) for p in polygons(g)),
        "vertices": int(shapely.get_num_coordinates(g)),
        "convex_corners_below_degrees": counts,
        "sharp_corners_below_30_degrees_at_joint_endpoints_1e_8": sum(v["nearest_joint_endpoint_distance"] < 1e-8 for v in samples),
        "sharpest": samples[:50],
        "interior_fold_cusp_candidates_first_sector": cusp_rows,
    }


def midpoint_split(z, f, symmetry):
    end = np.r_[z, np.exp(-2j * np.pi / symmetry) * z[0]]
    zz = np.empty(2 * len(z), complex)
    zz[::2] = z; zz[1::2] = (end[:-1] + end[1:]) / 2
    ff = np.empty(2 * len(z) + 1)
    ff[::2] = f; ff[1::2] = (f[:-1] + f[1:]) / 2
    return zz, ff


def main():
    threadpool_limits(1)
    output = {"status": "NUMERICAL_DIAGNOSTICS; fixed motions, no fractal-dimension inference",
              "units": "arm length 1", "rows": []}
    for n, path in SOURCES.items():
        raw, z, f = geo.load(path)
        report = {"n": n, "candidate": str(path.relative_to(WORK)), "knots_per_sector": len(z),
                  "negative_angle_intervals_per_sector": int(np.sum(np.diff(f) < 0)), "resolutions": []}
        source = source_analysis(raw, z, f)
        for q in (64, 128, 256):
            started = time.perf_counter()
            g = geo.geometry(raw, z, f, q)
            row = {"q": q, **boundary_metrics(g, raw, source), "seconds": time.perf_counter() - started}
            report["resolutions"].append(row)
            print(json.dumps({"n": n, **{k:v for k,v in row.items() if k not in ("sharpest", "interior_fold_cusp_candidates_first_sector")}}), flush=True)
        zz, ff = midpoint_split(z, f, raw["symmetry_order"])
        same_motion = geo.geometry(raw, zz, ff, 128)
        report["same_motion_midpoint_split"] = {
            "m": len(zz), "q": 128, "area": float(same_motion.area),
            "boundary_length": float(same_motion.length),
            "symmetric_difference_from_unsplit_q256": float(g.symmetric_difference(same_motion).area),
        }
        output["rows"].append(report)
        (ROOT / "diagnostics.json").write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"saved": str(ROOT / "diagnostics.json")}), flush=True)


if __name__ == "__main__":
    main()
