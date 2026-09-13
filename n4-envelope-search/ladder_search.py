"""Change the backtracking structure: two tilted slides instead of one.

Each half-sector has seven (rather than five) continuous motion phases.
Slide directions are coupled exactly to their rod orientations.  The second
tilt and its connecting translation are independent; neither angle is
required to increase.  The old one-slide motion is a degenerate member.
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from threadpoolctl import threadpool_limits

import envelope as env


def decode(x):
    z = np.zeros(14, complex)
    z[0], z[1], z[2] = x[0],x[1],x[2]+1j*x[3]
    z[3] = z[2]+x[4]*np.exp(1j*x[11])
    z[4] = z[3]+x[5]+1j*x[6]
    z[5] = z[4]+x[7]*np.exp(1j*x[12])
    z[6],z[7] = x[8]+1j*x[9],x[10]*np.exp(-1j*np.pi/5)
    for j in range(1,7):
        z[14-j] = env.OMEGA*np.conj(z[j])
    half = np.array([0,0,x[11],x[11],x[12],x[12],0,env.DELTA/2])/env.DELTA
    return z,np.r_[half,1-half[-2::-1]]


def main():
    threadpool_limits(1)
    ap=argparse.ArgumentParser()
    ap.add_argument("candidate")
    ap.add_argument("output_dir")
    ap.add_argument("--q", type=int,default=16)
    ap.add_argument("--iterations",type=int,default=160)
    ap.add_argument("--deltas",type=float,nargs="+",default=[0,-.01,.01,-.025,.04])
    args=ap.parse_args()
    _,z,f=env.load(args.candidate)
    if len(z)!=10:
        raise ValueError("ten-phase seed required")
    a1=np.mean(f[2:4])*env.DELTA
    length=float(np.real((z[3]-z[2])*np.exp(-1j*a1)))
    mid=float(np.real(z[5]*np.exp(1j*np.pi/5)))
    target=Path(args.output_dir)
    target.mkdir(exist_ok=True,parents=True)
    rows=[]
    for run,delta in enumerate(args.deltas):
        x0=np.array([z[0].real,z[1].real,z[2].real,z[2].imag,length/2,-delta,delta,
                     length/2,z[4].real,z[4].imag,mid,a1,a1+delta])
        scales=np.r_[np.full(11,.03),.02,.02]
        started=time.perf_counter()
        best=float("inf")
        calls=0
        last=started
        outfile=target/f"ladder_{run}.json"
        def objective(y):
            nonlocal best,calls,last
            zz,ff=decode(x0+scales*y)
            try:
                value=env.area(zz,ff,args.q)
            except Exception:
                return 100+float(y@y)
            calls+=1
            if value<best:
                best=value
                env.save(outfile,zz,ff,{"model":"two-level tilted slides","delta_seed":delta,
                                      "parameters":(x0+scales*y).tolist(),"objective_q":args.q,
                                      "objective":best,"calls":calls})
            now=time.perf_counter()
            if calls==1 or now-last>20:
                print(json.dumps({"run":run,"delta":delta,"calls":calls,"best":best,"seconds":now-started}),flush=True)
                last=now
            return value
        result=minimize(objective,np.zeros(13),method="SLSQP",bounds=[(-4,4)]*13,
                        options={"maxiter":args.iterations,"ftol":1e-10,"eps":1e-5})
        _,zz,ff=env.load(outfile)
        checks={str(q):env.area(zz,ff,q) for q in (32,64,128)}
        row={"run":run,"delta":delta,"calls":calls,"best":best,"seconds":time.perf_counter()-started,
             "message":str(result.message),"convergence":checks}
        rows.append(row)
        (target/"summary.json").write_text(json.dumps(rows,indent=2)+"\n",encoding="utf-8")
        print(json.dumps(row),flush=True)


if __name__=="__main__":
    main()
