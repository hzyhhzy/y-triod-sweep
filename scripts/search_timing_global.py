"""Coarse cross-topology search for orientation backtracking.

The centre path is held fixed while the orientation at nine coarse knots of
the half-sector is varied.  Linear interpolation expands those values to the
97 stored half-sector knots.  Unlike ``optimize_timing.py``, the objective is
a fresh geometric union on every call, so visible-boundary topology may
change and the orientation is allowed to reverse.

This is an exploratory optimiser, not a certificate.  Promising candidates
must be re-evaluated at higher resolution and replayed analytically.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
from scipy.optimize import differential_evolution


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / ".tmp_shapely"))
from shapely import MultiPoint, union_all  # noqa: E402

from evaluate_polygon import expand  # noqa: E402


def cross(a: complex, b: complex) -> float:
    return a.real * b.imag - a.imag * b.real


def clamp01(x: float) -> float:
    return min(1.0, max(0.0, x))


def roots_between(t0: float, t1: float, v: complex, level: float) -> list[float]:
    radius = abs(v)
    if radius == 0 or level > radius:
        return []
    lo, hi = min(t0, t1), max(t0, t1)
    alpha = math.asin(max(-1.0, min(1.0, level / radius)))
    beta = math.atan2(v.imag, v.real)
    roots: list[float] = []
    for base in (beta + alpha, beta + math.pi - alpha):
        first = math.floor((lo - base) / (2 * math.pi)) - 1
        for k in range(first, first + 5):
            value = base + 2 * math.pi * k
            if lo + 1e-14 < value < hi - 1e-14:
                roots.append(value)
    return sorted(set(roots), reverse=t1 < t0)


class TimingObjective:
    def __init__(self, candidate: Path, coarse_intervals: int, subdivisions: int):
        self.raw = json.loads(candidate.read_text())
        base = np.asarray(self.raw["control_points_re_im"], dtype=float)
        self.knots = expand(base)
        self.npieces = len(self.knots) - 1
        self.coarse_intervals = coarse_intervals
        self.subdivisions = subdivisions
        self.coarse_s = np.linspace(0.0, 1.0, coarse_intervals + 1)
        self.fine_s = np.linspace(0.0, 1.0, 97)
        if "sector_orientation_fractions_half" in self.raw:
            baseline_half = np.asarray(self.raw["sector_orientation_fractions_half"], dtype=float)
        else:
            baseline_half = self.fine_s / 2
        self.baseline_coarse = np.interp(self.coarse_s, self.fine_s, baseline_half)
        self.calls = 0
        self.best = math.inf
        self.best_x: np.ndarray | None = None
        self.started = time.perf_counter()

    def half(self, deviations: np.ndarray) -> np.ndarray:
        coarse = self.baseline_coarse.copy()
        coarse[1:-1] += deviations
        return np.interp(self.fine_s, self.coarse_s, coarse)

    @staticmethod
    def full_times(half: np.ndarray) -> np.ndarray:
        sector = np.r_[half, 1.0 - half[-2::-1]]
        core = sector[:-1]
        return np.r_[np.concatenate([(r + core) * (math.pi / 6) for r in range(12)]), 2 * math.pi]

    def area(self, deviations: np.ndarray) -> float:
        half = self.half(np.asarray(deviations, dtype=float))
        times = self.full_times(half)
        polygons = []
        for piece in range(self.npieces):
            ca, cb = self.knots[piece], self.knots[piece + 1]
            ta, tb = float(times[piece]), float(times[piece + 1])
            dt = tb - ta
            for sub in range(self.subdivisions):
                x0 = ta + dt * sub / self.subdivisions
                x1 = ta + dt * (sub + 1) / self.subdivisions
                lam0, lam1 = sub / self.subdivisions, (sub + 1) / self.subdivisions
                c0, c1 = ca + (cb - ca) * lam0, ca + (cb - ca) * lam1
                if abs(x1 - x0) < 1e-12:
                    u = complex(math.cos(x0), math.sin(x0))
                    polygons.append(MultiPoint([(z.real, z.imag) for z in (c0, c0 + u, c1 + u, c1)]).convex_hull)
                    continue
                v = (c1 - c0) / (x1 - x0)
                cuts = [x0] + roots_between(x0, x1, v, 0.0) + roots_between(x0, x1, v, 1.0) + [x1]
                cuts = sorted(set(cuts), reverse=x1 < x0)
                for a, b in zip(cuts, cuts[1:]):
                    la = (a - x0) / (x1 - x0)
                    lb = (b - x0) / (x1 - x0)
                    za, zb = c0 + (c1 - c0) * la, c0 + (c1 - c0) * lb
                    ua = complex(math.cos(a), math.sin(a))
                    ub = complex(math.cos(b), math.sin(b))
                    ea = za + clamp01(cross(v, ua)) * ua
                    eb = zb + clamp01(cross(v, ub)) * ub
                    pa, pb = za + ua, zb + ub
                    polygons.append(MultiPoint([(z.real, z.imag) for z in (za, zb, ea, eb)]).convex_hull)
                    polygons.append(MultiPoint([(z.real, z.imag) for z in (ea, eb, pa, pb)]).convex_hull)
        geom = union_all(polygons, grid_size=1e-12)
        value = float(geom.area)
        self.calls += 1
        if value < self.best:
            self.best, self.best_x = value, np.asarray(deviations, dtype=float).copy()
            steps = np.diff(half)
            print(
                f"call={self.calls} best={value:.15f} min_step={steps.min():+.6g} "
                f"backtracks={np.count_nonzero(steps < 0)} elapsed={time.perf_counter()-self.started:.1f}s",
                flush=True,
            )
        return value


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--coarse-intervals", type=int, default=8)
    parser.add_argument("--subdivisions", type=int, default=1)
    parser.add_argument("--amplitude", type=float, default=0.06)
    parser.add_argument("--maxiter", type=int, default=8)
    parser.add_argument("--popsize", type=int, default=5)
    parser.add_argument("--seed", type=int, default=20260822)
    args = parser.parse_args()

    objective = TimingObjective(args.candidate, args.coarse_intervals, args.subdivisions)
    dimensions = args.coarse_intervals - 1
    bounds = [(-args.amplitude, args.amplitude)] * dimensions
    initial = np.zeros(dimensions)
    baseline = objective.area(initial)
    population_size = max(5, args.popsize * dimensions)
    rng = np.random.default_rng(args.seed)
    population = rng.uniform(-args.amplitude, args.amplitude, size=(population_size, dimensions))
    population[0] = initial
    result = differential_evolution(
        objective.area,
        bounds,
        maxiter=args.maxiter,
        popsize=args.popsize,
        seed=args.seed,
        polish=False,
        updating="immediate",
        init=population,
        workers=1,
        tol=0.0,
        atol=0.0,
    )
    best_x = objective.best_x if objective.best_x is not None else result.x
    half = objective.half(best_x)
    steps = np.diff(half)
    raw = objective.raw
    raw["sector_orientation_fractions_half"] = half.tolist()
    raw["global_timing_search"] = {
        "coarse_intervals": args.coarse_intervals,
        "subdivisions_per_centre_piece": args.subdivisions,
        "amplitude": args.amplitude,
        "calls": objective.calls,
        "baseline_outer_polygon_area": baseline,
        "best_outer_polygon_area": objective.best,
        "minimum_half_fraction_step": float(steps.min()),
        "backtracking_intervals": int(np.count_nonzero(steps < 0)),
        "coarse_deviations": best_x.tolist(),
    }
    args.output.write_text(json.dumps(raw, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(raw["global_timing_search"], indent=2), flush=True)
    print(args.output, flush=True)


if __name__ == "__main__":
    main()
