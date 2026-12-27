"""Embed all retained local motions in the existing single-file preview.

Only the repository player's generated DATA and this directory's build report
change. The historical player remains an input. Display guards are not formal
area certificates. Full polygon interiors are checked, not only vertices.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from pathlib import Path

import numpy as np
import shapely
from threadpoolctl import threadpool_limits

import geometry as geo


ROOT = Path(__file__).resolve().parent
WORK = ROOT.parent
SOURCE = WORK / "regular-stars/legacy-rotation-player.html"
TARGET = WORK / "regular-stars/rotation-player-2026-09.html"
DATA_PATTERN = r"const DATA = (\{.*\});\r?\nconst canvas"


def polygon_payload(g):
    polys = [g] if g.geom_type == "Polygon" else list(g.geoms)
    def ring(coords):
        return [[round(float(x), 9), round(float(y), 9)] for x, y in coords]
    return [{"outer": ring(p.exterior.coords), "holes": [ring(r.coords) for r in p.interiors]}
            for p in polys if p.geom_type == "Polygon"]


def inclusion_test(g, raw, z, f):
    n = int(raw.get("n_arms", raw.get("n_sides")))
    sym = raw.get("symmetry_order", n + 1)
    omega = np.exp(-2j * np.pi / sym)
    c = np.r_[z, omega * z[0]]
    a = f * (2 * np.pi / (n * sym))
    times = np.r_[0., (np.arange(19) + .38196601125) / 19, 1.]
    rho = np.linspace(0, 1, 81)
    solid = raw.get("kind") == "solid"
    tested = 0
    shapely.prepare(g)
    for k in range(sym):
        for j in range(len(z)):
            cc = (c[j] + (c[j + 1] - c[j]) * times) * omega**k
            aa = a[j] + (a[j + 1] - a[j]) * times + k * 2 * np.pi / (n * sym)
            if solid:
                verts = cc[:, None] + np.exp(1j * (aa[:, None] + raw.get("vertex_phase", 0.)
                                                   + 2 * np.pi * np.arange(n)[None, :] / n))
                shapes = shapely.polygons(np.stack((verts.real, verts.imag), axis=-1))
                inside = shapely.covers(g, shapes)
                tested += len(shapes)
                if not inside.all():
                    outside = shapely.difference(shapes[~inside], g)
                    raise ValueError(f"Display misses filled poses: maximum outside area {shapely.area(outside).max()}")
            else:
                for arm in range(n):
                    points = cc[:, None] + rho[None, :] * np.exp(1j * (aa[:, None] + arm * 2 * np.pi / n))
                    shapes = shapely.points(np.column_stack((points.real.ravel(), points.imag.ravel())))
                    inside = shapely.covers(g, shapes)
                    tested += len(shapes)
                    if not inside.all():
                        raise ValueError(f"Display misses arm points: maximum distance {shapely.distance(g, shapes[~inside]).max()}")
    return {"tested": tested, "unit": "complete filled poses" if solid else "arm points", "uncovered": 0}


def build_dataset(path, key, area, label, note, baseline):
    raw, z, f = geo.load(path)
    n = int(raw.get("n_arms", raw.get("n_sides")))
    sym = int(raw.get("symmetry_order", n + 1))
    kind = raw.get("kind", "rays")
    q = 128
    g = geo.geometry(raw, z, f, q)
    dc = np.diff(np.r_[z, np.exp(-2j * np.pi / sym) * z[0]])
    da = np.diff(f) * 2 * np.pi / (n * sym)
    perpendicular = max(abs(p - b * np.real(np.conj(p) * b) / abs(b)**2)
                        for p, b in geo.edges(n, kind, raw.get("vertex_phase", 0.)))
    # Boundary second derivatives: endpoints <= da^2; edge-fold curve
    # <= da^2 * |p_perpendicular| + 2 * |dc*da|. Event splits only
    # shorten sampling steps. This guard protects visualization, not proofs.
    chord_guard = float(max(np.max(da**2), np.max(da**2 * perpendicular + 2 * abs(dc * da))) / (8 * q*q))
    tolerance = 5e-8
    guard = tolerance + chord_guard + 2e-9
    outline = g.simplify(tolerance, preserve_topology=True).buffer(
        guard / math.cos(math.pi / 16), quad_segs=4, join_style="round")
    polygons = polygon_payload(outline)
    rebuilt = shapely.union_all([shapely.Polygon(p["outer"], p["holes"]) for p in polygons])
    if not rebuilt.is_valid or not rebuilt.covers(g):
        raise ValueError(f"{key}: rounded display does not contain the numerical fold geometry")
    check = inclusion_test(rebuilt, raw, z, f)
    dataset = {
        "id": key, "n": n, "kind": kind, "label": label, "symmetry": sym,
        "vertexPhase": raw.get("vertex_phase", 0.), "area": f"{area:.7f}",
        "areaEstimate": area, "baselineArea": baseline, "note": note,
        "outlineQ": q, "outlineMethod": "fold · 包络", "backtracking": bool(np.any(np.diff(f) < 0)),
        "base": [[float(v.real), float(v.imag)] for v in z],
        "fractions": [float(v) for v in f], "polygons": polygons,
        "bounds": [float(v) for v in rebuilt.bounds], "displayGuard": guard,
        "candidate": path.relative_to(WORK).as_posix(),
        "areaStatus": "Numerical estimate; not certified digits or a global minimum",
    }
    record = {
        "dataset": key, "candidate": dataset["candidate"], "q": q,
        "area_estimate": area, "display_outline_area": float(rebuilt.area),
        "vertices": int(shapely.get_num_coordinates(rebuilt)),
        "chord_guard": chord_guard, "total_display_guard": guard,
        "contains_numerical_fold_geometry": True, "inclusion_check": check,
    }
    return dataset, record


def main():
    threadpool_limits(1)
    source_hash = hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    source = SOURCE.read_text(encoding="utf-8")
    old = json.loads(re.search(DATA_PATTERN, source, re.S)[1])
    summary = json.loads((ROOT / "summary.json").read_text(encoding="utf-8"))
    by_shape = {r["shape"]: r for r in summary["rows"]}
    specs = [
        ("3", "rays3", "3 rays · 三射线", "当前保留运动的角度单调。"),
        ("4", None, "4 rays · 十字", "保留先前新十字候选，允许回转。"),
        ("5", "rays5", "5 rays · 五射线",
         "新带刺分支：12 个急尖角，开角约 0.2660616°；每个净转 72° 的中心周期累计回转约 10.8050557°。"),
        ("6", "rays6", "6 rays · 六射线", "每个净转 60° 的中心周期累计回转约 0.933°。"),
        ("triangle", "triangle", "Filled triangle · 实心正三角形", "仅小幅改善；面积约 2.52749，当前角度单调。"),
        ("square", "square", "Filled square · 实心正方形", "仅微小改善；面积约 2.86634，当前角度单调。"),
    ]
    data, reports = {}, []
    for key, name, label, note in specs:
        if name is None:
            path = WORK / "n4-envelope-search/joint40_from20.json"
            area, baseline = 2.0165604, float(old[key]["area"])
        else:
            row = by_shape[name]
            path = ROOT / row["retained_candidate"]
            area, baseline = row["area_estimate_fold_extrapolation"], row["baseline_area_estimate"]
        if key == "5":
            verification = json.loads((WORK / "star-spike-structure/five-ray-followups/verification.json")
                                      .read_text(encoding="utf-8"))
            branch = next(b for b in verification["branches"] if b["name"] == "from4_best32")
            check = next(c for c in branch["checks"] if c["q"] == 512)
            path = WORK / "star-spike-structure/five-ray-followups/from4_best32.json"
            area = check["area"]
        dataset, report = build_dataset(path, key, area, label, note, baseline)
        if key == "5":
            control_row = by_shape["rays5"]
            control, control_report = build_dataset(
                ROOT / control_row["retained_candidate"], "5-control",
                control_row["area_estimate_fold_extrapolation"], "5 rays · 原本地无急尖角方案",
                "原本地预览中的 64 段方案：角度单调；未检出小于 30° 的急尖角，不等同于处处光滑。",
                baseline)
            dataset["control"] = control
            dataset["research"] = {
                "acuteCornerThresholdDegrees": 30,
                "acuteCornerCount": check["filtered_corner_count"],
                "minimumOpeningDegrees": check["minimum_acute_angle"],
                "backwardDegreesOneCycle": branch["backward_degrees_one_cycle"],
                "gainOverLocalControl": control["areaEstimate"] - area,
                "status": "Numerical candidate and corner diagnostics; no global optimality or formal area certificate.",
            }
            reports.append(control_report)
        if key in old:
            previous = old[key]
            previous.update(id=key + "-previous", kind="rays", vertexPhase=0., label=label,
                            note="来自原网页的旧方案；旧数据未重新优化。", areaEstimate=baseline)
            dataset["previous"] = previous
            b, p = dataset["bounds"], previous["bounds"]
            dataset["viewBounds"] = [min(b[0], p[0]), min(b[1], p[1]), max(b[2], p[2]), max(b[3], p[3])]
        else:
            dataset["viewBounds"] = dataset["bounds"]
        if dataset.get("control"):
            b, p = dataset["viewBounds"], dataset["control"]["bounds"]
            dataset["viewBounds"] = [min(b[0], p[0]), min(b[1], p[1]), max(b[2], p[2]), max(b[3], p[3])]
        data[key] = dataset
        reports.append(report)
        print(json.dumps(report), flush=True)

    html = TARGET.read_text(encoding="utf-8")
    match = re.search(DATA_PATTERN, html, re.S)
    if match is None:
        raise ValueError("Preview DATA marker missing; refusing an ambiguous replacement")
    payload = json.dumps(data, separators=(",", ":"), ensure_ascii=False)
    html = html[:match.start(1)] + payload + html[match.end(1):]
    TARGET.write_text(html, encoding="utf-8")
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest() == source_hash
    output = {"output": str(TARGET), "bytes": TARGET.stat().st_size,
              "source_html_sha256_unchanged": source_hash,
              "datasets": reports, "previous_ray_datasets_preserved": ["3", "4", "5", "6"],
              "warning": "Display guard and tests are floating-point checks, not mathematical certificates."}
    (ROOT / "player_build.json").write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(TARGET), "bytes": output["bytes"], "datasets": list(data)}), flush=True)


if __name__ == "__main__":
    main()
