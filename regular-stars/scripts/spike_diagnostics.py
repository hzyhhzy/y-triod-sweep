"""Compare timing backtracking and boundary sharpness for n = 4, 5, 6.

This is a finite-resolution diagnostic, not an optimality or fractal-dimension
proof. All three committed candidates use rays of length one.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from search_equal_rays import swept_geometry


ROOT = Path(__file__).resolve().parent.parent
CANDIDATES = {
    4: ROOT / "n4-cross" / "candidate_unit_rays.json",
    5: ROOT / "n5" / "candidate_unit_rays.json",
    6: ROOT / "n6" / "candidate_unit_rays.json",
}


def exterior_coordinates(geometry) -> np.ndarray:
    polygon = geometry if geometry.geom_type == "Polygon" else max(geometry.geoms, key=lambda item: item.area)
    return np.asarray(polygon.exterior.coords, dtype=float)


def resample_closed(points: np.ndarray, count: int = 32768) -> np.ndarray:
    points = np.asarray(points, dtype=float)
    if np.linalg.norm(points[0] - points[-1]) > 1e-12:
        points = np.vstack((points, points[0]))
    delta = np.diff(points, axis=0)
    lengths = np.linalg.norm(delta, axis=1)
    keep = lengths > 1e-15
    starts, delta, lengths = points[:-1][keep], delta[keep], lengths[keep]
    cumulative = np.r_[0.0, np.cumsum(lengths)]
    target = np.arange(count, dtype=float) * cumulative[-1] / count
    index = np.minimum(np.searchsorted(cumulative, target, side="right") - 1, len(lengths) - 1)
    alpha = (target - cumulative[index]) / lengths[index]
    return starts[index] + alpha[:, None] * delta[index]


def circular_components(mask: np.ndarray) -> int:
    if not np.any(mask):
        return 0
    if np.all(mask):
        return 1
    return int(np.count_nonzero(mask & ~np.roll(mask, 1)))


def sharpness(points: np.ndarray, offset: int = 8) -> dict:
    path = resample_closed(points)
    before = path - np.roll(path, offset, axis=0)
    after = np.roll(path, -offset, axis=0) - path
    cross = before[:, 0] * after[:, 1] - before[:, 1] * after[:, 0]
    dot = np.einsum("ij,ij->i", before, after)
    turns = np.abs(np.arctan2(cross, dot))
    return {
        "maximum_turn_radians": float(turns.max()),
        "features_above_0.05_radians": circular_components(turns > 0.05),
        "features_above_0.15_radians": circular_components(turns > 0.15),
        "features_above_0.40_radians": circular_components(turns > 0.40),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--q", type=int, default=128)
    parser.add_argument("--output", type=Path, default=ROOT / "spike_diagnostics.json")
    args = parser.parse_args()

    rows = {}
    for n, path in CANDIDATES.items():
        raw = json.loads(path.read_text(encoding="utf-8"))
        base = np.asarray([complex(*point) for point in raw["sector_knots_re_im"]])
        fractions = np.asarray(raw["sector_orientation_fractions"], dtype=float)
        if abs(float(raw["arm_length"]) - 1.0) > 1e-12:
            raise ValueError(f"{path} is not normalized to unit rays")
        geometry = swept_geometry(base, fractions, n, args.q, arm_length=1.0)
        increments = np.diff(fractions)
        rows[str(n)] = {
            "candidate": path.relative_to(ROOT).as_posix(),
            "area_at_q": float(geometry.area),
            "minimum_orientation_increment": float(increments.min()),
            "negative_orientation_intervals": int(np.count_nonzero(increments < 0.0)),
            **sharpness(exterior_coordinates(geometry)),
        }

    payload = {
        "status": "finite-resolution morphology diagnostic; not an optimality proof",
        "ray_length": 1.0,
        "q": args.q,
        "candidates": rows,
    }
    args.output.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
