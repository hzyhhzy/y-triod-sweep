"""Independent endpoint-hull continuous-cover checks for PL motions.

This uses no fold equations. For filled polygons, adjacent whole poses are
convex-hulled. For ray stars, adjacent poses of each ray are convex-hulled.
Buffering by max(delta_theta**2)/8 encloses rotational chord interpolation.
All boolean geometry remains floating point, not formally certified.
"""
from __future__ import annotations
import argparse,json,math,time
from pathlib import Path
import numpy as np
import shapely
from threadpoolctl import threadpool_limits
import geometry as geo


def explicit_motion(raw,z,f,q):
    n=int(raw.get("n_arms",raw.get("n_sides")));s=int(raw.get("symmetry_order",n+1))
    om=np.exp(-2j*np.pi/s);delta=2*np.pi/(n*s)
    a=np.arange(q)/q
    local=np.r_[z,om*z[0]]
    cc=(local[:-1,None]+np.diff(local)[:,None]*a).ravel()
    ff=(f[:-1,None]+np.diff(f)[:,None]*a).ravel()
    centres=np.r_[np.concatenate([cc*om**k for k in range(s)]),z[0]]
    angles=np.r_[np.concatenate([(ff+k)*delta for k in range(s)]),2*np.pi/n]
    return centres,angles


def independent(raw,z,f,q):
    n=int(raw.get("n_arms",raw.get("n_sides")))
    c,a=explicit_motion(raw,z,f,q)
    if raw.get("kind","rays")=="solid":
        v=c[:,None]+np.exp(1j*(a[:,None]+raw.get("vertex_phase",0.)+2*np.pi*np.arange(n)[None,:]/n))
        pairs=np.column_stack((v[:-1],v[1:]))
        polygons=shapely.convex_hull(shapely.multipoints(np.stack((pairs.real,pairs.imag),axis=-1)))
    else:
        polys=[]
        for k in range(n):
            u=np.exp(1j*(a+2*np.pi*k/n))
            p=np.column_stack((c[:-1],c[:-1]+u[:-1],c[1:]+u[1:],c[1:]))
            polys.append(shapely.convex_hull(shapely.multipoints(np.stack((p.real,p.imag),axis=-1))))
        polygons=np.concatenate(polys)
    g=shapely.union_all(polygons,grid_size=1e-11)
    guard=float(np.max(np.diff(a)**2)/8)+2e-10
    outer=g.buffer(guard/math.cos(math.pi/64),quad_segs=16)
    return {"q":q,"raw_area":float(g.area),"floating_outer_area":float(outer.area),"guard":guard}


def main():
    threadpool_limits(1)
    ap=argparse.ArgumentParser();ap.add_argument("candidate");ap.add_argument("--output")
    ap.add_argument("--q",type=int,nargs="+",default=[32,64,128]);args=ap.parse_args()
    raw,z,f=geo.load(args.candidate)
    report={"candidate":args.candidate,"status":"NUMERICAL_CANDIDATE; floating-point checks only","fold":[],"independent":[]}
    path=Path(args.output or str(Path(args.candidate).with_suffix(".validation.json")))
    def write():path.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    for q in (8,16,32):
        t=time.perf_counter();row={"q":q,"area":geo.area(raw,z,f,q),"seconds":time.perf_counter()-t}
        report["fold"].append(row);write();print(json.dumps({"fold":row}),flush=True)
    report["fold_intercept"]=(4*report["fold"][-1]["area"]-report["fold"][-2]["area"])/3
    n=int(raw.get("n_arms",raw.get("n_sides")));sym=int(raw.get("symmetry_order",n+1))
    report["motion"]={"net_angle_degrees_one_cycle":360/n,"repetitions_for_360":n,
                       "closure":"algebraic sector copies; explicit closed final point",
                       "backward_intervals_per_sector":int(np.sum(np.diff(f)<0)),
                       "total_backward_degrees_one_cycle":float(-np.minimum(np.diff(f),0).sum()*360/n),
                       "maximum_sector_excursion_degrees":float(np.max(f)-np.min(f))*360/(n*sym)}
    write()
    for q in args.q:
        t=time.perf_counter();row=independent(raw,z,f,q);row["seconds"]=time.perf_counter()-t
        report["independent"].append(row);write();print(json.dumps({"independent":row}),flush=True)
    if len(args.q)>=3:
        rows=report["independent"][-3:];h=1/np.array([r["q"] for r in rows],float)
        report["independent_intercept"]=float(np.linalg.solve(np.column_stack((np.ones(3),h,h*h)),[r["raw_area"] for r in rows])[0])
    write();print(json.dumps({k:v for k,v in report.items() if k not in ("fold","independent")}),flush=True)


if __name__=="__main__":main()
