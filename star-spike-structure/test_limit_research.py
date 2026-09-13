"""Regression and construction sanity checks, not a global proof engine."""
import json
import math
from pathlib import Path
import unittest

import numpy as np
from threadpoolctl import threadpool_limits

import limit_search as ls
import audit_limit_results as audit

HERE=Path(__file__).resolve().parent
threadpool_limits(1)


class ResearchTests(unittest.TestCase):
    def test_sector_shift_and_cached_objective(self):
        for n in (3,4,5,6):
            raw,z,f=ls.geo.load(ls.diag.SOURCES[n])
            zz,ff=ls.shifted(raw,z,f,-len(z)//2)
            before=ls.geo.area(raw,z,f,24)
            after=ls.geo.area(raw,zz,ff,24)
            self.assertLess(abs(before-after),1e-9)
            patch=ls.PatchEvaluator(raw,zz,ff,[len(z)//2-1,len(z)//2,len(z)//2+1],24)
            self.assertLess(abs(patch.area(zz,ff)-after),1e-9)
            self.assertEqual(ff[0],0.)
            self.assertEqual(ff[-1],1.)

    def test_exact_subdivision_has_no_new_source_corner(self):
        for n in (3,4,5,6):
            raw,z,f=ls.geo.load(ls.diag.SOURCES[n])
            zz,ff=ls.diag.midpoint_split(z,f,raw['symmetry_order'])
            _,_,dc,da,u,_,_=ls.diag.source_analysis(raw,zz,ff)
            for j in range(1,len(zz),2):
                for k in range(n):
                    before=dc[j-1]+1j*da[j-1]*u[j,k]
                    after=dc[j]+1j*da[j]*u[j,k]
                    angle=audit.cone([-u[j,k],-before,after])
                    self.assertIsNotNone(angle)
                    self.assertGreater(angle,179.999999)

    def test_tip_turning_identity(self):
        for width in (.2,.01,1e-6):
            height=1.
            incoming=height+1j*width
            outgoing=-height+1j*width
            turning=abs(np.angle(outgoing/incoming))
            opening=2*math.atan(width/height)
            self.assertAlmostEqual(turning+opening,math.pi,places=12)

    def test_graph_protected_from_other_arms(self):
        for n in range(3,21):
            other_cos=np.cos(2*np.pi*np.arange(1,n)/n)
            gap=1-max(0.,float(max(other_cos)))
            eps=gap/20
            # Every point of every other radial segment remains left of this
            # line, while the target graph is between -eps and +eps.
            largest_other_x=-1+eps+max(0.,float(max(other_cos)))
            self.assertLess(largest_other_x,-2*eps)
            self.assertLess(-1+eps,-2*eps)

    def test_infinite_comb_estimates(self):
        eps=.01
        heights=[]
        for j in range(2,21):
            centre=2.**(-j);nxt=2.**(-j-1)
            width=2.**(-2*j*j);width_next=2.**(-2*(j+1)**2)
            height=eps*2.**(-j*j)
            self.assertGreater(centre-nxt,width+width_next)
            heights.append(height)
        self.assertLess(2*sum(heights),eps)
        # The infinite omitted tail is bounded by a geometric series.
        self.assertLess(2*eps*2.**(-21*21)/(1-2.**(-43)),1e-130)

    def test_new_five_ray_branch(self):
        path=HERE/'five-ray-followups/verification.json'
        data=json.loads(path.read_text(encoding='utf-8'))
        branches={r['name']:r for r in data['branches']}
        new=branches['from4_best32'];control=branches['from3_best32']
        self.assertTrue(all(r['filtered_corner_count']==12 for r in new['checks']))
        self.assertTrue(all(r['filtered_corner_count']==0 for r in control['checks']))
        self.assertLess(new['checks'][-1]['area'],control['checks'][-1]['area']-1e-5)
        self.assertLess(abs(new['checks'][-1]['area']-new['checks'][-2]['area']),3e-9)
        extra=json.loads((HERE/'five-ray-followups/extra_direct_check.json').read_text(encoding='utf-8'))
        self.assertLess(extra['floating_outer_cover_area'],control['checks'][-1]['area'])


if __name__=='__main__':unittest.main()
