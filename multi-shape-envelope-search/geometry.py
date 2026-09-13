"""Fold-sheet numerical sweep for unit rays and filled circumradius-1 polygons.

F(t,s)=c0+t*dc+exp(i*(theta0+t*da))*(p+s*b), 0<=s<=1.
det(F_t,F_s)=Im(conj(dc)*exp(i*theta)*b)
             -da*(Re(conj(p)*b)+s*abs(b)**2).

For a filled polygon include its initial interior and all moving edges.
Boundary chords/GEOS are numerical, not exact-arithmetic certificates.
"""
from __future__ import annotations

import json
import math
import time
from pathlib import Path

import numpy as np
import shapely


def load(path):
    raw=json.loads(Path(path).read_text(encoding="utf-8"))
    z=np.array([complex(*p) for p in raw["sector_knots_re_im"]])
    f=np.array(raw["sector_orientation_fractions"],float)
    return raw,z,f


def save(path,raw,z,f,extra=None):
    # Do not inherit an old candidate's area checks, timing counts or history.
    # Only immutable shape/provenance metadata follows a changed trajectory.
    keep=("kind","n_arms","n_sides","arm_length","circumradius","symmetry_order","vertex_phase","source")
    data={key:raw[key] for key in keep if key in raw}
    data.update(status="HEURISTIC; numerical motion awaiting independent validation",m=len(z),
                sector_knots_re_im=[[float(p.real),float(p.imag)] for p in z],
                sector_orientation_fractions=[float(x) for x in f])
    if extra:data.update(extra)
    Path(path).parent.mkdir(exist_ok=True,parents=True)
    Path(path).write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")


def cuts(dc,a0,da,p,b):
    out=[0.,1.]
    if abs(da)<1e-13 or abs(dc)<1e-15:return out
    phase=np.angle(dc)-np.angle(b)
    amin,amax=sorted([a0-phase,a0+da-phase])
    dot=float(np.real(np.conj(p)*b))
    for s in (0.,1.):
        v=da*(dot+s*abs(b)**2)/(abs(dc)*abs(b))
        if abs(v)>1:continue
        alpha=math.asin(v)
        for angle in (alpha,math.pi-alpha):
            for k in range(math.ceil((amin-angle)/(2*math.pi)),math.floor((amax-angle)/(2*math.pi))+1):
                t=(angle+2*math.pi*k+phase-a0)/da
                if 1e-12<t<1-1e-12:out.append(t)
    return sorted(set(out))


def sheets(c0,c1,a0,a1,p,b,q):
    dc,da=c1-c0,a1-a0
    events=cuts(dc,a0,da,p,b)
    rings=[]
    dot=float(np.real(np.conj(p)*b));bb=abs(b)**2
    for lo,hi in zip(events[:-1],events[1:]):
        t=np.linspace(lo,hi,max(2,int(math.ceil(q*(hi-lo)))+1))
        c=c0+dc*t;e=np.exp(1j*(a0+da*t))
        low=c+e*p;high=c+e*(p+b)
        if abs(da)<1e-13:
            parts=[np.r_[low,high[::-1]]]
        else:
            mid=(np.imag(np.conj(dc)*np.exp(1j*(a0+da*(lo+hi)/2))*b)/da-dot)/bb
            if mid<=0 or mid>=1:
                parts=[np.r_[low,high[::-1]]]
            else:
                s=(np.imag(np.conj(dc)*e*b)/da-dot)/bb
                fold=c+e*(p+np.clip(s,0,1)*b)
                parts=[np.r_[low,fold[::-1]],np.r_[fold,high[::-1]]]
        rings.extend(np.column_stack((r.real,r.imag)) for r in parts)
    return rings


def edges(n,kind,phase=0.):
    if kind=="solid":
        v=np.exp(1j*(phase+2*np.pi*np.arange(n)/n))
        return [(v[k],v[(k+1)%n]-v[k]) for k in range(n)]
    if n%2==0:
        return [(-np.exp(2j*np.pi*k/n),2*np.exp(2j*np.pi*k/n)) for k in range(n//2)]
    return [(0j,np.exp(2j*np.pi*k/n)) for k in range(n)]


def geometry(raw,z,f,q=8):
    n=int(raw.get("n_arms",raw.get("n_sides")))
    symmetry=int(raw.get("symmetry_order",n+1))
    kind=raw.get("kind","rays")
    delta=2*np.pi/(n*symmetry);omega=np.exp(-2j*np.pi/symmetry)
    c=np.r_[z,omega*z[0]];a=f*delta
    rings=[]
    es=edges(n,kind,raw.get("vertex_phase",0.))
    if kind=="solid":
        v=np.array([e[0] for e in es])*np.exp(1j*a[0])+c[0]
        rings.append(np.column_stack((v.real,v.imag)))
    for j in range(len(z)):
        for p,b in es:rings.extend(sheets(c[j],c[j+1],a[j],a[j+1],p,b,q))
    polygons=np.array([shapely.Polygon(r) for r in rings],object)
    invalid=~shapely.is_valid(polygons)
    if np.any(invalid):polygons[invalid]=shapely.make_valid(polygons[invalid])
    sector=shapely.union_all(polygons,grid_size=1e-12)
    copies=[]
    for k in range(symmetry):
        angle=-2*np.pi*k/symmetry
        mat=np.array([[np.cos(angle),np.sin(angle)],[-np.sin(angle),np.cos(angle)]])
        copies.append(shapely.transform(sector,lambda xy:xy@mat))
    return shapely.union_all(copies,grid_size=1e-12)


def area(raw,z,f,q=8):return float(geometry(raw,z,f,q).area)


if __name__=="__main__":
    import argparse
    from threadpoolctl import threadpool_limits
    threadpool_limits(1)
    ap=argparse.ArgumentParser();ap.add_argument("candidate");ap.add_argument("--q",type=int,nargs="+",default=[4,8,16,32,64])
    args=ap.parse_args();raw,z,f=load(args.candidate)
    for q in args.q:
        t=time.perf_counter();g=geometry(raw,z,f,q)
        print(json.dumps({"q":q,"area":g.area,"seconds":time.perf_counter()-t,"valid":bool(g.is_valid)}),flush=True)
