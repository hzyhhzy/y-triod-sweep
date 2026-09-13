"""Fold-aware numerical sweep of PL-centre, PL-angle crosses (unit arms).

For F(t,s)=c0+t*dc+s*exp(i*(a0+t*da)), -1 <= s <= 1,
det(F_t,F_s)=det(dc,e)-s*da.  Split the parameter rectangle at
s=det(dc,e)/da.  Each orientation sheet is represented by its endpoint
and fold boundaries, rather than by a convex hull spanning the two sheets.
Boundary chords remain numerical approximations; this is not a certificate.
"""
from __future__ import annotations

import argparse
import json
import math
import time
from pathlib import Path

import numpy as np
import shapely

OMEGA = np.exp(-2j * np.pi / 5)
DELTA = np.pi / 10


def load(path):
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    z = np.asarray([complex(*p) for p in raw["sector_knots_re_im"]])
    f = np.asarray(raw["sector_orientation_fractions"])
    return raw, z, f


def fold_cuts(dc, a0, da):
    """Include every fold/endpoint event analytically within this time cell."""
    cuts = [0.0, 1.0]
    if abs(da) < 1e-13 or abs(dc) < 1e-15:
        return cuts
    phase = np.angle(dc)
    amin, amax = sorted([a0 - phase, a0 + da - phase])
    for s in (-1.0, 1.0):
        value = s * da / abs(dc)
        if abs(value) <= 1.0:
            angle = math.asin(value)
            for base in (angle, math.pi - angle):
                kmin = math.ceil((amin - base) / (2 * math.pi))
                kmax = math.floor((amax - base) / (2 * math.pi))
                for k in range(kmin, kmax + 1):
                    t = (base + k * 2 * math.pi + phase - a0) / da
                    if 1e-12 < t < 1 - 1e-12:
                        cuts.append(t)
    return sorted(set(cuts))


def sheet_polygons(c0, c1, a0, a1, q):
    dc, da = c1 - c0, a1 - a0
    cuts = fold_cuts(dc, a0, da)
    points = []
    for left, right in zip(cuts[:-1], cuts[1:]):
        count = max(2, int(math.ceil(q * (right - left))) + 1)
        t = np.linspace(left, right, count)
        c = c0 + dc * t
        e = np.exp(1j * (a0 + da * t))
        low, high = c - e, c + e
        if abs(da) < 1e-13:
            rings = [np.r_[low, high[::-1]]]
        else:
            s = np.imag(np.conj(dc) * e) / da
            mid_s = float(np.imag(np.conj(dc) * np.exp(1j * (a0 + da * (left + right) / 2))) / da)
            if mid_s <= -1 or mid_s >= 1:
                rings = [np.r_[low, high[::-1]]]
            else:
                fold = c + np.clip(s, -1, 1) * e
                rings = [np.r_[low, fold[::-1]], np.r_[fold, high[::-1]]]
        for ring in rings:
            points.append(np.column_stack([ring.real, ring.imag]))
    return points


def full_nodes(z, f):
    z1 = np.r_[z, OMEGA*z[0]]
    c = np.concatenate([OMEGA**s*z for s in range(5)])
    a = np.concatenate([(s + f[:-1])*DELTA for s in range(5)])
    return np.r_[c, z[0]], np.r_[a, 5*DELTA]


def geometry_full(c, a, q=16):
    rings = []
    for i in range(len(c)-1):
        for k in range(2):
            rings.extend(sheet_polygons(c[i], c[i+1], a[i]+k*np.pi/2, a[i+1]+k*np.pi/2, q))
    # Rings have variable point counts because fold/endpoint events are exact.
    polys = np.asarray([shapely.Polygon(r) for r in rings], dtype=object)
    valid = shapely.is_valid(polys)
    if not np.all(valid):
        polys[~valid] = shapely.make_valid(polys[~valid])
    return shapely.union_all(polys, grid_size=1e-12)


def geometry(z, f, q=16):
    sector = geometry_full(np.r_[z, OMEGA*z[0]], f*DELTA, q=q)
    copies = []
    for j in range(5):
        angle = -j*2*np.pi/5
        matrix = np.array([[np.cos(angle),np.sin(angle)],[-np.sin(angle),np.cos(angle)]])
        copies.append(shapely.transform(sector,lambda xy: xy@matrix))
    return shapely.union_all(copies,grid_size=1e-12)


def area(z, f, q=16):
    return float(geometry(z, f, q).area)


def encode(z, f):
    m = len(z)
    x = [z[0].real]
    for j in range(1, m//2):
        x.extend([z[j].real, z[j].imag])
    x.append(float(np.real(z[m//2]*np.exp(1j*np.pi/5))))
    x.extend(f[1:m//2]*DELTA)
    return np.asarray(x)


def decode(x, m):
    z = np.zeros(m, complex)
    z[0] = x[0]
    for j in range(1,m//2):
        z[j] = x[2*j-1]+1j*x[2*j]
        z[m-j] = OMEGA*np.conj(z[j])
    z[m//2] = x[m-1]*np.exp(-1j*np.pi/5)
    f = np.zeros(m+1)
    f[0], f[m//2], f[m] = 0, .5, 1
    f[1:m//2] = x[m:]/DELTA
    f[m//2+1:m] = 1-f[m//2-1:0:-1]
    return z, f


def save(path, z, f, extra=None):
    data = {"status": "NUMERICAL_CANDIDATE; fold-sheet boundary approximation", "n_arms":4,
            "arm_length":1.0,"symmetry_order":5,"m":len(z),
            "sector_knots_re_im":[[float(v.real),float(v.imag)] for v in z],
            "sector_orientation_fractions":[float(v) for v in f]}
    if extra:
        data.update(extra)
    Path(path).parent.mkdir(exist_ok=True,parents=True)
    Path(path).write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("candidate")
    ap.add_argument("--q",nargs="+",type=int,default=[4,8,16,32,64,128])
    ap.add_argument("--output")
    args=ap.parse_args()
    _,z,f=load(args.candidate)
    rows=[]
    for q in args.q:
        started=time.perf_counter()
        g=geometry(z,f,q)
        row={"q":q,"area":float(g.area),"seconds":time.perf_counter()-started,"valid":bool(g.is_valid),"type":g.geom_type}
        rows.append(row)
        print(json.dumps(row),flush=True)
    if args.output:
        Path(args.output).write_text(json.dumps({"candidate":args.candidate,"rows":rows},indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    main()
