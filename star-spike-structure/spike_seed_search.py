"""Actively plant exposed spikes into the retained five-ray motion, then relax.

Each run releases three nearby centre/angle nodes with no reflection or
monotonic-angle restriction. Sixfold sector closure remains a restriction.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import shapely
from threadpoolctl import threadpool_limits

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import limit_search as ls
geo=ls.geo


def main():
    threadpool_limits(1)
    ap=argparse.ArgumentParser()
    ap.add_argument('--joint',type=int,default=8)
    ap.add_argument('--height',type=float,default=.025)
    ap.add_argument('--seconds',type=float,default=100.)
    args=ap.parse_args()
    raw,z,f=geo.load(ls.diag.SOURCES[5]);m=len(z)
    shift=args.joint-m//2
    z,f=ls.shifted(raw,z,f,shift)
    s=np.arange(m+1,dtype=float)
    mid=m//2+.5
    s,z,f=ls.insert_nodes(raw,s,z,f,[mid])
    index=int(np.argmin(abs(s-mid)))
    base=geo.geometry(raw,z,f,128)
    angle=f[index]*2*np.pi/30
    directions=np.exp(1j*(angle+2*np.pi*np.arange(5)/5))
    points=z[index]+directions
    distances=[base.boundary.distance(shapely.Point(p.real,p.imag)) for p in points]
    arm=int(np.argmin(distances));z0=z.copy();f0=f.copy()
    z[index]+=args.height*directions[arm]
    tag=f'joint{args.joint}_h{args.height:g}'
    out=HERE/'five-ray-results'/tag;out.mkdir(parents=True,exist_ok=True)
    geo.save(out/'initial.json',raw,z,f,{'research_only':True,'planted_arm':arm})
    initial=ls.thin_metrics(raw,z,f,128)
    free=[index-1,index,index+1]
    zz,ff,run=ls.local_optimize(raw,s,z,f,free,args.height*1.7,.04,1200,args.seconds,
                               9000+args.joint)
    checks={q:geo.area(raw,zz,ff,q) for q in (64,128,256)}
    metrics=ls.thin_metrics(raw,zz,ff,256)
    geo.save(out/'best.json',raw,zz,ff,{'research_only':True,'diagnostic_area_q256':checks[256]})
    report={'status':'LOCAL_SPIKE_RELAXATION; no global conclusion','args':vars(args),
            'source_baseline_area_q256':geo.area(raw,z0,f0,256),
            'planted_arm':arm,'initial':initial,'final':metrics,'convergence':checks,
            'backward_intervals':int(np.sum(np.diff(ff)<0)),
            'free_indices':free,'reflection_not_imposed':True,'run':run}
    (out/'summary.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'tag':tag,'initial_area':initial['area'],'final_area':metrics['area'],
                      'initial_acute_corners':initial['convex_corners_below_degrees']['30'],
                      'final_acute_corners':metrics['convex_corners_below_degrees']['30'],
                      'backward_intervals':report['backward_intervals']}),flush=True)


if __name__=='__main__':main()
