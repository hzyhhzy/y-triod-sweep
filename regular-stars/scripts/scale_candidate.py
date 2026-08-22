"""Scale a stored regular-star motion and all of its area diagnostics exactly.

The historical search used rays of length 1/2.  The public files in this
directory use unit-length rays, so the centre path is multiplied by two and
every area-like quantity by four.  Orientations and timing fractions are
dimensionless and remain unchanged.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path


AREA_SCALARS = {
    "objective",
    "aitken_last_three",
    "quadratic_in_inverse_q_limit",
    "consensus_limit",
    "estimate_spread",
}
AREA_TABLES = {
    "checks",
    "raw_checks",
    "raw_areas",
    "raw_swept_areas",
    "richardson_order_1",
}


def scale_payload(raw: dict, factor: float, n_arms: int | None) -> dict:
    result = json.loads(json.dumps(raw))
    area_factor = factor * factor
    result["sector_knots_re_im"] = [
        [factor * float(x), factor * float(y)]
        for x, y in raw["sector_knots_re_im"]
    ]
    result["arm_length"] = factor * float(raw.get("arm_length", 0.5))
    if n_arms is not None:
        result["n_arms"] = n_arms
        result.setdefault("symmetry_order", n_arms + 1)

    for key in AREA_SCALARS:
        if key in result and result[key] is not None:
            result[key] = area_factor * float(result[key])
    for key in AREA_TABLES:
        if key in result:
            result[key] = {
                str(q): area_factor * float(value)
                for q, value in result[key].items()
            }
    for row in result.get("history", []):
        for key in list(row):
            if key in {"start", "best", "improvement"} or key.startswith("raw_"):
                row[key] = area_factor * float(row[key])

    result["normalization"] = {
        "ray_length": result["arm_length"],
        "coordinate_scale_from_source": factor,
        "area_scale_from_source": area_factor,
        "source_file": str(raw.get("source_file", "historical half-length candidate")),
    }
    result["status"] = (
        str(result.get("status", "numerical candidate"))
        + "; geometrically rescaled to unit-length rays"
    )
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--factor", type=float, default=2.0)
    parser.add_argument("--n", type=int)
    args = parser.parse_args()

    raw = json.loads(args.input.read_text(encoding="utf-8"))
    scaled = scale_payload(raw, args.factor, args.n)
    scaled["normalization"]["source_file"] = str(args.input)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(scaled, indent=2) + "\n", encoding="utf-8")
    print(args.output)


if __name__ == "__main__":
    main()
