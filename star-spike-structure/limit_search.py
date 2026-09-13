"""Local, nested motion refinements testing an infinite-spike mechanism.

Unlike diagnose.py, this releases NEW centre and lifted-angle nodes. It is a
bounded heuristic experiment, not a global optimality or fractality proof.
Only files in this research directory are written. Backtracking is allowed.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import shapely
from scipy.optimize import minimize
from threadpoolctl import threadpool_limits

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import diagnose as diag
geo = diag.geo


def shifted(raw, z, f, shift):
    """Choose another sector seam, preserving the sweep up to rigid rotation."""
    m = len(z); sym = raw['symmetry_order']; n = raw['n_arms']
    delta = 2*np.pi/(sym*n); om = np.exp(-2j*np.pi/sym)
    jj = np.arange(shift, shift+m)
    sector, index = np.divmod(jj, m)
    a0 = (f[shift % m] + shift//m)*delta
    zz = z[index]*om**sector*np.exp(-1j*a0)
    ff = np.r_[f[index]+sector-a0/delta, 1.]
    return zz, ff


def insert_nodes(raw, s, z, f, positions):
    ss = np.unique(np.r_[s, positions])
    c = np.r_[z, np.exp(-2j*np.pi/raw['symmetry_order'])*z[0]]
    cc = np.interp(ss, s, c.real)+1j*np.interp(ss, s, c.imag)
    aa = np.interp(ss, s, f)
    return ss, cc[:-1], aa


def union_rings(rings):
    if not rings:
        return shapely.GeometryCollection()
    pp = np.array([shapely.Polygon(r) for r in rings], object)
    bad = ~shapely.is_valid(pp)
    if np.any(bad):
        pp[bad] = shapely.make_valid(pp[bad])
    return shapely.union_all(pp, grid_size=1e-12)


def copies(g, symmetry):
    out = []
    for k in range(symmetry):
        a = -2*np.pi*k/symmetry
        mat = np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]])
        out.append(shapely.transform(g, lambda xy: xy@mat))
    return shapely.union_all(out, grid_size=1e-12)


class PatchEvaluator:
    def __init__(self, raw, z, f, indices, q=24):
        self.raw = raw; self.q = q
        self.n = raw['n_arms']; self.sym = raw['symmetry_order']
        self.delta = 2*np.pi/(self.n*self.sym)
        self.es = geo.edges(self.n, 'rays')
        self.active = sorted(set(j for i in indices for j in (i-1, i)))
        assert min(self.active) >= 0 and max(self.active) < len(z)
        rest = [j for j in range(len(z)) if j not in self.active]
        self.rest = copies(self.parts(z, f, rest), self.sym)

    def parts(self, z, f, indices):
        c = np.r_[z, np.exp(-2j*np.pi/self.sym)*z[0]]
        a = self.delta*f
        rings = []
        for j in indices:
            for p, b in self.es:
                rings.extend(geo.sheets(c[j], c[j+1], a[j], a[j+1], p, b, self.q))
        return union_rings(rings)

    def area(self, z, f):
        active = copies(self.parts(z, f, self.active), self.sym)
        return self.rest.area + shapely.difference(active, self.rest, grid_size=1e-12).area


class BudgetReached(Exception):
    pass


def thin_metrics(raw, z, f, q):
    g = geo.geometry(raw, z, f, q)
    row = diag.boundary_metrics(g, raw, diag.source_analysis(raw, z, f))
    return {k: row[k] for k in ('area', 'exterior_length_only', 'convex_corners_below_degrees',
                                'sharpest', 'holes', 'total_hole_area')}


def local_optimize(raw, s, z, f, free, spatial_scale, angle_scale, calls, seconds, seed):
    evaluator = PatchEvaluator(raw, z, f, free, q=24)
    free = np.array(free, int)
    count = len(free); delta = evaluator.delta
    scale = np.tile([spatial_scale, spatial_scale, angle_scale], count)
    started = time.perf_counter(); neval = 0; best = math.inf; best_y = np.zeros(3*count)
    history = []
    reference = evaluator.area(z, f)
    # Normalize objective so the same stopping rule works at smaller scales.
    objective_scale = max(1e-9, spatial_scale**2)

    def decode(y):
        values = (np.asarray(y)*scale).reshape(-1, 3)
        zz = z.copy(); ff = f.copy()
        zz[free] += values[:, 0]+1j*values[:, 1]
        ff[free] += values[:, 2]/delta
        return zz, ff

    def objective(y):
        nonlocal neval, best, best_y
        if neval >= calls or time.perf_counter()-started > seconds:
            raise BudgetReached()
        zz, ff = decode(y)
        value = float(evaluator.area(zz, ff)); neval += 1
        if value < best:
            best = value; best_y = np.asarray(y).copy()
            history.append({'call': neval, 'area': value})
        return (value-reference)/objective_scale

    starts = [np.zeros(3*count)]
    rng = np.random.default_rng(seed)
    # Alternating timing starts can introduce a small reversal but never force it.
    for sign in (-1., 1.):
        y = rng.normal(0, .06, (count, 3))
        y[:, 2] += sign*.18*(-1.)**np.arange(count)
        starts.append(y.ravel())
    messages = []
    for start in starts:
        try:
            res = minimize(objective, start, method='SLSQP', bounds=[(-1., 1.)]*(3*count),
                           options={'maxiter': 50, 'ftol': 1e-7, 'eps': 2e-5})
            messages.append(str(res.message))
        except BudgetReached:
            messages.append('explicit total call/time budget reached')
            break
    zz, ff = decode(best_y)
    return zz, ff, {'calls': neval, 'seconds': time.perf_counter()-started,
                   'baseline_q24': reference, 'best_q24': best,
                   'best_dimensionless_parameters': best_y.tolist(), 'spatial_scale': spatial_scale,
                   'angle_scale_radians': angle_scale, 'messages': messages, 'history': history}


def main():
    threadpool_limits(1)
    ap = argparse.ArgumentParser()
    ap.add_argument('--n', type=int, required=True, choices=[3,4,5,6])
    ap.add_argument('--levels', type=int, default=4)
    ap.add_argument('--calls', type=int, default=850)
    ap.add_argument('--seconds', type=float, default=100.)
    ap.add_argument('--joint', type=int)
    ap.add_argument('--candidate', type=Path)
    ap.add_argument('--follow-tip', action='store_true')
    ap.add_argument('--tag', default='sharpest')
    args = ap.parse_args()
    candidate = args.candidate.resolve() if args.candidate else diag.SOURCES[args.n]
    raw, z, f = geo.load(candidate); m = len(z)
    assert raw['n_arms'] == args.n
    # n=5 is a control at a high-turn centre-path joint, not a known acute tip.
    joints = {3:88, 4:0, 5:8, 6:8}
    original_joint = joints[args.n] if args.joint is None else args.joint % m
    shift = original_joint-m//2
    z, f = shifted(raw, z, f, shift)
    s = np.arange(m+1, dtype=float); centre = float(m//2)
    out = HERE/'limit-results'/f'n{args.n}_{args.tag}'
    out.mkdir(parents=True, exist_ok=True)
    report = {'status':'HEURISTIC_LOCAL_NESTED_REFINEMENT; no global or infinite-limit claim',
              'n':args.n, 'original_joint': original_joint, 'sector_shift':shift,
              'source':str(candidate.relative_to(HERE.parent)),
              'angle_backtracking_allowed': True, 'spatial_symmetry_retained':raw['symmetry_order'],
              'reflection_not_imposed':True, 'follow_tip':args.follow_tip, 'levels':[]}
    report['baseline'] = thin_metrics(raw, z, f, 256)
    previous_area = report['baseline']['area']
    for level in range(args.levels):
        h = 2.**(-level)
        new_positions = centre + h*np.array([-.5, .5])
        old_s = s.copy()
        positions = np.r_[new_positions, centre-h, centre+h] if args.follow_tip else new_positions
        s, z, f = insert_nodes(raw, s, z, f, positions)
        # Allow the tip itself to move as well as both freshly inserted nodes.
        free = [int(np.argmin(abs(s-p))) for p in [centre-h/2, centre, centre+h/2]]
        left = int(np.argmin(abs(s-(centre-h))))
        right = int(np.argmin(abs(s-(centre+h))))
        cc = np.r_[z, np.exp(-2j*np.pi/raw['symmetry_order'])*z[0]]
        delta = 2*np.pi/(raw['n_arms']*raw['symmetry_order'])
        length = max(abs(cc[right]-cc[free[1]]), abs(cc[free[1]]-cc[left]), 1e-7)
        angle = max(abs(f[right]-f[free[1]]), abs(f[free[1]]-f[left]))*delta
        spatial_scale = .35*length
        angle_scale = .35*max(angle, .05*length)
        before = {q:geo.area(raw, z, f, q) for q in (64,128,256)}
        zz, ff, run = local_optimize(raw, s, z, f, free, spatial_scale, angle_scale,
                                     args.calls, args.seconds, 1000*args.n+level)
        checks = {q:geo.area(raw, zz, ff, q) for q in (64,128,256)}
        gains = {q:before[q]-checks[q] for q in checks}
        gain_error = abs(gains[256]-gains[128])
        # An error heuristic, not a certificate. Discard unresolved tiny changes.
        accepted = gains[256] > max(5e-11, 8*gain_error)
        if accepted:
            z, f = zz, ff
        metrics = thin_metrics(raw, z, f, 256)
        new_indices = [int(np.argmin(abs(s-p))) for p in new_positions]
        sharp_new = [p for p in metrics['sharpest'] if p['joint'] % len(z) in new_indices
                     and p['nearest_joint_endpoint_distance'] < 1e-8]
        row = {'level':level+1, 'half_window_original_intervals':h,
               'window_centre_original_progress':centre,
               'nodes_per_sector':len(z), 'free_indices':free, 'new_indices':new_indices,
               'before_by_q':before, 'trial_by_q':checks, 'gain_by_q':gains,
               'gain_last_pair_difference':gain_error, 'accepted':accepted,
               'area_gain_from_previous_retained':previous_area-metrics['area'],
               'new_exposed_acute_corners_count':len(sharp_new),
               'new_exposed_acute_corners':sharp_new, 'metrics':metrics, 'run':run}
        report['levels'].append(row)
        previous_area=metrics['area']
        geo.save(out/f'level{level+1}.json', raw, z, f,
                 {'nonuniform_progress_nodes':s.tolist(), 'source':report['source'],
                  'research_only':True, 'diagnostic_area_q256':metrics['area']})
        (out/'summary.json').write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
        print(json.dumps({'n':args.n, 'level':level+1, 'accepted':accepted,
                          'area':metrics['area'], 'gain':gains[256], 'gain_error':gain_error,
                          'acute_corners':metrics['convex_corners_below_degrees']['30'],
                          'new_acute_corners':len(sharp_new), 'seconds':run['seconds']}), flush=True)
        if args.follow_tip:
            from audit_limit_results import analytic_corner_filter
            filtered=analytic_corner_filter(raw,z,f,metrics)
            near=[p for p in filtered if p['joint']<len(z)
                  and abs(s[p['joint']]-centre)<=h+1e-10]
            if near:
                # Follow a migrating local tip, without counting its new node
                # identity as a new physical branch. The total corner count
                # remains a separate audited metric.
                selected=min(near,key=lambda p:p['analytic_cone_degrees'])
                centre=float(s[selected['joint']])
    print(json.dumps({'saved':str(out/'summary.json')}), flush=True)


if __name__ == '__main__':
    main()
