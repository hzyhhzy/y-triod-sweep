"""Export clean retained motions and an auditable comparison ledger.

Run after optimization and validation. No inputs outside this experiment
directory are changed. Area estimates are numerical, not certified bounds.
"""
from __future__ import annotations

import hashlib
import json
import platform
from pathlib import Path

import numpy as np
import scipy
import shapely

import geometry as geo


ROOT = Path(__file__).resolve().parent
CASES = [
    ("rays3", "rays3_knots", "rays3_knots.validation.json",
     1.767514234295329, "../y-triod-sweep/regular-stars/n3/result.json"),
    ("rays5", "rays5_knots", "rays5_knots.validation.json",
     2.2070173995507116, "../y-triod-sweep/regular-stars/n5/result.json"),
    ("rays6", "rays6_knots", "rays6_knots.validation.json",
     2.316562328143995, "../y-triod-sweep/regular-stars/n6/result.json"),
    ("triangle", "triangle_modes12", "triangle_modes12.validation_fine.json",
     2.527559475511, "../polygon-sweep-study/continued-optimization/solid/comparison_summary.json"),
    ("square", "square_knots", "square_knots.validation.json",
     2.8663502, "../polygon-sweep-study/archive-audit/square/baseline_square_project/verification/verification_summary.json"),
]


def motion_audit(raw, z, f):
    n = int(raw.get("n_arms", raw.get("n_sides")))
    sym = int(raw["symmetry_order"])
    assert len(f) == len(z) + 1
    assert f[0] == 0 and f[-1] == 1
    assert np.isfinite(z).all() and np.isfinite(f).all()
    assert float(raw.get("arm_length", raw.get("circumradius"))) == 1
    steps = np.diff(f)
    backward = max(0.0, float(-np.minimum(steps, 0).sum() * 360 / n))
    return {
        "knots_per_sector": len(z),
        "spatial_sectors": sym,
        "minimum_orientation_fraction_step": float(steps.min()),
        "backward_interval_indices_per_sector_zero_based": np.flatnonzero(steps < 0).tolist(),
        "negative_intervals_per_sector": int((steps < 0).sum()),
        "net_degrees_per_closed_cycle": 360 / n,
        "backward_degrees_per_closed_cycle": backward,
        "cycles_for_lifted_360_degrees": n,
        "backward_degrees_for_lifted_360_degrees": backward * n,
        "closure": "Exact by the algebraic definition in README; not inferred from samples.",
    }


def main():
    # Early jobs inherited diagnostics from their input seed. Remove those
    # stale fields, preserving trajectory arrays and this experiment's own
    # optimization settings. The complete local run history lives in logs.
    local_fields = ("optimization", "parameters", "best_objective", "best_call",
                    "resampled_from", "structural_seed", "center_scale", "note")
    for path in sorted(ROOT.glob("*.json")):
        raw = json.loads(path.read_text(encoding="utf-8"))
        if "sector_knots_re_im" not in raw:
            continue
        _, z, f = geo.load(path)
        extra = {key: raw[key] for key in local_fields if key in raw}
        extra["motion_audit"] = motion_audit(raw, z, f)
        extra["diagnostics_note"] = "Use this run's .log.json and .validation*.json, not seed diagnostics."
        geo.save(path, raw, z, f, extra)

    rows = []
    for label, stem, report_name, baseline, baseline_source in CASES:
        raw, z, f = geo.load(ROOT / (stem + ".json"))
        report = json.loads((ROOT / report_name).read_text(encoding="utf-8"))
        assert len(report["fold"]) >= 3 and len(report["independent"]) >= 3
        audit = motion_audit(raw, z, f)
        assert audit["negative_intervals_per_sector"] == report["motion"]["backward_intervals_per_sector"]
        estimate = report["fold_intercept"]
        gain = baseline - estimate
        row = {
            "shape": label,
            "status": "NUMERICAL_CANDIDATE",
            "baseline_area_estimate": baseline,
            "baseline_source": baseline_source,
            "area_estimate_fold_extrapolation": estimate,
            "area_estimate_independent_extrapolation": report["independent_intercept"],
            "difference_between_extrapolations_not_a_rigorous_error_bound": abs(estimate - report["independent_intercept"]),
            "finest_independent_floating_outer_area": report["independent"][-1]["floating_outer_area"],
            "area_decrease_estimate": gain,
            "relative_decrease_percent": 100 * gain / baseline,
            "decrease_at_least_0_0001": gain >= 1e-4,
            "motion_audit": audit,
            "original_candidate": stem + ".json",
            "retained_candidate": "retained/" + label + ".json",
            "validation_report": report_name,
        }
        if label == "square":
            row["baseline_numerical_uncertainty"] = 1.2e-6
            row["existing_certified_bound_unchanged"] = "A_* < 2.868 at circumradius 1; not recertified in this study."
        target = ROOT / row["retained_candidate"]
        geo.save(target, raw, z, f, {
            "status": "NUMERICAL_CANDIDATE; not a certified area or a global minimum",
            "original_candidate": "../" + stem + ".json",
            "validation_report": "../" + report_name,
            "area_estimate": estimate,
            "motion_audit": audit,
        })
        check, zz, ff = geo.load(target)
        assert np.array_equal(z, zz) and np.array_equal(f, ff)
        row["retained_file_sha256"] = hashlib.sha256(target.read_bytes()).hexdigest()
        rows.append(row)

    logs = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(ROOT.glob("*.log.json"))]
    result = {
        "date": "2026-09-08",
        "normalization": "Each star arm has length 1; filled polygons have circumradius 1.",
        "problem": "Continuous planar rigid motion with a full lifted 360-degree turn; backtracking allowed.",
        "search_restriction": "Closed (n+1)-sector equivariant PL motions with joint centre/angle optimization.",
        "not_proven": ["Global optimality", "Certified area enclosures", "Seven-decimal accuracy", "Exhaustive search of symmetries/topologies"],
        "completed_optimization_runs": len(logs),
        "recorded_objective_evaluations": sum(d["calls"] for d in logs),
        "sum_of_recorded_run_seconds_not_wall_time": sum(d["seconds"] for d in logs),
        "software": {"python": platform.python_version(), "numpy": np.__version__,
                     "scipy": scipy.__version__, "shapely": shapely.__version__,
                     "geos": shapely.geos_version_string},
        "rows": rows,
    }
    (ROOT / "summary.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
