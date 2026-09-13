"""Export current six-shape metadata and matched scientific figures.

Read the standalone player and its exact source JSONs. Do not optimize,
change source trajectories, certify areas, or access either remote repository.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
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
         "6": "6 unit rays", "triangle": "Filled triangle (R = 1)", "square": "Filled square (R = 1)"}
FILES = {"3": "n3.png", "4": "n4-cross.png", "5": "n5.png", "6": "n6.png",
         "triangle": "triangle.png", "square": "square.png"}


def payload():
    html = (MODULE / "rotation-player.html").read_text(encoding="utf-8")
    return json.loads(re.search(r"const DATA = (\{.*\});\r?\nconst canvas", html, re.S)[1])


def candidate_sha256(path):
    """Hash UTF-8 text with LF newlines, matching this repo's Git attributes."""
    return hashlib.sha256(path.read_text(encoding="utf-8").encode("utf-8")).hexdigest()


def plot_dataset(ax, key, d):
    for polygon in d["polygons"]:
        coords, codes = [], []
        for ring in [polygon["outer"], *polygon["holes"]]:
            coords.extend(ring)
            codes.extend([PlotPath.MOVETO] + [PlotPath.LINETO]*(len(ring)-2) + [PlotPath.CLOSEPOLY])
        ax.add_patch(PathPatch(PlotPath(coords, codes), facecolor="#c8e1ff",
                               edgecolor="#247bd1", linewidth=.65))
    z = np.array([complex(*p) for p in d["base"]])
    sym, n = d["symmetry"], d["n"]
    om = np.exp(-2j*np.pi/sym)
    loop = np.r_[np.concatenate([z*om**k for k in range(sym)]), z[0]]
    ax.plot(loop.real, loop.imag, color="#65778b", linewidth=.65, linestyle=(0, (3, 3)))
    f = np.array(d["fractions"])
    phase = .37*sym
    sector = int(phase)
    t = (phase-sector)*len(z)
    j, u = int(t), t-int(t)
    end = z[j+1] if j+1 < len(z) else om*z[0]
    c = ((1-u)*z[j]+u*end)*om**sector
    angle = (sector+(1-u)*f[j]+u*f[j+1])*2*np.pi/(n*sym)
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
    area = d["area"] if d.get("kind") != "solid" else f'{d["areaEstimate"]:.5f}'
    ax.set_title(f"{NAMES[key]}\nArea ≈ {area}", fontsize=12)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-figures", action="store_true")
    args = ap.parse_args()
    data = payload()
    rows = []
    for key, d in data.items():
        source = REPO / d["candidate"]
        raw = json.loads(source.read_text(encoding="utf-8"))
        assert d["base"] == raw["sector_knots_re_im"]
        assert d["fractions"] == raw["sector_orientation_fractions"]
        steps = np.diff(d["fractions"])
        rows.append({
            "shape": key, "name": NAMES[key], "kind": d["kind"],
            "normalization": "circumradius 1; filled interior" if d["kind"] == "solid" else "every arm length 1",
            "area_estimate": d["areaEstimate"],
            "suggested_decimal_places": 5 if d["kind"] == "solid" else 7,
            "status": "Numerical candidate, not certified digits or a global minimum",
            "candidate": d["candidate"], "candidate_sha256": candidate_sha256(source),
            "knots_per_sector": len(d["base"]), "symmetry_order": d["symmetry"],
            "backtracking": bool(np.any(steps < 0)),
            "backward_degrees_one_cycle": float(-np.minimum(steps, 0).sum()*360/d["n"]),
            "net_degrees_one_cycle": 360/d["n"], "cycles_for_literal_360": d["n"],
            "previous_reference_area": d["baselineArea"],
            "gain_over_previous_reference": d["baselineArea"]-d["areaEstimate"],
            **({"five_ray_research": d["research"]} if "research" in d else {}),
        })
        if not args.no_figures:
            fig, ax = plt.subplots(figsize=(6.4, 6.4), dpi=180)
            plot_dataset(ax, key, d)
            fig.text(.5, .012, "Numerical construction · no global optimality claim", ha="center", fontsize=8, color="#65778b")
            fig.tight_layout(rect=(0, .025, 1, 1), pad=.6)
            fig.savefig(MODULE/"figures"/FILES[key], facecolor="white")
            plt.close(fig)
    if not args.no_figures:
        fig, axes = plt.subplots(2, 3, figsize=(14.4, 9.6), dpi=125)
        for ax, (key, d) in zip(axes.flat, data.items()):
            plot_dataset(ax, key, d)
        fig.tight_layout(pad=1.3)
        fig.savefig(MODULE/"figures/current-overview.png", facecolor="white")
        plt.close(fig)
    result = {
        "integration_date": "2026-09-13", "research_checkpoint": "2026-09-08",
        "candidate_checksum_convention": "SHA-256 of UTF-8 source text with LF newlines, as stored by Git",
        "player": "regular-stars/rotation-player.html", "rows": rows,
        "five_ray_selection": "Independently cross-checked 32-interval representative; later ~5e-8 local refinements are not the headline.",
        "theory": {"summary": "star-spike-structure/THEORY.md",
                   "large_n_proof": "star-spike-structure/LARGE_N_LIMIT.md",
                   "large_n_result": "A_n -> pi for equally spaced unit rays and unrestricted continuous full-turn motions",
                   "fixed_n_infinite_spike_optimality": "Unresolved"},
        "historical_certificate": "regular-stars/n4-cross/strict_verification.json",
    }
    (MODULE/"current-constructions.json").write_text(json.dumps(result, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
    print(json.dumps({"shapes": list(data), "rows": len(rows), "figures": not args.no_figures}))


if __name__ == "__main__":
    main()
