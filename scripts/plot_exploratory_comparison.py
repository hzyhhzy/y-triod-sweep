"""Plot the certified seed and the best exploratory Y-triod boundary."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from optimize_local import expand_numpy, expanded_orientation_times


ROOT = Path(__file__).resolve().parents[1]


def cross(a: complex, b: complex) -> float:
    return a.real * b.imag - a.imag * b.real


def load_motion(candidate: Path):
    raw = json.loads(candidate.read_text())
    base = np.asarray(raw["control_points_re_im"], dtype=float)
    xy = expand_numpy(base)
    knots = xy[:, 0] + 1j * xy[:, 1]
    times = expanded_orientation_times(raw, len(knots) - 1)
    return raw, knots, times


def seam(piece: int, knots: np.ndarray, times: np.ndarray):
    n = len(knots) - 1
    t = times[piece + 1]
    c = knots[piece + 1]
    u = np.exp(1j * t)
    vl = (knots[piece + 1] - knots[piece]) / (times[piece + 1] - times[piece])
    right = (piece + 1) % n
    vr = (knots[right + 1] - knots[right]) / (times[right + 1] - times[right])
    ql = np.clip(cross(vl, u), 0.0, 1.0)
    qr = np.clip(cross(vr, u), 0.0, 1.0)
    return c + ql * u, c + qr * u


def sample_arc(arc: dict, knots: np.ndarray, times: np.ndarray, count: int = 5):
    kind = arc["kind"]
    if kind == "R-auto":
        return np.asarray([complex(*arc["z_start"]), complex(*arc["z_stop"])])
    piece = int(arc["piece"])
    start, stop = float(arc["parameter_start"]), float(arc["parameter_stop"])
    parameters = np.linspace(start, stop, 2 if kind == "R" else count)
    if kind == "R":
        a, b = seam(piece, knots, times)
        return a + parameters * (b - a)
    t0, t1 = times[piece], times[piece + 1]
    velocity = (knots[piece + 1] - knots[piece]) / (t1 - t0)
    centre = knots[piece] + velocity * (parameters - t0)
    unit = np.exp(1j * parameters)
    if kind == "P":
        return centre + unit
    q = np.clip(
        velocity.real * unit.imag - velocity.imag * unit.real, 0.0, 1.0
    )
    return centre + q * unit


def boundary(candidate: Path, topology: Path):
    raw, knots, times = load_motion(candidate)
    topo = json.loads(topology.read_text())
    segments = [(arc["kind"], sample_arc(arc, knots, times)) for arc in topo["arcs"]]
    points = np.concatenate([values[:-1] for _kind, values in segments] + [segments[-1][1][-1:]])
    return raw, topo, segments, points


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--baseline-candidate", type=Path, default=ROOT / "data" / "candidate_m96.json")
    parser.add_argument("--baseline-topology", type=Path, default=ROOT / "data" / "boundary_cycle_n18432.json")
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--topology", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--points-output", type=Path)
    args = parser.parse_args()

    _br, bt, _bs, baseline = boundary(args.baseline_candidate, args.baseline_topology)
    cr, ct, current_segments, current = boundary(args.candidate, args.topology)
    baseline_area = float(json.loads((ROOT / "results" / "summary.json").read_text())["analytic_area_center"])
    current_area = float(ct["area"])

    fig, axes = plt.subplots(1, 2, figsize=(11.4, 5.25), constrained_layout=True)
    ax, zoom = axes
    ax.plot(baseline.real, baseline.imag, color="#9ba3ad", lw=1.25,
            label=f"Certified seed  {baseline_area:.12f}")
    ax.plot(current.real, current.imag, color="#1769aa", lw=1.15,
            label=f"Exploratory best  {current_area:.12f}")
    ax.set_title("Whole swept boundary")
    ax.set_aspect("equal")
    ax.axis("off")
    ax.legend(loc="lower center", frameon=False, fontsize=9)

    colors = {"P": "#1769aa", "E": "#db7c19", "R": "#7b4bb7", "R-auto": "#7b4bb7"}
    xmax = max(z.real.max() for _kind, z in current_segments)
    for kind, values in current_segments:
        if values.real.max() > xmax - 0.006:
            zoom.plot(values.real, values.imag, color=colors[kind], lw=1.35)
    zoom.plot(baseline.real, baseline.imag, color="#9ba3ad", lw=0.9, alpha=0.7)
    close = current[current.real > xmax - 0.006]
    zoom.set_xlim(xmax - 0.006, xmax + 0.00035)
    extent = max(0.004, 1.12 * np.max(np.abs(close.imag)))
    zoom.set_ylim(-extent, extent)
    zoom.set_aspect("equal", adjustable="box")
    zoom.set_title("East-tip topology (magnified)")
    zoom.set_xlabel("x")
    zoom.set_ylabel("y")
    zoom.grid(alpha=0.16, lw=0.5)
    for kind, label in (("P", "tip P"), ("E", "fold H"), ("R", "radial seam")):
        zoom.plot([], [], color=colors[kind], lw=1.6, label=label)
    zoom.plot([], [], color="#9ba3ad", lw=1.0, label="seed")
    zoom.legend(frameon=False, fontsize=8, loc="best")
    fig.suptitle(
        f"Y-triod sweep: improvement {baseline_area-current_area:.12g}  "
        f"({baseline_area:.12f} → {current_area:.12f})",
        fontsize=12,
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(args.output, dpi=220)
    plt.close(fig)

    if args.points_output:
        def reduced(z):
            stride = max(1, len(z) // 720)
            out = z[::stride]
            return [[round(float(v.real), 7), round(float(v.imag), 7)] for v in out]
        payload = {
            "baseline_area": baseline_area,
            "current_area": current_area,
            "improvement": baseline_area - current_area,
            "baseline": reduced(baseline),
            "current": reduced(current),
        }
        args.points_output.write_text(json.dumps(payload, separators=(",", ":")) + "\n")

    summary = {
        "status": "exploratory numerical analytic result; not interval-certified",
        "baseline_candidate": str(args.baseline_candidate.resolve().relative_to(ROOT)),
        "baseline_area": baseline_area,
        "candidate": str(args.candidate.resolve().relative_to(ROOT)),
        "topology": str(args.topology.resolve().relative_to(ROOT)),
        "area": current_area,
        "improvement": baseline_area - current_area,
        "topology_oracle_n": int(ct["topology_oracle_n"]),
        "source_arcs": int(ct["source_arcs"]),
        "max_root_residual": float(ct["max_root_residual"]),
        "failed_intersections": len(ct.get("failed_intersections", [])),
        "minimum_half_timing_step": float(np.diff(np.asarray(cr["sector_orientation_fractions_half"])).min()),
        "orientation_backtracking_intervals": int(np.count_nonzero(np.diff(np.asarray(cr["sector_orientation_fractions_half"])) < 0)),
    }
    result_path = ROOT / "results" / "exploratory_best_summary.json"
    result_path.write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))
    print(args.output)


if __name__ == "__main__":
    main()
