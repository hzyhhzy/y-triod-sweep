"""Recheck the published rational bounds without plotting, native code or network access.

Run with a normal (non -O) Python 3.11+ interpreter. Read the linked geometric
arguments as well. This verifies their finite calculations, not the proofs as formal logic.
"""
import json
from fractions import Fraction as F
import runpy
import sys

if not __debug__:
    raise RuntimeError("Please run without -O or PYTHONOPTIMIZE")

from build_rays import ROOT, OUT, PROOFS, payload, page
from verify import T, require
import verify_wings
import verify_radial


def main():
    if len(sys.argv)!=1:
        raise SystemExit('usage: python verify_all.py')
    records=payload(check=True)
    for row in records[:6]:
        print(row['n'], 'rays, swept area <=', row['full'], '<', row['bound'])
    require(OUT.read_text(encoding='utf-8')==page(records), 'rebuild the standalone player')
    index=json.loads((OUT.parent/'current-constructions.json').read_bytes())['rows']
    require(len(index)==len(records), 'result count')
    for row,entry in zip(records,index):
        require(row['candidate']==entry['candidate'] and row['sha256']==entry['candidate_sha256'], 'source hash')
        if row['kind']=='rays':
            require((row['lower'],row['bound'],row['full'])==
                    (entry['area_lower_bound'],entry['strict_upper_bound'],entry['verified_cover_bound']), 'index mismatch')
    cross=records[1]
    require(F(cross['full'])==F('2.00849199531390754066005'), 'finite recipe')
    require(F(cross['extra'])==F('0.0000000243555737423'), 'tip budget')
    require(79*2500*F(cross['extra'])<F('0.004811'), 'direction-set budget')
    mono=json.loads((PROOFS/'mono0.json').read_bytes())
    a,_,_=verify_wings.check(mono)
    half=mono['half']
    require(all(v[3]==0 for v in half) and all(u[2]<v[2] for u,v in zip(half,half[1:])), 'strict turn')
    require(F(a,2*T*T)<F('2.0465542'), 'monotone cross')
    print('Strictly increasing cross < 2.0465542')
    runpy.run_path(str(ROOT/'cross-lower.py'),run_name='__main__')
    verify_radial.main()
    print('All headline certificate calculations and the monotone control passed.')
    print('Analytic steps, including n = 3 lower bound and asymptotics, are in the notes.')


if __name__=='__main__':
    main()
