"""Bounded five-ray counter-bias searches, permitting spikes and reversals.

Transplant the *motion template*, not the swept outline, of 3/4/6-ray seeds
into sixfold-equivariant 5-ray motions. Save separate numerical candidates;
no webpage or prior best candidate is changed.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from threadpoolctl import threadpool_limits

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import limit_search as ls
geo = ls.geo


def seed(source_n, m=16, reverse=0.):
    raw, z, f = geo.load(ls.diag.SOURCES[source_n])
    old_sym = raw['symmetry_order']
    old_s = np.arange(len(z)+1)/len(z)
    new_s = np.arange(m+1)/m
    closed = np.r_[z, np.exp(-2j*np.pi/old_sym)*z[0]]
    # De-rotate a sector, interpolate its periodic residual, then re-rotate
    # by the TARGET sector angle. This enforces the right algebraic closure.
    residual = closed*np.exp(2j*np.pi*old_s/old_sym)
    interp = np.interp(new_s, old_s, residual.real)+1j*np.interp(new_s, old_s, residual.imag)
    zz = interp*np.exp(-2j*np.pi*new_s/6)
    zz *= .286/np.mean(abs(zz))
    ff = np.interp(new_s, old_s, f)
    ff += reverse*np.sin(2*np.pi*new_s)
    # Exact reflection is an explicit search restriction in this coarse test.
    for j in range(1,m//2):
        zz[m-j] = np.exp(-2j*np.pi/6)*np.conj(zz[j])
        ff[m-j] = 1-ff[j]
    zz[0]=zz[0].real; zz[m//2]=abs(zz[m//2])*np.exp(-1j*np.pi/6)
    ff[0]=0.;ff[m//2]=.5;ff[-1]=1.
    rr = {'kind':'rays','n_arms':5,'arm_length':1.,'symmetry_order':6,
          'source':f'template transplant from {source_n} rays, initial reverse={reverse}'}
    return rr,zz[:-1],ff


def pack(z,f):
    m=len(z)
    return np.r_[z[0].real,np.column_stack((z[1:m//2].real,z[1:m//2].imag)).ravel(),
                 np.real(z[m//2]*np.exp(1j*np.pi/6)), f[1:m//2]*(2*np.pi/30)]


def unpack(x,m):
    z=np.zeros(m,complex);f=np.zeros(m+1)
    z[0]=x[0]
    v=x[1:m-1].reshape(-1,2);z[1:m//2]=v[:,0]+1j*v[:,1]
    z[m//2]=x[m-1]*np.exp(-1j*np.pi/6)
    f[1:m//2]=x[m:]/(2*np.pi/30)
    for j in range(1,m//2):
        z[m-j]=np.exp(-2j*np.pi/6)*np.conj(z[j]);f[m-j]=1-f[j]
    f[m//2]=.5;f[-1]=1.
    return z,f


def main():
    threadpool_limits(1)
    ap=argparse.ArgumentParser()
    ap.add_argument('--source',type=int,choices=[3,4,5,6],required=True)
    ap.add_argument('--m',type=int,default=16)
    ap.add_argument('--reverse',type=float,default=0.)
    ap.add_argument('--seconds',type=float,default=260.)
    ap.add_argument('--calls',type=int,default=2500)
    args=ap.parse_args()
    raw,z,f=seed(args.source,args.m,args.reverse)
    tag=f'from{args.source}_m{args.m}_reverse{args.reverse:g}'
    folder=HERE/'five-ray-results'/tag;folder.mkdir(parents=True,exist_ok=True)
    geo.save(folder/'initial.json',raw,z,f,{'research_only':True})
    initial=ls.thin_metrics(raw,z,f,128)
    x0=pack(z,f);scales=np.r_[np.full(args.m,.06),np.full(args.m//2-1,.035)]
    started=time.perf_counter();last=started;calls=0;best=math.inf;history=[]
    def objective(y):
        nonlocal last,calls,best
        if calls>=args.calls or time.perf_counter()-started>args.seconds:
            raise ls.BudgetReached()
        zz,ff=unpack(x0+y*scales,args.m)
        value=geo.area(raw,zz,ff,8);calls+=1
        if value<best:
            best=value;history.append({'call':calls,'area_q8':value})
            geo.save(folder/'best.json',raw,zz,ff,{'research_only':True,'area_q8':value})
        if time.perf_counter()-last>25:
            last=time.perf_counter();print(json.dumps({'tag':tag,'calls':calls,'best_q8':best}),flush=True)
        return value
    try:
        res=minimize(objective,np.zeros(len(x0)),method='SLSQP',bounds=[(-2.5,2.5)]*len(x0),
                     options={'maxiter':160,'ftol':2e-10,'eps':2e-5})
        message=str(res.message)
    except ls.BudgetReached:
        message='explicit call/time budget reached; not a converged minimum'
    _,zz,ff=geo.load(folder/'best.json')
    convergence={q:geo.area(raw,zz,ff,q) for q in (32,64,128,256)}
    metrics=ls.thin_metrics(raw,zz,ff,256)
    report={'status':'BOUNDED_HEURISTIC; no geometric nonexistence conclusion',
            'args':vars(args),'initial':initial,'final':metrics,'convergence':convergence,
            'backward_intervals':int(np.sum(np.diff(ff)<0)),
            'total_backward_angle_degrees_one_cycle':float(-np.minimum(np.diff(ff),0).sum()*72),
            'calls':calls,'seconds':time.perf_counter()-started,'message':message,'history':history}
    (folder/'summary.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'tag':tag,'initial_area':initial['area'],'final_area':metrics['area'],
                      'initial_acute_corners':initial['convex_corners_below_degrees']['30'],
                      'final_acute_corners':metrics['convex_corners_below_degrees']['30'],
                      'backward_intervals':report['backward_intervals'],'saved':str(folder/'summary.json')}),flush=True)


if __name__=='__main__':main()
