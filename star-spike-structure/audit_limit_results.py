"""Tangent-cone and total-turning audits of the new limit experiments.

Reject acute-looking polygon artifacts unless their analytic source cone
agrees. Total curvature is a sampled diagnostic, not an interval certificate.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import limit_search as ls
geo=ls.geo


def cone(vectors):
    vectors=np.asarray(vectors,complex)
    if np.any(abs(vectors)<1e-16):return None
    angles=np.sort(np.angle(vectors)%(2*np.pi))
    return float((2*np.pi-np.max(np.diff(np.r_[angles,angles[0]+2*np.pi])))*180/np.pi)


def analytic_corner_filter(raw,z,f,metrics):
    c,a,dc,da,u,_,_=ls.diag.source_analysis(raw,z,f)
    out=[]
    for tip in metrics['sharpest']:
        j=tip['joint'];k=tip['arm'];direction=u[j,k]
        before=dc[j-1]+1j*da[j-1]*direction
        after=dc[j]+1j*da[j]*direction
        angle=cone([-direction,-before,after])
        if (angle is not None and angle<30 and tip['nearest_joint_endpoint_distance']<1e-8
                and abs(angle-tip['opening_degrees_chord'])<.03):
            out.append({**tip,'analytic_cone_degrees':angle})
    return out


def turning(raw,z,f,q=256):
    """Sum endpoint total turning over one complete centre cycle.

    Full literal 360-degree labelled motion is n repetitions. Cyclic joint
    terms use the arm permutation at the sector-cycle seam, so the sum over
    all arms has exactly the correct geometric seam turns.
    """
    c,a,dc,da,u,_,_=ls.diag.source_analysis(raw,z,f)
    n=raw['n_arms'];parts=[];lengths=[];min_speeds=[]
    t=np.linspace(0,1,q+1)
    # Explicit samples of the analytic endpoint velocity, not differences
    # of nearly coincident GEOS vertices.
    for k in range(n):
        direction=np.exp(1j*(a[:-1,None]+da[:,None]*t+2*np.pi*k/n))
        velocity=dc[:,None]+1j*da[:,None]*direction
        min_speeds.append(float(abs(velocity).min()))
        if np.any(abs(velocity)<1e-16):
            parts.append(None);lengths.append(None);continue
        angle=np.unwrap(np.angle(velocity),axis=1)
        smooth=float(abs(np.diff(angle,axis=1)).sum())
        # Previous sector-cycle end uses the same current arm direction.
        prev=dc[np.arange(len(dc))-1]+1j*da[np.arange(len(dc))-1]*u[:,k]
        nxt=dc+1j*da*u[:,k]
        jumps=float(abs(np.angle(nxt/prev)).sum())
        parts.append({'smooth':smooth,'joint_turns':jumps,'total':smooth+jumps})
        lengths.append(float(np.trapezoid(abs(velocity),t,axis=1).sum()))
    return {'q':q,'per_arm':parts,'endpoint_lengths':lengths,'minimum_interval_velocity':min_speeds,
            'sum_turning_radians_one_cycle':None if any(p is None for p in parts)
                else sum(p['total'] for p in parts)}


def main():
    from threadpoolctl import threadpool_limits
    threadpool_limits(1)
    output={'status':'NUMERICAL_SOURCE_CONE_AUDIT; no global optimality claim','nested':[],'five_ray':[]}
    for path in sorted((HERE/'limit-results').glob('*/summary.json')):
        run=json.loads(path.read_text(encoding='utf-8'))
        raw,z,f=geo.load(HERE.parent/run['source'])
        z,f=ls.shifted(raw,z,f,run['sector_shift'])
        row={'n':run['n'],'tag':path.parent.name,'baseline_area':run['baseline']['area'],
             'baseline_filtered_corners':len(analytic_corner_filter(raw,z,f,run['baseline'])),
             'baseline_turning':turning(raw,z,f),'levels':[]}
        for level in run['levels']:
            raw,z,f=geo.load(path.parent/f"level{level['level']}.json")
            filtered=analytic_corner_filter(raw,z,f,level['metrics'])
            row['levels'].append({'level':level['level'],'area':level['metrics']['area'],
                                  'accepted':level['accepted'],'gain':level['gain_by_q']['256'],
                                  'gain_error':level['gain_last_pair_difference'],
                                  'raw_polygon_corner_count':level['metrics']['convex_corners_below_degrees']['30'],
                                  'filtered_corner_count':len(filtered),
                                  'filtered_new_corner_count':sum(p['joint']%len(z) in level['new_indices'] for p in filtered),
                                  'total_turning':turning(raw,z,f),
                                  'calls':level['run']['calls']})
        output['nested'].append(row)
    for path in sorted((HERE/'five-ray-results').glob('*/summary.json')):
        run=json.loads(path.read_text(encoding='utf-8'))
        rr={'tag':path.parent.name,'args':run['args'],'checks':run['convergence'],
            'backward_intervals':run['backward_intervals']}
        for stage,file in [('initial','initial.json'),('final','best.json')]:
            raw,z,f=geo.load(path.parent/file)
            filtered=analytic_corner_filter(raw,z,f,run[stage])
            rr[stage]={'area':run[stage]['area'],'filtered_corners':len(filtered),
                       'minimum_filtered_opening':min((p['analytic_cone_degrees'] for p in filtered),default=None),
                       'turning':turning(raw,z,f)}
        rr['calls']=run.get('calls',run.get('run',{}).get('calls'))
        output['five_ray'].append(rr)
    (HERE/'limit-audit.json').write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'nested':[{k:r[k] for k in ('n','tag','baseline_filtered_corners')} for r in output['nested']],
                      'five_ray':[{k:r[k] for k in ('tag','initial','final')} for r in output['five_ray']]}),flush=True)


if __name__=='__main__':main()
