"""Relax reflection symmetry inside one equivariant unit-ray-star sector."""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np

from search_equal_rays import CENTRE_SCALE, TIMING_SCALE, load_candidate, objective_area, swept_area


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--n", type=int, default=6)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--m", type=int, required=True)
    parser.add_argument("--q", type=int, default=1)
    parser.add_argument("--order", type=int, choices=(0, 1), default=1)
    parser.add_argument("--sweeps", type=int, default=2)
    parser.add_argument("--step-centre", type=float, default=0.0003)
    parser.add_argument("--step-timing", type=float, default=0.0008)
    parser.add_argument("--decay", type=float, default=0.55)
    args = parser.parse_args()

    n = args.n
    base0, fractions0 = load_candidate(args.input, n, args.m, "free")
    baseline = np.linspace(0.0, 1.0, args.m + 1)
    centre_values = np.column_stack((base0.real, base0.imag)).ravel() / CENTRE_SCALE
    timing_values = (fractions0[1:-1] - baseline[1:-1]) / TIMING_SCALE
    x = np.r_[centre_values, timing_values]
    centre_dim = 2 * args.m
    calls = 0

    def unpack(values):
        xy = values[:centre_dim].reshape(args.m, 2) * CENTRE_SCALE
        base = xy[:, 0] + 1j * xy[:, 1]
        fractions = baseline.copy()
        fractions[1:-1] += TIMING_SCALE * values[centre_dim:]
        return base, fractions

    def value(values):
        nonlocal calls
        calls += 1
        base, fractions = unpack(values)
        return objective_area(base, fractions, n, args.q, args.order)

    started = time.perf_counter()
    best = value(x)
    history = []
    print(f"initial={best:.12f} dim={len(x)} reflection=relaxed", flush=True)
    for sweep in range(args.sweeps):
        centre_step = args.step_centre * args.decay**sweep
        timing_step = args.step_timing * args.decay**sweep
        indices = list(range(len(x)))
        if sweep % 2:
            indices.reverse()
        accepted = 0
        start_value = best
        for k, index in enumerate(indices):
            step = centre_step if index < centre_dim else timing_step
            minus = x.copy()
            plus = x.copy()
            minus[index] -= step
            plus[index] += step
            fm = value(minus)
            fp = value(plus)
            if fm < best and fm <= fp:
                x, best = minus, fm
                accepted += 1
            elif fp < best:
                x, best = plus, fp
                accepted += 1
            if (k + 1) % 16 == 0:
                print(f"sweep={sweep} coordinate={k+1}/{len(x)} best={best:.12f}", flush=True)
        base, fractions = unpack(x)
        raw = swept_area(base, fractions, n, 4 * args.q)
        record = {
            "sweep": sweep,
            "centre_step": centre_step,
            "timing_step": timing_step,
            "accepted": accepted,
            "start": start_value,
            "best": best,
            "improvement": start_value - best,
            f"raw_{4 * args.q}": raw,
            "minimum_timing_step": float(np.diff(fractions).min()),
        }
        history.append(record)
        print(json.dumps(record), flush=True)

    base, fractions = unpack(x)
    checks = {str(q): swept_area(base, fractions, n, q) for q in (2, 4, 8, 16, 32)}
    payload = {
        "status": "reflection-relaxed local coordinate refinement; not a global optimum proof",
        "n_arms": n,
        "arm_length": 1.0,
        "symmetry_order": n + 1,
        "reflection_symmetry_enforced": False,
        "m": args.m,
        "mode": "free",
        "sector_knots_re_im": [[float(z.real), float(z.imag)] for z in base],
        "sector_orientation_fractions": fractions.tolist(),
        "objective": best,
        "optimization_q": args.q,
        "richardson_order": args.order,
        "checks": checks,
        "minimum_timing_step": float(np.diff(fractions).min()),
        "negative_timing_intervals": int(np.count_nonzero(np.diff(fractions) < 0)),
        "input": str(args.input),
        "calls": calls,
        "elapsed_seconds": time.perf_counter() - started,
        "history": history,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: val for key, val in payload.items() if key not in {"sector_knots_re_im", "sector_orientation_fractions", "history"}}, indent=2))
    print(args.output)


if __name__ == "__main__":
    main()
