"""High-resolution convergence check for an optimized regular-star sweep.

The polygonal strip construction used during optimization is an outer
approximation of the continuously moving line segments.  Evaluating the same
candidate at successively doubled subdivisions makes its leading O(1/q)
sampling bias visible and permits independent Richardson and Aitken limit
estimates.
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np

from search_equal_rays import load_candidate, swept_area


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--n", type=int, required=True)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument(
        "--q",
        type=int,
        nargs="+",
        default=(2, 4, 8, 16, 32, 64, 128, 256, 512),
    )
    args = parser.parse_args()

    raw = json.loads(args.input.read_text(encoding="utf-8"))
    m = int(raw["m"])
    base, fractions = load_candidate(args.input, args.n, m, "free")

    samples: dict[str, float] = {}
    timings: dict[str, float] = {}
    started = time.perf_counter()
    for q in args.q:
        tick = time.perf_counter()
        area = swept_area(base, fractions, args.n, q)
        elapsed = time.perf_counter() - tick
        samples[str(q)] = area
        timings[str(q)] = elapsed
        print(json.dumps({"q": q, "area": area, "seconds": elapsed}), flush=True)

    qs = np.asarray(args.q, dtype=float)
    areas = np.asarray([samples[str(q)] for q in args.q])
    richardson = {
        str(args.q[k]): float(2.0 * areas[k] - areas[k - 1])
        for k in range(1, len(areas))
        if args.q[k] == 2 * args.q[k - 1]
    }

    error_ratios: dict[str, float] = {}
    for k in range(2, len(areas)):
        if args.q[k] == 2 * args.q[k - 1] == 4 * args.q[k - 2]:
            denominator = areas[k] - areas[k - 1]
            if denominator != 0.0:
                error_ratios[str(args.q[k])] = float(
                    (areas[k - 1] - areas[k - 2]) / denominator
                )

    aitken = None
    if len(areas) >= 3:
        x0, x1, x2 = areas[-3:]
        denominator = x2 - 2.0 * x1 + x0
        if denominator != 0.0:
            aitken = float(x0 - (x1 - x0) ** 2 / denominator)

    # Fit A(q) = A_inf + c/q + d/q^2 to the last four points.  This is
    # diagnostic rather than a certified error bound; agreement with the two
    # sequence accelerators is the useful check.
    fit_count = min(4, len(areas))
    h = 1.0 / qs[-fit_count:]
    design = np.column_stack((np.ones(fit_count), h, h * h))
    coefficients, *_ = np.linalg.lstsq(design, areas[-fit_count:], rcond=None)
    quadratic_limit = float(coefficients[0])

    estimates = [quadratic_limit]
    if richardson:
        estimates.append(next(reversed(richardson.values())))
    if aitken is not None:
        estimates.append(aitken)
    consensus = float(np.mean(estimates))
    spread = float(max(estimates) - min(estimates))

    payload = {
        "status": "high-resolution numerical convergence study; not a rigorous global optimum proof",
        "n_arms": args.n,
        "arm_length": float(raw.get("arm_length", 1.0)),
        "symmetry_order": int(raw.get("symmetry_order", args.n + 1)),
        "m": m,
        "candidate": str(args.input),
        "raw_areas": samples,
        "seconds_by_q": timings,
        "richardson_order_1": richardson,
        "successive_error_ratios": error_ratios,
        "aitken_last_three": aitken,
        "quadratic_in_inverse_q_limit": quadratic_limit,
        "consensus_limit": consensus,
        "estimate_spread": spread,
        "minimum_timing_step": float(np.diff(fractions).min()),
        "maximum_timing_step": float(np.diff(fractions).max()),
        "negative_timing_intervals": int(np.count_nonzero(np.diff(fractions) < 0.0)),
        "elapsed_seconds": time.perf_counter() - started,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2), flush=True)
    print(args.output, flush=True)


if __name__ == "__main__":
    main()
