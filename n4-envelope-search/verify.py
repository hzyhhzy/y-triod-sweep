"""Independent numerical checks and a conservative floating-point cover.

The direct hull and parameter-triangulation evaluators are from the earlier
audit, not the fold-sheet implementation used by the new optimizer.
This is a numerical cross-check, not an exact-arithmetic proof.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import shapely
from threadpoolctl import threadpool_limits

import envelope as env

ROOT=Path(__file__).resolve().parent
if not (ROOT.parent/"polygon-sweep-study"/"archive-audit"/"cross").is_dir():
    # The public snapshot does not redistribute the third-party archive.
    # Use our portable, fold-independent endpoint-hull checker instead.
    if __name__ != "__main__":
        raise ImportError("Historical audit imports are unavailable; use the portable multi-shape checker.")
    import runpy
    portable = ROOT.parent/"multi-shape-envelope-search"/"validate.py"
    sys.path.insert(0, str(portable.parent))
    runpy.run_path(str(portable), run_name="__main__")
    raise SystemExit(0)
sys.path.insert(0,str(ROOT.parent/"polygon-sweep-study"/"archive-audit"/"cross"))
from geometry import swept_geometry,extrapolate
from validate import independent_area


def motion_test(z,f,q=128):
    c,a=env.full_nodes(z,f)
    g=env.geometry(z,f,q)
    dc,da=np.diff(c),np.diff(a)
    tol=float(max(np.max(da*da),np.max(2*np.abs(dc*da)))/(8*q*q)+2e-11)
    padded=g.buffer(tol*1.01,quad_segs=16)
    shapely.prepare(padded)
    fractions=np.r_[0.,(np.arange(19)+.38196601125)/19,1.]
    ss=np.linspace(-1,1,81)
    tested,missed,maxdistance=0,0,0.
    for j in range(len(c)-1):
        cc=c[j]+dc[j]*fractions
        aa=a[j]+da[j]*fractions
        for bar in range(2):
            points=cc[:,None]+np.exp(1j*(aa[:,None]+bar*np.pi/2))*ss[None,:]
            pts=shapely.points(np.column_stack((points.real.ravel(),points.imag.ravel())))
            covered=shapely.covers(padded,pts)
            tested+=len(pts)
            missed+=int(np.sum(~covered))
            if not np.all(covered):
                maxdistance=max(maxdistance,float(np.max(shapely.distance(g,pts[~covered]))))
    return {"arm_length":1,"sectors_per_closed_cycle":5,"lifted_net_rotation_degrees":90.,
            "literal_full_turn":"repeat the closed cycle four times; same swept set",
            "center_closure_residual":float(abs(c[-1]-c[0])),
            "angle_seam_residual":float(abs(a[-1]-np.pi/2)),
            "backward_travel_degrees_per_closed_cycle":float(-np.minimum(da,0).sum()*180/np.pi),
            "max_backward_segment_degrees":float(-min(0.,np.min(da))*180/np.pi),
            "sampled_points":tested,"boundary_padding":tol*1.01,"uncovered_sampled_points":missed,
            "max_distance_of_uncovered_points":maxdistance,
            "warning":"sampled inclusion is not a continuous-time certificate"}


def main():
    threadpool_limits(1)
    ap=argparse.ArgumentParser()
    ap.add_argument("candidate")
    ap.add_argument("--output",default=str(ROOT/"verification.json"))
    ap.add_argument("--direct-q",type=int,nargs="+",default=[128,256,512])
    ap.add_argument("--independent-q",type=int,nargs="+",default=[16,32,64])
    args=ap.parse_args()
    raw,z,f=env.load(args.candidate)
    report={"candidate":args.candidate,"status":"independent numerical verification; not a rigorous certificate",
            "fold":[],"direct":[],"triangulation":[]}
    dest=Path(args.output)
    def record(key,value):
        if isinstance(report.get(key),list):
            report[key].append(value)
        else:
            report[key]=value
        dest.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
        print(json.dumps({key:value}),flush=True)
    for q in (32,64,128,256):
        t=time.perf_counter()
        record("fold",{"q":q,"area":env.area(z,f,q),"seconds":time.perf_counter()-t})
    a128,a256=[v["area"] for v in report["fold"][-2:]]
    record("fold_intercept",(4*a256-a128)/3)
    record("motion",motion_test(z,f))
    for q in args.direct_q:
        t=time.perf_counter()
        g=swept_geometry(z,f,n=4,q=q)
        max_da=float(np.max(np.abs(np.diff(f)))*env.DELTA/q)
        eps=1-math.cos(max_da/2)
        outer=g.buffer((eps+2e-11)/math.cos(math.pi/64),quad_segs=16)
        record("direct",{"q":q,"area":float(g.area),"continuous_time_chord_error":eps,
                         "floating_outer_area":float(outer.area),"seconds":time.perf_counter()-t})
    if len(report["direct"])>=3:
        rows=report["direct"][-3:]
        record("direct_intercept",extrapolate([v["q"] for v in rows],[v["area"] for v in rows]))
    for q in args.independent_q:
        t=time.perf_counter()
        record("triangulation",{"q":q,"area":independent_area(z,f,n=4,q=q,nrho=4),"seconds":time.perf_counter()-t})
    if len(report["triangulation"])>=3:
        rows=report["triangulation"][-3:]
        record("triangulation_intercept",extrapolate([v["q"] for v in rows],[v["area"] for v in rows]))
    estimate=report["fold_intercept"]
    record("comparison",{"current_area_estimate":estimate,"half_arm_area_estimate":estimate/4,
                         "previous_fold_intercept":2.01719359895,
                         "improvement_over_previous":2.01719359895-estimate,
                         "remaining_to_target_2":estimate-2})


if __name__=="__main__":
    main()
