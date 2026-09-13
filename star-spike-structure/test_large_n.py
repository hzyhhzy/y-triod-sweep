"""Sanity checks for LARGE_N_LIMIT.md, not a numerical substitute for its proof.

The polynomial identity, rate minimization and disk-union derivative are
checked symbolically. Constructed nonmonotone paths also exercise the angular
gap/IVT argument. No finite sampling is used to certify the theorem.
"""
from __future__ import annotations

import cmath
import math
import unittest

import numpy as np
import sympy as sp


class LargeNChecks(unittest.TestCase):
    def test_quadratic_identity_exact(self):
        x, y, dx, dy, a = sp.symbols("x y dx dy a", real=True)
        p, d = x + sp.I * y, dx + sp.I * dy
        rot = sp.cos(a) - sp.I * sp.sin(a)
        lhs = sp.expand(sp.im(rot * (p - d) * sp.conjugate(p)))
        b_x = -sp.im(rot * d)
        b_y = sp.re(rot * d)
        rhs = -sp.sin(a) * (x*x + y*y) + b_x*x + b_y*y
        self.assertEqual(sp.simplify(lhs - rhs), 0)
        self.assertEqual(sp.trigsimp(b_x*b_x + b_y*b_y - dx*dx - dy*dy), 0)
        A, bx, by = sp.symbols("A bx by", real=True, nonzero=True)
        completed = A*((x + bx/(2*A))**2 + (y + by/(2*A))**2) - (bx*bx + by*by)/(4*A)
        self.assertEqual(sp.expand(completed - A*(x*x+y*y) - bx*x - by*y), 0)

    def test_rate_and_annulus_area_exact(self):
        delta, n = sp.symbols("delta n", positive=True)
        self.assertEqual(sp.expand(sp.pi*((1-delta)**2-delta**2) - sp.pi*(1-2*delta)), 0)
        deficit = 2*sp.pi*delta + 16*sp.pi**2/(n*delta)
        optimal_delta = sp.sqrt(8*sp.pi/n)
        self.assertEqual(sp.simplify(sp.diff(deficit, delta).subs(delta, optimal_delta)), 0)
        self.assertEqual(sp.simplify(deficit.subs(delta, optimal_delta)
                                    - 8*sp.sqrt(2)*sp.pi**sp.Rational(3, 2)/sp.sqrt(n)), 0)

    def test_disk_union_derivative_exact(self):
        s = sp.symbols("s", positive=True)
        union = 2*sp.pi - 2*sp.acos(s/2) + s*sp.sqrt(4-s*s)/2
        self.assertEqual(sp.simplify(sp.diff(union, s) - sp.sqrt(4-s*s)), 0)
        self.assertEqual(union.subs(s, 0), sp.pi)
        self.assertEqual(union.subs(s, 2), 2*sp.pi)

    def test_sublevel_case_bounds(self):
        rng = np.random.default_rng(20260908)
        for _ in range(5000):
            delta = rng.uniform(.0001, .4999)
            a = rng.uniform(-delta, delta)
            displacement = delta
            if rng.random() < .5:
                a = delta * rng.choice([-1, 1])
                displacement = delta * rng.random()
            A = -math.sin(a)
            h = 10.**rng.uniform(-10, -2)
            if abs(A) >= delta/4:
                middle = displacement**2 / (4*A*A)
                lo, hi = middle-h/abs(A), middle+h/abs(A)
                band = math.pi*(max(hi, 0)-max(lo, 0))
                self.assertLessEqual(band, 8*math.pi*h/delta + 1e-13)
            else:
                self.assertEqual(displacement, delta)
                self.assertGreaterEqual(delta-2*abs(A), delta/2)
                self.assertLessEqual(8*h/delta, 8*math.pi*h/delta)

    def test_nonmonotone_paths_hit_points_outside_band(self):
        rng = np.random.default_rng(904)
        hit_count = 0
        delta, n = .17, 257
        h = 2*math.pi/n
        for case in range(6):
            a = [-delta, delta, 0., delta/10, -delta/10, delta][case]
            d = delta*cmath.exp(1j*.81*case) if case < 5 else 0j

            def pose(t):
                f = t + .9*t*(1-t)*math.sin(8*math.pi*t)
                g = t - .9*t*(1-t)*math.sin(6*math.pi*t)
                return d*f*cmath.exp(.3j*math.sin(6*math.pi*t)), a*g

            # This oscillatory orientation really includes backward intervals.
            grid_angles = np.array([pose(float(t))[1] for t in np.linspace(0, 1, 1001)])
            if a != 0:
                self.assertTrue(np.any(np.diff(grid_angles)*a < 0))
            for _ in range(80):
                p = rng.uniform(delta+1e-4, 1-delta-1e-4)*cmath.exp(2j*math.pi*rng.random())
                end_phase = cmath.phase(1-d/p)-a
                polynomial = (cmath.exp(-1j*a)*(p-d)*p.conjugate()).imag
                self.assertAlmostEqual(polynomial, abs(p)*abs(p-d)*math.sin(end_phase), places=14)
                if abs(polynomial) <= h:
                    continue
                beta0, beta1 = cmath.phase(p), cmath.phase(p)+end_phase
                target_index = math.floor(min(beta0, beta1)/h)+1
                target = target_index*h
                self.assertTrue(min(beta0, beta1) < target < max(beta0, beta1))

                def value(t):
                    c, angle = pose(t)
                    self.assertLess(abs(c), delta+1e-14)
                    self.assertLess(abs(angle), delta+1e-14)
                    return beta0+cmath.phase(1-c/p)-angle-target

                lo, hi, flo = 0., 1., value(0.)
                self.assertLess(value(0.)*value(1.), 0)
                # Bisection only needs continuity and endpoint bracketing;
                # it does not assume this oscillatory function is monotone.
                for _ in range(65):
                    mid = (lo+hi)/2
                    fm = value(mid)
                    if flo*fm <= 0:
                        hi = mid
                    else:
                        lo, flo = mid, fm
                t = (lo+hi)/2
                c, angle = pose(t)
                radius = abs(p-c)
                self.assertTrue(0 < radius < 1)
                on_ray = c+radius*cmath.exp(1j*(angle+(target_index % n)*h))
                self.assertLess(abs(on_ray-p), 2e-12)
                hit_count += 1
        self.assertGreater(hit_count, 200)


if __name__ == "__main__":
    unittest.main(verbosity=2)
