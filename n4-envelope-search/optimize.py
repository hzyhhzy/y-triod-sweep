"""Joint, fold-aware optimization; all output is explicitly numerical.

Time is a path parameter, not orientation; angle backtracking is unrestricted.
The default model retains reflection and fivefold spatial equivariance.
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


def subdivide(z, f, factor):
    if factor == 1:
        return z, f
    old = np.arange(len(z)+1)
    t = np.linspace(0, len(z), len(z)*factor+1)
    closed = np.r_[z, env.OMEGA*z[0]]
    new = np.interp(t, old, closed.real)+1j*np.interp(t, old, closed.imag)
    return new[:-1], np.interp(t, old, f)


def main():
    # Small optimization vectors and Nx2 transforms do not benefit from BLAS
    # thread pools; avoiding oversubscription also makes concurrent runs stable.
    threadpool_limits(limits=1)
    ap = argparse.ArgumentParser()
    ap.add_argument("candidate")
    ap.add_argument("output")
    ap.add_argument("--factor", type=int, default=1)
    ap.add_argument("--q", type=int, default=16)
    ap.add_argument("--richardson", action="store_true")
    ap.add_argument("--method", default="L-BFGS-B", choices=["L-BFGS-B", "Powell", "SLSQP", "Nelder-Mead"])
    ap.add_argument("--model", default="free", choices=["free", "plateaus", "fixed-angle", "aligned"])
    ap.add_argument("--iterations", type=int, default=250)
    ap.add_argument("--maxfun", type=int, default=12000)
    ap.add_argument("--perturb", type=float, default=0)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--epsilon", type=float, default=1e-5)
    args = ap.parse_args()
    _, z, f = env.load(args.candidate)
    z, f = subdivide(z, f, args.factor)
    m = len(z)
    raw = env.encode(z, f)
    center_dim = m
    if args.model == "aligned":
        if m != 10:
            raise ValueError("aligned model requires ten intervals")
        beta = np.mean(f[2:4])*env.DELTA
        length = np.real((z[3]-z[2])*np.exp(-1j*beta))
        x0 = np.array([z[0].real,z[1].real,z[2].real,z[2].imag,length,
                       z[4].real,z[4].imag,raw[m-1],beta])
        center_dim = 8
        def decode(x):
            zz = np.zeros(10,complex)
            zz[0],zz[1],zz[2] = x[0],x[1],x[2]+1j*x[3]
            zz[3] = zz[2]+x[4]*np.exp(1j*x[8])
            zz[4],zz[5] = x[5]+1j*x[6],x[7]*np.exp(-1j*np.pi/5)
            for j in range(1,5):
                zz[10-j] = env.OMEGA*np.conj(zz[j])
            ff = np.array([0,0,x[8]/env.DELTA,x[8]/env.DELTA,0,.5,1,
                           1-x[8]/env.DELTA,1-x[8]/env.DELTA,1,1])
            return zz,ff
    elif args.model == "plateaus":
        if m != 10:
            raise ValueError("plateaus model requires ten intervals")
        x0 = np.r_[raw[:m], np.mean(raw[m+1:m+3])]
        def decode(x):
            return env.decode(np.r_[x[:m], 0, x[-1], x[-1], 0], m)
    elif args.model == "fixed-angle":
        x0 = raw[:m]
        def decode(x):
            return env.decode(np.r_[x, raw[m:]], m)
    else:
        x0 = raw
        def decode(x):
            return env.decode(x, m)
    scales = np.r_[np.full(center_dim, .04), np.full(len(x0)-center_dim, .025)]
    rng = np.random.default_rng(args.seed)
    start = rng.normal(size=len(x0))*args.perturb
    started = time.perf_counter()
    best = float("inf")
    calls = 0
    last_report = started
    history = []
    target = Path(args.output)
    target.parent.mkdir(parents=True, exist_ok=True)

    def objective(y):
        nonlocal best, calls, last_report
        zz, ff = decode(x0+scales*y)
        try:
            value = env.area(zz, ff, args.q)
            if args.richardson:
                value = (4*value-env.area(zz, ff, args.q//2))/3
        except Exception:
            return 100.0+float(y@y)
        calls += 1
        if value < best:
            best = value
            row = {"call": calls, "objective": value, "seconds": time.perf_counter()-started}
            history.append(row)
            env.save(target, zz, ff, {"optimization":vars(args), "best":row})
        now = time.perf_counter()
        if calls == 1 or now-last_report > 20:
            print(json.dumps({"calls":calls,"best":best,"current":value,"seconds":now-started}), flush=True)
            last_report = now
        return value

    if args.method == "L-BFGS-B":
        options = {"maxiter":args.iterations,"maxfun":args.maxfun,"ftol":1e-13,"gtol":2e-7,"maxls":40,"eps":args.epsilon,"maxcor":20}
    elif args.method == "SLSQP":
        options = {"maxiter":args.iterations,"ftol":1e-11,"eps":args.epsilon}
    elif args.method == "Powell":
        options = {"maxiter":args.iterations,"maxfev":args.maxfun,"ftol":1e-10,"xtol":1e-5}
    else:
        options = {"maxiter":args.maxfun,"maxfev":args.maxfun,"xatol":1e-6,"fatol":1e-10,
                   "initial_simplex":np.r_[start[None,:], start[None,:]+np.eye(len(x0))*.03]}
    result = minimize(objective,start,method=args.method,bounds=[(-3,3)]*len(x0),options=options)
    _, bz, bf = env.load(target)
    checks = {str(q):env.area(bz,bf,q) for q in (16,32,64,128)}
    report = {"args":vars(args),"success":bool(result.success),"message":str(result.message),"calls":calls,
              "seconds":time.perf_counter()-started,"best":best,"convergence":checks,"history":history}
    target.with_suffix(".log.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:v for k,v in report.items() if k!="history"}),flush=True)


if __name__ == "__main__":
    main()
