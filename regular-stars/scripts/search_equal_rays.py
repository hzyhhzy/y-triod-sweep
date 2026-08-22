"""Equal-family optimization study for regular unit-ray stars.

This script addresses a narrower question than ``parity_spike_diagnostics``:
when every arm count is optimized independently in the same finite-dimensional
motion family, do the better candidates split into smooth odd-n and spiky
even-n solutions?

Every ray has length one.  The family is the natural (n+1)-equivariant one.  One fundamental sector
advances the body orientation by 2*pi/(n*(n+1)) while the centre path advances
to its rotation by -2*pi/(n+1).  After n+1 copies the centre closes and the
regular n-star has advanced by its symmetry angle 2*pi/n.  Repetition gives a
literal full turn with the same swept set.

Two timing models are compared:

* ``monotone``: positive symmetric increments encoded by a softmax;
* ``free``: symmetric knot orientations with no monotonicity constraint.

The centre polygon has the same reflection-symmetric number of degrees of
freedom for every n.  CMA-ES is implemented locally to avoid external package
dependencies.  Results are exploratory numerical upper bounds, not proofs of
global optimality.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parent
try:
    import shapely  # type: ignore
except ModuleNotFoundError:  # local development checkout; public use installs requirements.txt
    development_vendor = ROOT.parents[2] / ".tmp_shapely"
    if not development_vendor.is_dir():
        raise
    sys.path.insert(0, str(development_vendor))
    import shapely  # type: ignore  # noqa: E402


CENTRE_SCALE = 0.30
TIMING_SCALE = 0.10


def reflected_centre(values: np.ndarray, n: int, m: int) -> np.ndarray:
    if m % 2:
        raise ValueError("m must be even")
    omega = np.exp(-2j * np.pi / (n + 1))
    half = m // 2
    z = np.empty(m, dtype=complex)
    cursor = 0
    z[0] = values[cursor] * CENTRE_SCALE
    cursor += 1
    for j in range(1, half):
        z[j] = (values[cursor] + 1j * values[cursor + 1]) * CENTRE_SCALE
        z[m - j] = omega * np.conj(z[j])
        cursor += 2
    z[half] = values[cursor] * CENTRE_SCALE * np.exp(-1j * np.pi / (n + 1))
    if cursor + 1 != len(values):
        raise ValueError("wrong centre encoding length")
    return z


def encode_centre(z: np.ndarray, n: int) -> np.ndarray:
    m = len(z)
    half = m // 2
    values = [float(z[0].real / CENTRE_SCALE)]
    for j in range(1, half):
        values.extend((float(z[j].real / CENTRE_SCALE), float(z[j].imag / CENTRE_SCALE)))
    direction = np.exp(1j * np.pi / (n + 1))
    values.append(float((z[half] * direction).real / CENTRE_SCALE))
    return np.asarray(values)


def circle_centre(n: int, m: int, radius: float = 0.30) -> np.ndarray:
    j = np.arange(m, dtype=float)
    return radius * np.exp(-2j * np.pi * j / (m * (n + 1)))


def symmetric_free_timing(values: np.ndarray, m: int) -> np.ndarray:
    half = m // 2
    if len(values) != half - 1:
        raise ValueError("wrong free timing dimension")
    f = np.empty(m + 1)
    f[0], f[half], f[m] = 0.0, 0.5, 1.0
    baseline = np.arange(1, half, dtype=float) / m
    f[1:half] = baseline + TIMING_SCALE * values
    f[half + 1 : m] = 1.0 - f[half - 1 : 0 : -1]
    return f


def encode_free_timing(fractions: np.ndarray) -> np.ndarray:
    m = len(fractions) - 1
    half = m // 2
    baseline = np.arange(1, half, dtype=float) / m
    return (np.asarray(fractions[1:half]) - baseline) / TIMING_SCALE


def symmetric_monotone_timing(logits: np.ndarray, m: int) -> np.ndarray:
    half = m // 2
    if len(logits) != half - 1:
        raise ValueError("wrong monotone timing dimension")
    raw = np.r_[logits, 0.0]
    raw -= raw.max()
    weights = np.exp(raw)
    increments = 0.5 * weights / weights.sum()
    first = np.r_[0.0, np.cumsum(increments)]
    return np.r_[first, 1.0 - first[-2::-1]]


def encode_monotone_timing(fractions: np.ndarray) -> np.ndarray:
    m = len(fractions) - 1
    half = m // 2
    increments = np.diff(np.asarray(fractions[: half + 1]))
    increments = np.maximum(increments, 1e-8)
    return np.log(increments[:-1] / increments[-1])


def pal_timing(m: int) -> np.ndarray:
    """Resample the observed cross timing as a common free-timing seed."""
    source = np.array(
        [
            0.0,
            0.0,
            0.0,
            0.0,
            0.0,
            0.0,
            -0.053,
            -0.056,
            0.0,
            0.372,
            0.5,
            0.628,
            1.0,
            1.056,
            1.053,
            1.0,
            1.0,
            1.0,
            1.0,
            1.0,
            1.0,
        ]
    )
    old = np.linspace(0.0, 1.0, len(source))
    return np.interp(np.linspace(0.0, 1.0, m + 1), old, source)


def warp_sector_to_n(
    source_z: np.ndarray,
    source_f: np.ndarray,
    source_symmetry: int,
    n: int,
    m: int,
    spatial_scale: float = 1.0,
) -> tuple[np.ndarray, np.ndarray]:
    """Warp a reflection-symmetric source sector to spatial order n+1.

    Polar angles are scaled by the ratio of sector angles while radii and the
    normalized orientation timing law are retained.  This supplies all n with
    the same smooth-Y or spiky-cross topology as a fair multistart seed.
    """
    source_z = np.asarray(source_z, dtype=complex)
    source_f = np.asarray(source_f, dtype=float)
    old_s = np.linspace(0.0, 1.0, len(source_z))
    new_s = np.linspace(0.0, 1.0, m + 1)
    zr = np.interp(new_s, old_s, source_z.real)
    zi = np.interp(new_s, old_s, source_z.imag)
    z = zr + 1j * zi
    angle_scale = source_symmetry / (n + 1)
    angles = np.unwrap(np.angle(z)) * angle_scale
    warped = spatial_scale * np.abs(z) * np.exp(1j * angles)
    fractions = np.interp(new_s, np.linspace(0.0, 1.0, len(source_f)), source_f)
    return warped[:-1], fractions


def warped_cross_seed(n: int, m: int) -> tuple[np.ndarray, np.ndarray]:
    path = ROOT.parent / "n4-cross" / "candidate_unit_rays.json"
    raw = json.loads(path.read_text(encoding="utf-8"))
    base = np.asarray([complex(*z) for z in raw["sector_knots_re_im"]])
    omega = np.exp(-2j * np.pi / 5.0)
    sector = np.r_[base, omega * base[0]]
    fractions = np.asarray(raw["sector_orientation_fractions"], dtype=float)
    return warp_sector_to_n(sector, fractions, 5, n, m)


def warped_y_seed(n: int, m: int) -> tuple[np.ndarray, np.ndarray]:
    path = ROOT.parent.parent / "data" / "candidate_m96_joint_center5_r1em5.json"
    raw = json.loads(path.read_text(encoding="utf-8"))
    half_z = np.asarray([complex(*z) for z in raw["control_points_re_im"]])
    half_f = np.asarray(raw["sector_orientation_fractions_half"], dtype=float)
    sector_z = np.r_[half_z, -1j * np.conj(half_z[-2::-1])]
    sector_f = np.r_[half_f, 1.0 - half_f[-2::-1]]
    # The stored Y and this comparison both use unit-length rays.
    return warp_sector_to_n(sector_z, sector_f, 4, n, m, spatial_scale=1.0)


def sampled_motion(base: np.ndarray, fractions: np.ndarray, n: int, q: int):
    m = len(base)
    omega = np.exp(-2j * np.pi / (n + 1))
    delta = 2.0 * np.pi / (n * (n + 1))
    alpha = np.arange(q, dtype=float) / q
    centres: list[np.ndarray] = []
    angles: list[np.ndarray] = []
    for sector in range(n + 1):
        rotation = omega**sector
        for j in range(m):
            z0 = rotation * base[j]
            z1 = rotation * (base[j + 1] if j + 1 < m else omega * base[0])
            centres.append(z0 * (1.0 - alpha) + z1 * alpha)
            local = fractions[j] * (1.0 - alpha) + fractions[j + 1] * alpha
            angles.append((sector + local) * delta)
    return (
        np.r_[np.concatenate(centres), base[0]],
        np.r_[np.concatenate(angles), 2.0 * np.pi / n],
    )


def swept_geometry(
    base: np.ndarray,
    fractions: np.ndarray,
    n: int,
    q: int,
    arm_length: float = 1.0,
):
    c, theta = sampled_motion(base, fractions, n, q)
    all_cells = []
    for k in range(n):
        u = arm_length * np.exp(1j * (theta + 2.0 * np.pi * k / n))
        z = np.column_stack((c[:-1], c[:-1] + u[:-1], c[1:] + u[1:], c[1:]))
        xy = np.stack((z.real, z.imag), axis=-1)
        all_cells.append(shapely.convex_hull(shapely.multipoints(xy)))
    cells = np.concatenate(all_cells)
    return shapely.union_all(cells, grid_size=1e-11)


def swept_area(base, fractions, n: int, q: int) -> float:
    return float(swept_geometry(base, fractions, n, q).area)


def objective_area(base, fractions, n: int, q: int, order: int) -> float:
    a0 = swept_area(base, fractions, n, q)
    if order == 0:
        return a0
    a1 = swept_area(base, fractions, n, 2 * q)
    return 2.0 * a1 - a0


def load_candidate(path: Path, n: int, m: int, mode: str):
    raw = json.loads(path.read_text(encoding="utf-8"))
    if int(raw["n_arms"]) != n:
        raise ValueError("candidate n does not match")
    old = np.asarray([complex(*z) for z in raw["sector_knots_re_im"]])
    old_f = np.asarray(raw["sector_orientation_fractions"], dtype=float)
    old_m = len(old)
    u = np.arange(m, dtype=float) * old_m / m
    j = np.floor(u).astype(int)
    a = u - j
    omega = np.exp(-2j * np.pi / (n + 1))
    closed = np.r_[old, omega * old[0]]
    base = closed[j] * (1.0 - a) + closed[j + 1] * a
    fraction_nodes = np.arange(m + 1, dtype=float) / m
    fractions = np.interp(fraction_nodes, np.arange(old_m + 1) / old_m, old_f)
    if mode == "monotone" and np.any(np.diff(fractions) <= 0):
        fractions = np.linspace(0.0, 1.0, m + 1)
    return base, fractions


def cma_optimize(
    n: int,
    m: int,
    q: int,
    order: int,
    mode: str,
    base0: np.ndarray,
    fractions0: np.ndarray,
    generations: int,
    sigma0: float,
    population: int | None,
    seed: int,
):
    rng = np.random.default_rng(seed)
    centre0 = encode_centre(base0, n)
    timing0 = (
        encode_monotone_timing(fractions0)
        if mode == "monotone"
        else encode_free_timing(fractions0)
    )
    mean = np.r_[centre0, timing0]
    centre_dim = len(centre0)
    dim = len(mean)

    def unpack(x):
        base = reflected_centre(x[:centre_dim], n, m)
        fractions = (
            symmetric_monotone_timing(x[centre_dim:], m)
            if mode == "monotone"
            else symmetric_free_timing(x[centre_dim:], m)
        )
        return base, fractions

    lam = population or (4 + int(3 * np.log(dim)))
    mu = lam // 2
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
    sigma = sigma0
    calls = 0

    def objective(x):
        nonlocal calls
        calls += 1
        base, fractions = unpack(x)
        if np.max(np.abs(base)) > 1.6 or np.max(np.abs(fractions)) > 2.0:
            return 10.0 + float(np.sum(x * x))
        return objective_area(base, fractions, n, q, order)

    best_x = mean.copy()
    best = objective(best_x)
    started = time.perf_counter()
    print(
        f"n={n} mode={mode} initial={best:.12f} dim={dim} pop={lam}",
        flush=True,
    )
    for generation in range(generations):
        arz = rng.normal(size=(lam, dim))
        ary = (arz * diagonal[None, :]) @ basis.T
        arx = mean[None, :] + sigma * ary
        values = np.asarray([objective(x) for x in arx])
        order_idx = np.argsort(values)
        if values[order_idx[0]] < best:
            best = float(values[order_idx[0]])
            best_x = arx[order_idx[0]].copy()
        old_mean = mean.copy()
        selected = ary[order_idx[:mu]]
        mean = np.sum(weights[:, None] * arx[order_idx[:mu]], axis=0)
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
        if generation % 10 == 0 or generation + 1 == generations:
            bb, ff = unpack(best_x)
            check = swept_area(bb, ff, n, 4 * q)
            print(
                f"n={n} {mode} gen={generation} best={best:.12f} "
                f"raw{4*q}={check:.12f} sigma={sigma:.5g} "
                f"minstep={np.diff(ff).min():+.5g} "
                f"elapsed={time.perf_counter()-started:.1f}s",
                flush=True,
            )
    return unpack(best_x), best, calls, time.perf_counter() - started


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--n", type=int, required=True)
    parser.add_argument("--mode", choices=("monotone", "free"), required=True)
    parser.add_argument("--m", type=int, default=8)
    parser.add_argument("--q", type=int, default=2)
    parser.add_argument("--order", type=int, choices=(0, 1), default=1)
    parser.add_argument("--generations", type=int, default=80)
    parser.add_argument("--sigma", type=float, default=0.22)
    parser.add_argument("--population", type=int)
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument(
        "--init",
        choices=("circle", "pal", "warped-cross", "warped-y"),
        default="circle",
    )
    parser.add_argument("--init-json", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.m % 2:
        raise ValueError("m must be even")
    if args.init_json:
        base0, fractions0 = load_candidate(args.init_json, args.n, args.m, args.mode)
    elif args.init == "warped-cross":
        base0, fractions0 = warped_cross_seed(args.n, args.m)
    elif args.init == "warped-y":
        base0, fractions0 = warped_y_seed(args.n, args.m)
    else:
        base0 = circle_centre(args.n, args.m)
        fractions0 = (
            pal_timing(args.m)
            if args.mode == "free" and args.init == "pal"
            else np.linspace(0.0, 1.0, args.m + 1)
        )
    (base, fractions), objective, calls, elapsed = cma_optimize(
        args.n,
        args.m,
        args.q,
        args.order,
        args.mode,
        base0,
        fractions0,
        args.generations,
        args.sigma,
        args.population,
        args.seed,
    )
    checks = {str(q): swept_area(base, fractions, args.n, q) for q in (2, 4, 8, 16, 32)}
    payload = {
        "status": "exploratory equal-family optimization; not a global optimum proof",
        "n_arms": args.n,
        "arm_length": 1.0,
        "symmetry_order": args.n + 1,
        "m": args.m,
        "mode": args.mode,
        "sector_knots_re_im": [[float(z.real), float(z.imag)] for z in base],
        "sector_orientation_fractions": fractions.tolist(),
        "objective": objective,
        "optimization_q": args.q,
        "richardson_order": args.order,
        "checks": checks,
        "minimum_timing_step": float(np.diff(fractions).min()),
        "negative_timing_intervals": int(np.count_nonzero(np.diff(fractions) < 0)),
        "seed": args.seed,
        "init": args.init,
        "init_json": str(args.init_json) if args.init_json else None,
        "calls": calls,
        "elapsed_seconds": elapsed,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in payload.items() if k not in {"sector_knots_re_im", "sector_orientation_fractions"}}, indent=2))
    print(args.output)


if __name__ == "__main__":
    main()
