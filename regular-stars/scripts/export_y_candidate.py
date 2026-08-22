"""Convert the stored Y-triod half-sector into the common regular-star format."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    raw = json.loads(args.source.read_text(encoding="utf-8"))
    half_path = np.asarray([complex(*point) for point in raw["control_points_re_im"]])
    half_timing = np.asarray(raw["sector_orientation_fractions_half"], dtype=float)
    if len(half_path) != len(half_timing):
        raise ValueError("centre and timing half-sectors have different lengths")
    if abs(half_timing[0]) > 1e-15 or abs(half_timing[-1] - 0.5) > 1e-15:
        raise ValueError("the Y half-sector timing must run from 0 to 1/2")

    # Reflection completes one 30-degree orientation sector.  Its endpoint is
    # -i times the first point, so it is omitted from sector_knots_re_im and is
    # reconstructed by the common (n+1)-equivariant motion code.
    sector_path = np.r_[half_path, -1j * np.conjugate(half_path[-2::-1])]
    sector_timing = np.r_[half_timing, 1.0 - half_timing[-2::-1]]
    base = sector_path[:-1]

    output = {
        "status": "numerical Y-triod candidate in the common unit-ray format",
        "n_arms": 3,
        "arm_length": 1.0,
        "symmetry_order": 4,
        "m": len(base),
        "sector_knots_re_im": [[float(z.real), float(z.imag)] for z in base],
        "sector_orientation_fractions": [float(value) for value in sector_timing],
        "allows_backtracking": bool(np.any(np.diff(sector_timing) < 0)),
        "minimum_timing_step": float(np.min(np.diff(sector_timing))),
        "full_turn_check": {
            "centre_loops_per_full_turn": 3,
            "orientation_advance_per_closed_centre_loop_radians": 2.0 * np.pi / 3.0,
            "total_lifted_orientation_advance_radians": 2.0 * np.pi,
            "join_is_configuration_continuous": True,
        },
        "normalization": {
            "ray_length": 1.0,
            "coordinate_scale_from_source": 1.0,
            "area_scale_from_source": 1.0,
            "source_file": args.source.name,
        },
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(args.output), "m": len(base)}))


if __name__ == "__main__":
    main()
