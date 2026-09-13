"""Independent chord-hull outer approximations for new 5-ray branches.

This uses no fold-envelope sheets. The endpoint chord error is at most
max(abs(delta_angle)/q)**2/8. GEOS evaluation remains floating point.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import shapely
from threadpoolctl import threadpool_limits

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import audit_limit_results as audit
ls=audit.ls;geo=ls.geo


def chord_hull_cover(raw,z,f,q):
    n=raw['n_arms'];sym=raw['symmetry_order'];delta=2*np.pi/(n*sym)
    c=np.r_[z,np.exp(-2j*np.pi/sym)*z[0]];a=delta*f
    t=np.linspace(0,1,q+1)
    interval_pieces=[]
    for j in range(len(z)):
        centre=c[j]+(c[j+1]-c[j])*t
        a_t=a[j]+(a[j+1]-a[j])*t
        arm_pieces=[]
        for k in range(n):
            tip=centre+np.exp(1j*(a_t+2*np.pi*k/n))
            quads=np.stack([centre[:-1],centre[1:],tip[1:],tip[:-1]],axis=1)
            points=np.stack((quads.real,quads.imag),axis=2)
            hulls=shapely.convex_hull(shapely.multipoints(points))
            arm_pieces.append(shapely.union_all(hulls,grid_size=1e-12))
        interval_pieces.append(shapely.union_all(arm_pieces,grid_size=1e-12))
    sector=shapely.union_all(interval_pieces,grid_size=1e-12)
    g=ls.copies(sector,sym)
    chord_error=float((np.max(abs(np.diff(a)))/q)**2/8)
    # Enlarge the inscribed circular buffer by sec(pi/(4*quad_segs)).
    radius=(chord_error+1e-10)/np.cos(np.pi/64)
    outer=g.buffer(radius,quad_segs=16)
    return {'q':q,'chord_hulls_area':float(g.area),'endpoint_interpolation_bound':chord_error,
            'floating_outer_cover_area':float(outer.area),'buffer_radius':radius,
            'formal_certificate':False}


def main():
    threadpool_limits(1)
    ap=argparse.ArgumentParser()
    ap.add_argument('--direct-q',type=int,nargs='*',default=[256,512,1024])
    args=ap.parse_args()
    source=HERE/'five-ray-followups'
    output={'status':'NUMERICAL_INDEPENDENT_CHECKS; no certified digits','branches':[]}
    for name in ('from3_best32','from4_best32','from6_best32','planted_best65'):
        raw,z,f=geo.load(source/f'{name}.json')
        row={'name':name,'m':len(z),'checks':[],'backward_intervals':int(np.sum(np.diff(f)<0)),
             'backward_degrees_one_cycle':float(-np.minimum(np.diff(f),0).sum()*72)}
        for q in (64,128,256,512):
            g=geo.geometry(raw,z,f,q)
            metrics=ls.diag.boundary_metrics(g,raw,ls.diag.source_analysis(raw,z,f))
            corners=audit.analytic_corner_filter(raw,z,f,metrics)
            row['checks'].append({'q':q,'area':float(g.area),'filtered_corner_count':len(corners),
                                  'minimum_acute_angle':min((p['analytic_cone_degrees'] for p in corners),default=None),
                                  'corners':corners})
        row['total_turning']=audit.turning(raw,z,f)
        if name=='from4_best32':
            row['independent_direct']=[]
            for q in args.direct_q:
                started=time.perf_counter()
                check=chord_hull_cover(raw,z,f,q)
                check['seconds']=time.perf_counter()-started
                row['independent_direct'].append(check)
                print(json.dumps({'name':name,**check}),flush=True)
        output['branches'].append(row)
        (source/'verification.json').write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8')
        print(json.dumps({'name':name,'checks':[{k:c[k] for k in ('q','area','filtered_corner_count','minimum_acute_angle')} for c in row['checks']]}),flush=True)


if __name__=='__main__':main()
