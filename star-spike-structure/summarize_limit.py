"""Assemble reproducible experiment counts and qualified conclusions."""
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
WORK=HERE.parent
verification=json.loads((HERE/'five-ray-followups/verification.json').read_text(encoding='utf-8'))
extra=json.loads((HERE/'five-ray-followups/extra_direct_check.json').read_text(encoding='utf-8'))
audit=json.loads((HERE/'limit-audit.json').read_text(encoding='utf-8'))
branches={r['name']:r for r in verification['branches']}
spiky=branches['from4_best32']['checks'][-1]
control=branches['from3_best32']['checks'][-1]
sources={3:'multi-shape-envelope-search/retained/rays3.json',
         4:'n4-envelope-search/joint40_from20.json',
         5:'multi-shape-envelope-search/retained/rays5.json',
         6:'multi-shape-envelope-search/retained/rays6.json'}
baseline_diagnostics=json.loads((HERE/'diagnostics.json').read_text(encoding='utf-8'))
old5=next(x for x in baseline_diagnostics['rows'] if x['n']==5)['resolutions'][-1]['area']
objective_calls=0;phases=0
for file in (HERE/'limit-results').glob('*/summary.json'):
    run=json.loads(file.read_text(encoding='utf-8'))
    phases+=len(run['levels']);objective_calls+=sum(row['run']['calls'] for row in run['levels'])
for file in (HERE/'five-ray-results').glob('*/summary.json'):
    run=json.loads(file.read_text(encoding='utf-8'))
    phases+=1;objective_calls+=run.get('calls',run.get('run',{}).get('calls',0))
for file in (HERE/'five-ray-followups').glob('*.log.json'):
    run=json.loads(file.read_text(encoding='utf-8'))
    phases+=1;objective_calls+=run['calls']
out={'status':'RESEARCH_CHECKPOINT; exact global optimizer and necessary fractality unresolved',
     'units':'unit arm length','angle_backtracking_allowed':True,
     'optimization_phases':phases,'recorded_objective_calls_excluding_verification':objective_calls,
     'source_sha256':{str(n):{'path':path,'sha256':hashlib.sha256((WORK/path).read_bytes()).hexdigest()}
                      for n,path in sources.items()},
     'five_ray_representative':{'path':'five-ray-followups/from4_best32.json',
                              'area_q512':spiky['area'],'acute_corners':spiky['filtered_corner_count'],
                              'minimum_angle_degrees':spiky['minimum_acute_angle'],
                              'old_area_q256':old5,'estimated_improvement_over_old':old5-spiky['area'],
                              'new_no_acute_corner_control_area_q512':control['area'],
                              'estimated_improvement_over_control':control['area']-spiky['area'],
                              'independent_floating_outer_cover':extra,
                              'formal_certificate':False},
     'nested_counts':[{'tag':r['tag'],'n':r['n'],'initial':r['baseline_filtered_corners'],
                      'later':[x['filtered_corner_count'] for x in r['levels']],
                      'new_node_realizations_not_branch_counts':[x['filtered_new_corner_count'] for x in r['levels']]}
                     for r in audit['nested']],
     'proved_qualified_statements':[
         'Uniformly sharp infinitely many exposed tips force infinite endpoint total curvature.',
         'Every finite regular star n>=3 admits a full-turn sweep with infinitely many acute tips and boundary Hausdorff dimension 1.',
         'Every finite regular star n>=3 admits a full-turn sweep with a boundary patch of Hausdorff dimension log_2(3).',
         'Finite analytic, infinitely sharp dimension-1, and high-dimensional-fractal-boundary sweeps have the same area infimum under unrestricted continuous motions.'
     ],
     'not_proved':['Infimum attainment','Global optimality of any retained candidate',
                   'Necessary infinite spikes at the exact optimum','Necessary fractality at the exact optimum',
                   'All spiky five-ray candidates outperform all nonspiky five-ray candidates'],
     'webpage_changed':False,'github_changed':False}
(HERE/'optimal_limit_summary.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
print(json.dumps(out),flush=True)
