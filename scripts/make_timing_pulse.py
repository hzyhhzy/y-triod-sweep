"""Create one controlled coarse orientation-backtracking pulse."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--coarse-intervals", type=int, default=8)
    parser.add_argument("--index", type=int, required=True,
                        help="first of the two perturbed interior coarse knots")
    parser.add_argument("--amplitude", type=float, required=True)
    args = parser.parse_args()

    raw = json.loads(args.candidate.read_text())
    fine_s = np.linspace(0.0, 1.0, 97)
    coarse_s = np.linspace(0.0, 1.0, args.coarse_intervals + 1)
    half = np.asarray(
        raw.get("sector_orientation_fractions_half", fine_s / 2), dtype=float
    )
    coarse = np.interp(coarse_s, fine_s, half)
    if not 0 <= args.index < len(coarse) - 3:
        raise ValueError("pulse index must select two adjacent interior knots")
    coarse[args.index + 1] += args.amplitude
    coarse[args.index + 2] -= args.amplitude
    trial = np.interp(fine_s, coarse_s, coarse)
    steps = np.diff(trial)
    raw["sector_orientation_fractions_half"] = trial.tolist()
    raw["timing_pulse"] = {
        "coarse_intervals": args.coarse_intervals,
        "index": args.index,
        "amplitude": args.amplitude,
        "minimum_half_fraction_step": float(steps.min()),
        "backtracking_intervals": int(np.count_nonzero(steps < 0)),
    }
    args.output.write_text(json.dumps(raw, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(raw["timing_pulse"], indent=2))
    print(args.output)


if __name__ == "__main__":
    main()
