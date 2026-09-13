"""Finite-resolution polygon-union evaluator for arbitrary Y-triod candidates.

This is an independent numerical topology check for optimisation trials.  It
is intentionally not presented as a rigorous continuous-time certificate.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / ".tmp_shapely"))
import shapely  # noqa: E402


def expand(base: np.ndarray) -> np.ndarray:
    reflected = np.column_stack((-base[-2::-1, 1], -base[-2::-1, 0]))
    wedge = np.vstack((base, reflected))
    z = wedge[:-1, 0] + 1j * wedge[:-1, 1]
    full = np.concatenate([(-1j) ** r * z for r in range(12)])
    return np.r_[full, full[0]]


def sampled_path(candidate: Path, n: int):
    raw = json.loads(candidate.read_text())
    base = np.asarray(raw["control_points_re_im"], dtype=float)
    knots = expand(base)
    segments = len(knots) - 1
    if n % segments:
        raise ValueError(f"n={n} is not divisible by {segments}")
    q = n // segments
    alpha = np.arange(q, dtype=float) / q
    c = ((1 - alpha[None, :]) * knots[:-1, None] + alpha[None, :] * knots[1:, None]).ravel()
    c = np.r_[c, knots[0]]
    if "sector_orientation_fractions_half" in raw:
        half = np.asarray(raw["sector_orientation_fractions_half"], dtype=float)
        if half.shape != (97,) or half[0] != 0.0 or half[-1] != 0.5:
            raise ValueError("variable timing requires 97 half-sector fractions from 0 to 1/2")
        sector = np.r_[half, 1.0 - half[-2::-1]]
        core = sector[:-1]
        knot_t = np.r_[np.concatenate([(r + core) * (math.pi / 6) for r in range(12)]), 2 * math.pi]
        t = ((1 - alpha[None, :]) * knot_t[:-1, None] + alpha[None, :] * knot_t[1:, None]).ravel()
        t = np.r_[t, knot_t[-1]]
    else:
        t = np.arange(n + 1, dtype=float) * (2 * math.pi / n)
    return c, t


def evaluate(candidate: Path, n: int, grid: float, batch_size: int):
    c, t = sampled_path(candidate, n)
    u = np.exp(1j * t)
    partials = []
    started = time.perf_counter()
    for start in range(0, n, batch_size):
        stop = min(n, start + batch_size)
        c0, c1 = c[start:stop], c[start + 1 : stop + 1]
        u0, u1 = u[start:stop], u[start + 1 : stop + 1]
        z = np.column_stack((c0, c0 + u0, c1 + u1, c1))
        xy = np.stack((z.real, z.imag), axis=-1)
        cells = shapely.convex_hull(shapely.multipoints(xy))
        partials.append(shapely.union_all(cells, grid_size=grid))
    while len(partials) > 1:
        partials = [
            shapely.union_all(partials[i : i + 16], grid_size=grid)
            for i in range(0, len(partials), 16)
        ]
    geom = partials[0]
    return {
        "candidate": str(candidate),
        "angular_intervals": n,
        "grid_size": grid,
        "area": float(shapely.area(geom)),
        "perimeter": float(shapely.length(geom)),
        "geom_type": geom.geom_type,
        "is_valid": bool(shapely.is_valid(geom)),
        "elapsed_seconds": time.perf_counter() - started,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("candidates", nargs="+", type=Path)
    parser.add_argument("--n", nargs="+", type=int, default=[18432])
    parser.add_argument("--grid", type=float, default=1e-12)
    parser.add_argument("--batch-size", type=int, default=8192)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    rows = []
    for candidate in args.candidates:
        for n in args.n:
            row = evaluate(candidate, n, args.grid, args.batch_size)
            rows.append(row)
            print(json.dumps(row, indent=2), flush=True)
    if args.output:
        args.output.write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
