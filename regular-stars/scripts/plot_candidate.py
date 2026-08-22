"""Render a stored unit-ray regular-star swept set and its centre loop."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from search_equal_rays import sampled_motion, shapely, swept_geometry


def fill_polygon(axis, polygon, face, edge) -> None:
    exterior = np.asarray(polygon.exterior.coords)
    axis.fill(exterior[:, 0], exterior[:, 1], facecolor=face, edgecolor=edge, linewidth=0.7)
    for ring in polygon.interiors:
        if float(shapely.polygons(ring).area) <= 1e-9:
            continue
        points = np.asarray(ring.coords)
        axis.fill(points[:, 0], points[:, 1], facecolor="white", edgecolor=edge, linewidth=0.5)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("candidate", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--q", type=int, default=128)
    parser.add_argument("--pose", type=float, default=0.35, help="position on one closed centre loop")
    args = parser.parse_args()

    raw = json.loads(args.candidate.read_text(encoding="utf-8"))
    n = int(raw["n_arms"])
    arm_length = float(raw.get("arm_length", 1.0))
    if abs(arm_length - 1.0) > 1e-12:
        raise ValueError("public regular-star candidates must use unit-length rays")
    base = np.asarray([complex(*point) for point in raw["sector_knots_re_im"]])
    fractions = np.asarray(raw["sector_orientation_fractions"], dtype=float)

    geometry = swept_geometry(base, fractions, n, args.q, arm_length=arm_length)
    geometry = geometry.simplify(2e-6, preserve_topology=True)
    polygons = [geometry] if geometry.geom_type == "Polygon" else list(geometry.geoms)
    centres, angles = sampled_motion(base, fractions, n, 8)
    pose_index = min(len(centres) - 1, max(0, round(args.pose * (len(centres) - 1))))
    centre = centres[pose_index]
    theta = angles[pose_index]

    figure, axis = plt.subplots(figsize=(7.2, 7.2), dpi=180)
    for polygon in polygons:
        fill_polygon(axis, polygon, "#c8e1ff", "#247bd1")
    loop, _ = sampled_motion(base, fractions, n, 1)
    axis.plot(loop.real, loop.imag, color="#666666", linewidth=0.9, linestyle=(0, (3, 3)))
    for k in range(n):
        endpoint = centre + arm_length * np.exp(1j * (theta + 2 * np.pi * k / n))
        axis.plot([centre.real, endpoint.real], [centre.imag, endpoint.imag], color="#0b63ce", linewidth=1.35)
    axis.scatter([centre.real], [centre.imag], s=13, color="#0b63ce", zorder=4)
    axis.set_aspect("equal", adjustable="box")
    axis.set_axis_off()
    axis.margins(0.035)
    axis.set_title(f"{n} unit rays — numerical sweep candidate", fontsize=12)
    figure.tight_layout(pad=0.6)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    # Keep a fixed square canvas so README comparison panels align exactly.
    figure.savefig(args.output, facecolor="white")
    plt.close(figure)
    print(json.dumps({"output": str(args.output), "render_q": args.q, "raw_area": float(geometry.area)}))


if __name__ == "__main__":
    main()
