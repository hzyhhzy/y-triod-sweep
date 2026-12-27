"""Export current eight-shape metadata and matched scientific figures.

Read the standalone player and its exact source JSONs. Do not optimize,
change source trajectories, certify areas, or access either remote repository.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import generate_rotation_videos as video
from matplotlib.collections import LineCollection
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.path import Path as PlotPath
from matplotlib.patches import PathPatch
import numpy as np

REPO = Path(__file__).resolve().parents[2]
MODULE = REPO / "regular-stars"
NAMES = {"3": "3 unit rays", "4": "4 unit rays", "5": "5 unit rays",
         "6": "6 unit rays", "7": "7 unit rays", "8": "8 unit rays", "triangle": "Filled triangle (R = 1)", "square": "Filled square (R = 1)"}
FILES = {"3": "n3.png", "4": "n4-cross.png", "5": "n5.png", "6": "n6.png", "7": "n7.png", "8": "n8.png",
         "triangle": "triangle.png", "square": "square.png"}


def payload():
    return video.player_geometry(REPO)


def candidate_sha256(path):
    """Hash UTF-8 text with LF newlines, matching this repo's Git attributes."""
    return hashlib.sha256(path.read_text(encoding="utf-8").encode("utf-8")).hexdigest()


def plot_dataset(ax, key, d):
    if d["hairs"]:
        ax.add_collection(LineCollection(d["hairs"], colors="#c94272", linewidths=.48, zorder=0))
    for polygon in d["polygons"]:
        coords, codes = [], []
        for ring in [polygon["outer"], *polygon["holes"]]:
            coords.extend(ring)
            codes.extend([PlotPath.MOVETO] + [PlotPath.LINETO]*(len(ring)-2) + [PlotPath.CLOSEPOLY])
        ax.add_patch(PathPatch(PlotPath(coords, codes), facecolor="#c8e1ff",
                               edgecolor="#247bd1", linewidth=.65))
    loop = np.array(video.sample_centre_loop(d))
    ax.plot(loop.real, loop.imag, color="#65778b", linewidth=.65, linestyle=(0, (3, 3)))
    state = video.loop_motion(d, .37)
    c, angle, n = state.centre, state.angle, d["n"]
    v = c+np.exp(1j*(angle+d.get("vertexPhase", 0)+2*np.pi*np.arange(n)/n))
    if d.get("kind") == "solid":
        ax.fill(v.real, v.imag, color="#e36a16", alpha=.2, linewidth=0)
        closed = np.r_[v, v[0]]
        ax.plot(closed.real, closed.imag, color="#e36a16", linewidth=1.2)
    else:
        for point in v:
            ax.plot([c.real, point.real], [c.imag, point.imag], color="#e36a16", linewidth=1.2)
    x0, y0, x1, y1 = d["bounds"]
    cx, cy, radius = (x0+x1)/2, (y0+y1)/2, max(x1-x0, y1-y0)*.53
    ax.set(xlim=(cx-radius, cx+radius), ylim=(cy-radius, cy+radius), aspect="equal")
    ax.set_axis_off()
    label = f'< {d["bound"]}' if d["kind"] == "rays" else f'≈ {d["estimate"]:.5f}'
    ax.set_title(f"{NAMES[key]}\nArea {label}", fontsize=12)


def index_row(key, d):
    solid = d["kind"] == "solid"
    assert candidate_sha256(REPO / d["candidate"]) == d["sha256"]
    row = {
        "shape": key, "name": NAMES[key], "kind": d["kind"],
        "normalization": "circumradius 1, filled interior" if solid else "every arm length 1",
        "status": "numerical estimate" if solid else "upper bound for a specific continuous motion",
        "candidate": d["candidate"], "candidate_sha256": d["sha256"],
        "backtracking": d["backtracking"], "net_degrees_one_cycle": 360/d["n"],
        "cycles_for_literal_360": d["n"], "symmetry_order": d["symmetry"],
    }
    if solid:
        row.update(area_estimate=d["estimate"])
    else:
        row.update(area_lower_bound=d["lower"], strict_upper_bound=d["bound"],
                   verified_cover_bound=d["full"], polygon_area=d["area"],
                   polygon_vertices=d["vertex"])
    if key == "4":
        row.update(knots_including_half_sector_endpoint=len(d["base"])+1,
                   levels=d["levels"], cells_per_half_sector=sum(d["cells"]),
                   extra_tip_area_bound=d["extra"], turning_stroke_count_bits=d["turnBits"],
                   infimum_upper_bound=d["area"], proof="regular-stars/research/dyadic-proof.md")
    else:
        row["knots_per_sector"] = len(d["base"])
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-figures", action="store_true")
    args = ap.parse_args()
    data = payload()
    rows = []
    for key, d in data.items():
        rows.append(index_row(key, d))
        if not args.no_figures and d["kind"] == "rays":
            fig, ax = plt.subplots(figsize=(6.4, 6.4), dpi=180)
            plot_dataset(ax, key, d)
            fig.text(.5, .012, "Pink shows selected tip segments at enlarged width" if key == "4" else "Covering polygon and a pose of the unit star", ha="center", fontsize=8, color="#65778b")
            fig.tight_layout(rect=(0, .025, 1, 1), pad=.6)
            fig.savefig(MODULE/"figures"/FILES[key], facecolor="white")
            plt.close(fig)
    if not args.no_figures:
        fig, axes = plt.subplots(2, 3, figsize=(14.4, 9.6), dpi=125)
        for ax, (key, d) in zip(axes.flat, list(data.items())[:6], strict=True):
            plot_dataset(ax, key, d)
        fig.tight_layout(pad=1.3)
        fig.savefig(MODULE/"figures/current-overview.png", facecolor="white")
        plt.close(fig)
    result = {
        "schema": 2, "area_convention": "planar union, no multiplicity, reversals allowed",
        "candidate_checksum_convention": "SHA-256 of UTF-8 source text with LF newlines, as stored by Git",
        "player": "regular-stars/rotation-player.html", "rows": rows,
        "theory": {"lower_bounds": "regular-stars/research/radial-bounds.md",
                   "large_n_proof": "regular-stars/research/asymptotics.md",
                   "large_n_result": "pi - A_n = Theta(1/n)",
                   "fixed_n_infinite_spike_optimality": "Unresolved"},
        "previous_index": "regular-stars/constructions-2026-09.json",
        "historical_certificate": "regular-stars/n4-cross/strict_verification.json",
    }
    (MODULE/"current-constructions.json").write_text(json.dumps(result, indent=2, ensure_ascii=False)+"\n", encoding="utf-8", newline="\n")
    print(json.dumps({"shapes": list(data), "rows": len(rows), "figures": not args.no_figures}))


if __name__ == "__main__":
    main()
