"""Build a local-only copy of the existing player with the new four-cross.

The public repository and github.io checkout are inputs only, never outputs.
Other arm counts keep their existing embedded data byte-for-byte in meaning.
Historical 4-only builder: use multi-shape-envelope-search/build_player.py for
the current all-shape preview. An expanded page is never silently overwritten.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
from pathlib import Path

import numpy as np
import shapely
from threadpoolctl import threadpool_limits

import envelope as env

ROOT=Path(__file__).resolve().parent
WORKSPACE=ROOT.parent
SOURCE=WORKSPACE/"y-triod-sweep"/"regular-stars"/"rotation-player.html"


def replace_once(text,old,new):
    if text.count(old)!=1:
        raise ValueError(f"Expected one template match: {old[:100]!r}")
    return text.replace(old,new,1)


def polygon_payload(geometry):
    polys=[geometry] if geometry.geom_type=="Polygon" else list(geometry.geoms)
    def ring(coords):
        return [[round(float(x),9),round(float(y),9)] for x,y in coords]
    return [{"outer":ring(p.exterior.coords),"holes":[ring(r.coords) for r in p.interiors]}
            for p in polys if p.geom_type=="Polygon"]


def inclusion_test(geometry,z,f):
    c,a=env.full_nodes(z,f)
    shapely.prepare(geometry)
    times=np.r_[0.,(np.arange(19)+.38196601125)/19,1.]
    rho=np.linspace(-1,1,81)
    tested=0
    for j in range(len(c)-1):
        cc=c[j]+(c[j+1]-c[j])*times
        aa=a[j]+(a[j+1]-a[j])*times
        for k in range(2):
            points=cc[:,None]+rho[None,:]*np.exp(1j*(aa[:,None]+k*np.pi/2))
            pts=shapely.points(np.column_stack((points.real.ravel(),points.imag.ravel())))
            inside=shapely.covers(geometry,pts)
            tested+=len(pts)
            if not np.all(inside):
                distance=float(np.max(shapely.distance(geometry,pts[~inside])))
                raise ValueError(f"Display outline misses {np.sum(~inside)} bar samples by up to {distance}")
    return tested


def main():
    threadpool_limits(1)
    ap=argparse.ArgumentParser()
    ap.add_argument("--candidate",type=Path,default=ROOT/"joint40_from20.json")
    ap.add_argument("--output",type=Path,default=WORKSPACE/"regular-star-sweeps-preview.html")
    ap.add_argument("--q",type=int,default=128)
    args=ap.parse_args()
    # Refuse to write into either public checkout, including accidental CLI use.
    target=args.output.resolve()
    if not target.is_relative_to(WORKSPACE) or target.is_relative_to(WORKSPACE/"y-triod-sweep"):
        raise ValueError("Preview output must stay in the workspace, outside the GitHub repository")
    if target.exists() and 'data-shape="triangle"' in target.read_text(encoding="utf-8"):
        raise ValueError("Expanded preview already exists. Use multi-shape-envelope-search/build_player.py, or choose a different --output for the historical 4-only preview.")
    html=SOURCE.read_text(encoding="utf-8")
    source_hash=hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    match=re.search(r"const DATA = (\{.*\});\r?\nconst canvas",html,re.S)
    if match is None:
        raise ValueError("Existing player DATA not found")
    data=json.loads(match[1])
    original_data=json.loads(match[1])
    _,z,f=env.load(args.candidate)
    if len(z)!=40:
        raise ValueError("Expected the retained 40-interval candidate")
    g=env.geometry(z,f,args.q)
    c,a=env.full_nodes(z,f)
    # Endpoint and fold curves have second derivative norms bounded by da^2
    # and 2*abs(dc*da), respectively, on each original motion interval.
    dc,da=np.diff(c),np.diff(a)
    chord_guard=float(max(np.max(da*da),np.max(2*np.abs(dc*da)))/(8*args.q**2))
    simplify=5e-8  # < .03 screen pixels even near the 1024x zoom limit.
    guard=simplify+chord_guard+2e-9
    outline=g.simplify(simplify,preserve_topology=True).buffer(
        guard/math.cos(math.pi/16),quad_segs=4,join_style="round")
    polygons=polygon_payload(outline)
    rebuilt=shapely.union_all([shapely.Polygon(p["outer"],p["holes"]) for p in polygons])
    if not rebuilt.is_valid or not rebuilt.covers(g):
        raise ValueError("Rounded display outline does not contain the input fold geometry")
    tested=inclusion_test(rebuilt,z,f)
    data["4"]={"n":4,"symmetry":5,"area":"2.0165604","outlineQ":args.q,
               "outlineMethod":"fold · 包络","backtracking":True,
               "base":[[float(v.real),float(v.imag)] for v in z],
               "fractions":[float(v) for v in f],"polygons":polygons,
               "bounds":[float(v) for v in rebuilt.bounds],
               "candidate":"joint40_from20.json","displayGuard":guard,
               "areaStatus":"numerical estimate, not an exact certificate"}
    for n in ("3","5","6"):
        assert data[n]==original_data[n]
    html=html[:match.start(1)]+json.dumps(data,separators=(",",":"),ensure_ascii=False)+html[match.end(1):]
    html=replace_once(html,"<title>Regular unit-ray star path player</title>",
                      "<title>New four-ray candidate · 新四射线本地预览</title>")
    html=replace_once(html,"  <p class=\"intro\">", "  <p class=\"intro\">Local preview · 本地预览：四射线已替换为本轮新候选，面积约 2.0165604（每臂长 1）；3、5、6 射线保持原数据。<br>")
    html=replace_once(html,'data-n="3" aria-pressed="true"','data-n="3" aria-pressed="false"')
    html=replace_once(html,'data-n="4" aria-pressed="false"','data-n="4" aria-pressed="true"')
    html=replace_once(html,"let selectedN = 3;","let selectedN = 4;")
    html=replace_once(html,'resolutionValue.textContent = `q = ${dataset.outlineQ}`;',
                      'resolutionValue.textContent = `${dataset.outlineMethod ? dataset.outlineMethod + ", " : ""}q = ${dataset.outlineQ}`;')
    # Include every actual PL centre knot. A non-divisible uniform grid cuts
    # corners and becomes visibly wrong when the user zooms in on this motion.
    html=replace_once(html,"const samples = Math.max(720, dataset.base.length * dataset.symmetry * 2);",
                      "const intervals = dataset.base.length * dataset.symmetry;\n    const samples = Math.ceil(Math.max(720, intervals * 2) / intervals) * intervals;")
    html=replace_once(html,"strokePolyline(loop, project, Math.max(1, Math.floor(state.local * (loop.length - 1))));",
                      "const trailEnd = Math.floor(state.local * (loop.length - 1));\n  const traveled = loop.slice(0, trailEnd + 1);\n  traveled.push(state.centre);\n  strokePolyline(traveled, project, traveled.length - 1);")
    target.write_text(html,encoding="utf-8")
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()==source_hash
    report={"output":str(target),"source":str(SOURCE),"source_sha256":source_hash,
            "candidate":str(args.candidate),"default_rays":4,"other_datasets_unchanged":True,
            "bytes":target.stat().st_size,"q":args.q,"vertices":int(shapely.get_num_coordinates(rebuilt)),
            "reported_area":data["4"]["area"],"display_outline_area":float(rebuilt.area),
            "simplification_tolerance":simplify,"chord_guard":chord_guard,"total_display_guard":guard,
            "contains_input_fold_geometry":True,"tested_bar_points":tested,"uncovered_points":0,
            "warning":"display is a numerically guarded approximation, not an area certificate"}
    (ROOT/"preview_build.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,indent=2),flush=True)


if __name__=="__main__":
    main()
