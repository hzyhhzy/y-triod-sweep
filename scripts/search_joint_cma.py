"""CMA-ES topology search over a coarse Y-triod configuration path.

Both centre knots and attached orientations are free.  Reflection completes a
30-degree sector and twelve rotated copies complete a literal turn, so angle
backtracking is allowed while the motion closes exactly.  The objective is a
fresh union of convex time cells and is only a topology-discovery heuristic.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / ".tmp_shapely"))
from shapely import convex_hull, multipoints, union_all  # noqa: E402


CENTRE_SCALE = 0.10
TIMING_SCALE = 0.05


def encode_centre(base: np.ndarray) -> np.ndarray:
    return np.r_[base[0, 0], base[1:-1].ravel(), base[-1, 0]] / CENTRE_SCALE


def decode_centre(values: np.ndarray, m: int) -> np.ndarray:
    raw = values * CENTRE_SCALE
    ans = np.empty((m + 1, 2), dtype=float)
    ans[0] = (raw[0], 0.0)
    ans[1:-1] = raw[1:-1].reshape(m - 1, 2)
    ans[-1] = (raw[-1], -raw[-1])
    return ans


def expand(base: np.ndarray, half: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    z = base[:, 0] + 1j * base[:, 1]
    reflected = -1j * np.conjugate(z[-2::-1])
    sector_z = np.r_[z, reflected]
    sector_t = np.r_[half, 1.0 - half[-2::-1]]
    core_z, core_t = sector_z[:-1], sector_t[:-1]
    centres = np.concatenate([(-1j) ** r * core_z for r in range(12)])
    times = np.concatenate([(r + core_t) * (math.pi / 6) for r in range(12)])
    return np.r_[centres, centres[0]], np.r_[times, 2 * math.pi]


def swept_area(base: np.ndarray, half: np.ndarray, q: int) -> float:
    knots, angles = expand(base, half)
    alpha = np.arange(q, dtype=float) / q
    c = ((1 - alpha[None, :]) * knots[:-1, None] + alpha[None, :] * knots[1:, None]).ravel()
    t = ((1 - alpha[None, :]) * angles[:-1, None] + alpha[None, :] * angles[1:, None]).ravel()
    c = np.r_[c, knots[0]]
    t = np.r_[t, angles[-1]]
    u = np.exp(1j * t)
    z = np.column_stack((c[:-1], c[:-1] + u[:-1], c[1:] + u[1:], c[1:]))
    xy = np.stack((z.real, z.imag), axis=-1)
    cells = convex_hull(multipoints(xy))
    return float(union_all(cells, grid_size=1e-12).area)


def load_seed(path: Path, m: int) -> tuple[np.ndarray, np.ndarray, dict]:
    raw = json.loads(path.read_text())
    old_base = np.asarray(raw["control_points_re_im"], dtype=float)
    old_s = np.linspace(0.0, 1.0, len(old_base))
    new_s = np.linspace(0.0, 1.0, m + 1)
    base = np.column_stack([
        np.interp(new_s, old_s, old_base[:, 0]),
        np.interp(new_s, old_s, old_base[:, 1]),
    ])
    old_half = np.asarray(
        raw.get("sector_orientation_fractions_half", old_s / 2), dtype=float
    )
    half = np.interp(new_s, old_s, old_half)
    return base, half, raw


def cma_search(args, base0: np.ndarray, half0: np.ndarray):
    rng = np.random.default_rng(args.seed)
    centre0 = encode_centre(base0)
    timing0 = half0[1:-1] / TIMING_SCALE
    mean = np.r_[centre0, timing0]
    centre_dim = len(centre0)
    dim = len(mean)

    def unpack(x: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        base = decode_centre(x[:centre_dim], args.m)
        half = np.r_[0.0, x[centre_dim:] * TIMING_SCALE, 0.5]
        return base, half

    population = args.population or (4 + int(3 * np.log(dim)))
    mu = population // 2
    weights = np.log(mu + 0.5) - np.log(np.arange(1, mu + 1))
    weights /= weights.sum()
    mueff = 1.0 / np.sum(weights**2)
    cc = (4.0 + mueff / dim) / (dim + 4.0 + 2.0 * mueff / dim)
    cs = (mueff + 2.0) / (dim + mueff + 5.0)
    c1 = 2.0 / ((dim + 1.3) ** 2 + mueff)
    cmu = min(1.0 - c1, 2.0 * (mueff - 2.0 + 1.0 / mueff) / ((dim + 2.0) ** 2 + mueff))
    damps = 1.0 + 2.0 * max(0.0, np.sqrt((mueff - 1.0) / (dim + 1.0)) - 1.0) + cs
    chi = np.sqrt(dim) * (1.0 - 1.0 / (4.0 * dim) + 1.0 / (21.0 * dim * dim))
    pc = np.zeros(dim)
    ps = np.zeros(dim)
    covariance = np.eye(dim)
    basis = np.eye(dim)
    diagonal = np.ones(dim)
    inverse_sqrt = np.eye(dim)
    sigma = args.sigma
    calls = 0

    def objective(x: np.ndarray) -> float:
        nonlocal calls
        calls += 1
        base, half = unpack(x)
        if np.max(np.abs(base)) > 0.8 or np.max(np.abs(half)) > 1.5:
            return 10.0 + float(np.sum(x * x))
        return swept_area(base, half, args.q)

    best_x = mean.copy()
    best = objective(best_x)
    print(f"initial={best:.12f} dim={dim} population={population}", flush=True)
    for generation in range(args.generations):
        arz = rng.normal(size=(population, dim))
        ary = (arz * diagonal[None, :]) @ basis.T
        arx = mean[None, :] + sigma * ary
        values = np.asarray([objective(x) for x in arx])
        order = np.argsort(values)
        if values[order[0]] < best:
            best = float(values[order[0]])
            best_x = arx[order[0]].copy()
        old_mean = mean.copy()
        selected = ary[order[:mu]]
        mean = np.sum(weights[:, None] * arx[order[:mu]], axis=0)
        ymean = (mean - old_mean) / sigma
        ps = (1 - cs) * ps + np.sqrt(cs * (2 - cs) * mueff) * (inverse_sqrt @ ymean)
        norm_ps = np.linalg.norm(ps)
        hsig = float(
            norm_ps / np.sqrt(1 - (1 - cs) ** (2 * (generation + 1)))
            < (1.4 + 2 / (dim + 1)) * chi
        )
        pc = (1 - cc) * pc + hsig * np.sqrt(cc * (2 - cc) * mueff) * ymean
        rank_mu = sum(weights[i] * np.outer(selected[i], selected[i]) for i in range(mu))
        covariance = (
            (1 - c1 - cmu) * covariance
            + c1 * (np.outer(pc, pc) + (1 - hsig) * cc * (2 - cc) * covariance)
            + cmu * rank_mu
        )
        sigma *= np.exp((cs / damps) * (norm_ps / chi - 1))
        eigenvalues, basis = np.linalg.eigh(0.5 * (covariance + covariance.T))
        eigenvalues = np.maximum(eigenvalues, 1e-14)
        diagonal = np.sqrt(eigenvalues)
        inverse_sqrt = (basis * (1 / diagonal)[None, :]) @ basis.T
        if generation % 5 == 0 or generation + 1 == args.generations:
            bb, hh = unpack(best_x)
            check = swept_area(bb, hh, 4 * args.q)
            print(
                f"gen={generation} pop={values[order[0]]:.12f} best={best:.12f} "
                f"raw{4*args.q}={check:.12f} sigma={sigma:.5g} "
                f"minstep={np.diff(hh).min():+.5g}", flush=True,
            )
    return unpack(best_x), best, calls


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--m", type=int, default=8)
    parser.add_argument("--q", type=int, default=4)
    parser.add_argument("--generations", type=int, default=40)
    parser.add_argument("--sigma", type=float, default=0.25)
    parser.add_argument("--population", type=int)
    parser.add_argument("--seed", type=int, default=1)
    args = parser.parse_args()
    base0, half0, raw = load_seed(args.candidate, args.m)
    (best_base, best_half), objective, calls = cma_search(args, base0, half0)
    fine_s = np.linspace(0.0, 1.0, 97)
    coarse_s = np.linspace(0.0, 1.0, args.m + 1)
    fine_base = np.column_stack([
        np.interp(fine_s, coarse_s, best_base[:, 0]),
        np.interp(fine_s, coarse_s, best_base[:, 1]),
    ])
    fine_half = np.interp(fine_s, coarse_s, best_half)
    raw["control_points_re_im"] = fine_base.tolist()
    raw["sector_orientation_fractions_half"] = fine_half.tolist()
    raw["joint_cma_search"] = {
        "m_half_intervals": args.m,
        "q": args.q,
        "generations": args.generations,
        "sigma": args.sigma,
        "seed": args.seed,
        "calls": calls,
        "objective": objective,
        "raw_checks": {str(q): swept_area(best_base, best_half, q) for q in (args.q, 2*args.q, 4*args.q, 8*args.q, 16*args.q)},
        "minimum_half_fraction_step_coarse": float(np.diff(best_half).min()),
    }
    args.output.write_text(json.dumps(raw, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(raw["joint_cma_search"], indent=2), flush=True)
    print(args.output, flush=True)


if __name__ == "__main__":
    main()
