"""Sanity checks, not a formal verification of the GEOS computations."""
import math
import unittest
from pathlib import Path

import numpy as np
from threadpoolctl import threadpool_limits

import envelope as env


class EnvelopeTests(unittest.TestCase):
    def test_stationary_cross_has_zero_area(self):
        g=env.geometry_full(np.array([0j,0j]),np.array([0.,0.]),q=8)
        self.assertAlmostEqual(g.area,0.,places=12)

    def test_horizontal_translation(self):
        # The vertical bar sweeps a rectangle of width .2 and height 2;
        # the horizontal bar adds only zero-area line pieces.
        g=env.geometry_full(np.array([0j,.2+0j]),np.array([0.,0.]),q=8)
        self.assertAlmostEqual(g.area,.4,places=11)

    def test_fixed_center_rotation(self):
        q=128
        g=env.geometry_full(np.array([0j,0j]),np.array([0.,np.pi/2]),q=q)
        expected=2*q*math.sin(math.pi/(2*q))
        self.assertAlmostEqual(g.area,expected,places=10)

    def test_fold_endpoint_event(self):
        cuts=env.fold_cuts(2+0j,0.,.3)
        self.assertEqual(len(cuts),3)
        self.assertAlmostEqual(cuts[1],math.asin(.15)/.3,places=13)

    def test_encode_decode(self):
        _,z,f=env.load(Path(__file__).parent/"joint40_from20.json")
        zz,ff=env.decode(env.encode(z,f),len(z))
        np.testing.assert_allclose(zz,z,rtol=0,atol=1e-15)
        np.testing.assert_allclose(ff,f,rtol=0,atol=1e-15)

    def test_spatial_copy_matches_explicit_motion(self):
        _,z,f=env.load(Path(__file__).parent/"joint40_from20.json")
        c,a=env.full_nodes(z,f)
        self.assertAlmostEqual(env.geometry(z,f,8).area,env.geometry_full(c,a,8).area,places=9)


if __name__=="__main__":
    threadpool_limits(1)
    unittest.main()
