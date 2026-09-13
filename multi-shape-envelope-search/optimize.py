"""Joint centre/angle deformation search using fold-aware swept area.

The default deformation is a smooth field on the existing PL motion knots;
it changes the path, not just its sampling. Sector closure is algebraic.
No monotonic-angle constraints are imposed. Optional nonmonotone starts
perturb angle and centre together. Output requires independent validation.
"""
from __future__ import annotations

import argparse
import json
import math
import time
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from threadpoolctl import threadpool_limits
import geometry as geo


class BudgetReached(Exception):pass


def main():
    threadpool_limits(1)
    ap=argparse.ArgumentParser()
    ap.add_argument("candidate");ap.add_argument("output")
    ap.add_argument("--modes",type=int,default=4)
    ap.add_argument("--q",type=int,default=2)
    ap.add_argument("--calls",type=int,default=900)
    ap.add_argument("--seconds",type=float,default=360)
    ap.add_argument("--iterations",type=int,default=100)
    ap.add_argument("--seed",type=int,default=1)
    ap.add_argument("--perturb",type=float,default=0.)
    ap.add_argument("--reverse",type=float,default=0.)
    ap.add_argument("--asymmetric",action="store_true")
    ap.add_argument("--full-knots",action="store_true")
    args=ap.parse_args()
    raw,z0,f0=geo.load(args.candidate)
    n=int(raw.get("n_arms",raw.get("n_sides")));sym=int(raw.get("symmetry_order",n+1))
    delta=2*np.pi/(n*sym);m=len(z0)
    # All seed angles are monotone. This base parameter remains fixed while
    # optimization is free to turn back; it is not recomputed from trial angles.
    s=f0[:-1].copy() if np.all(np.diff(f0)>=0) else np.arange(m)/m
    phase=-2*np.pi*s/sym
    axis=np.angle(z0[0])
    if args.full_knots:
        # Reflection-symmetric changes, without assuming the baseline itself
        # has exact reflection. Half-sector nodes move independently.
        if m%2:raise ValueError("even knot count required")
        center_basis=np.zeros((m,m),complex)
        center_basis[0,0]=np.exp(1j*axis)
        omega=np.exp(-2j*np.pi/sym+2j*axis)
        for j in range(1,m//2):
            center_basis[j,2*j-1]=1;center_basis[m-j,2*j-1]=omega
            center_basis[j,2*j]=1j;center_basis[m-j,2*j]=-1j*omega
        center_basis[m//2,m-1]=np.exp(1j*(axis-np.pi/sym))
        angle_basis=np.zeros((m,m//2-1))
        for j in range(1,m//2):angle_basis[j,j-1]=1;angle_basis[m-j,j-1]=-1
    else:
        cb=[np.exp(1j*(phase+axis))]
        for k in range(1,args.modes+1):
            cb.extend([np.exp(1j*(phase+axis))*np.cos(2*np.pi*k*s),
                       1j*np.exp(1j*(phase+axis))*np.sin(2*np.pi*k*s)])
        if args.asymmetric:
            cb.extend([1j*v for v in list(cb)])
        center_basis=np.column_stack(cb)
        angle_basis=np.column_stack([np.sin(2*np.pi*k*s) for k in range(1,args.modes+1)])
        if args.asymmetric:
            angle_basis=np.column_stack([angle_basis]+[np.cos(2*np.pi*k*s)-1 for k in range(1,args.modes+1)])
    nc,nt=center_basis.shape[1],angle_basis.shape[1]
    scales=np.r_[np.full(nc,.025),np.full(nt,.02)]
    def decode(y):
        x=y*scales
        z=z0+center_basis@x[:nc]
        f=f0.copy();f[:-1]+=angle_basis@x[nc:]/delta
        return z,f
    rng=np.random.default_rng(args.seed)
    initial=rng.normal(size=nc+nt)*args.perturb
    if args.reverse:
        if args.full_knots:raise ValueError("reverse seed uses smooth deformation basis")
        initial[nc]=args.reverse/.02
    started=time.perf_counter();last=started;calls=0;best=math.inf
    path=Path(args.output);history=[]
    def objective(y):
        nonlocal calls,best,last
        if calls>=args.calls or time.perf_counter()-started>args.seconds:raise BudgetReached()
        z,f=decode(y)
        if np.max(np.abs(z))>1.2:return 20+float(y@y)
        value=geo.area(raw,z,f,args.q)
        calls+=1
        if value<best:
            best=value
            history.append({"call":calls,"value":value,"seconds":time.perf_counter()-started})
            geo.save(path,raw,z,f,{"optimization":vars(args),"parameters":y.tolist(),
                                 "best_objective":value,"best_call":calls})
        now=time.perf_counter()
        if calls==1 or now-last>=20:
            print(json.dumps({"candidate":args.candidate,"calls":calls,"best":best,"seconds":now-started}),flush=True)
            last=now
        return value
    baseline=objective(np.zeros(nc+nt))
    try:
        result=minimize(objective,initial,method="SLSQP",bounds=[(-6,6)]*(nc+nt),
                        options={"maxiter":args.iterations,"ftol":1e-10,"eps":1e-5})
        message=str(result.message);success=bool(result.success)
    except BudgetReached:
        message="stopped at explicit evaluation/time budget";success=False
    _,zz,ff=geo.load(path)
    checks={str(q):geo.area(raw,zz,ff,q) for q in (4,8,16)}
    report={"args":vars(args),"baseline_objective":baseline,"best_objective":best,
            "calls":calls,"seconds":time.perf_counter()-started,"message":message,"success":success,
            "convergence":checks,"backward_intervals":int(np.sum(np.diff(ff)<0)),
            "total_backward_degrees_one_loop":float(-sym*np.minimum(0,np.diff(ff)).sum()*delta*180/np.pi),
            "history":history}
    path.with_suffix(".log.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:v for k,v in report.items() if k!="history"}),flush=True)


if __name__=="__main__":main()
