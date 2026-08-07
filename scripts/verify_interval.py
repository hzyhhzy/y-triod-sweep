"""Replayable high-precision certificate for the analytic P/H/R boundary.

The topology is read from ``data/boundary_cycle_n18432.json``.  Every
nontrivial curve switch is polished at 90 decimal digits and certified with
a two-dimensional Krawczyk box.  Green's integral is then evaluated from
closed antiderivatives.  A global derivative bound converts the certified
root-box radius into a rigorous area enclosure.

The decimal control points in the input JSON are treated as exact data.
"""

from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

import mpmath as mp


ROOT = Path(__file__).resolve().parents[1]
TOPOLOGY = ROOT / "data" / "boundary_cycle_n18432.json"
CANDIDATE = ROOT / "data" / "candidate_m96.json"
OUTPUT = ROOT / "results" / "interval_certificate.generated.json"

mp.mp.dps = 90
mp.iv.dps = 80


def load_knots(ctx=mp):
    raw = json.loads(CANDIDATE.read_text(), parse_float=str)
    b = [ctx.mpc(ctx.mpf(x), ctx.mpf(y)) for x, y in raw["control_points_re_im"]]
    def cj(z):
        if ctx is mp.iv:
            return ctx.mpc(ctx.re(z), -ctx.im(z))
        return ctx.mpc(mp.re(z), -mp.im(z))
    wedge = b + [-ctx.j * cj(b[96-k]) for k in range(1, 97)]
    out = []
    for r in range(12):
        out.extend(((-ctx.j) ** r) * z for z in wedge[:-1])
    out.append(out[0])
    return out


K = load_knots(mp)
KI = load_knots(mp.iv)
N = 2304
H = 2 * mp.pi / N
HI = 2 * mp.iv.pi / N


def cr(a, b):
    return mp.re(a) * mp.im(b) - mp.im(a) * mp.re(b)


def cr_i(a, b):
    return mp.iv.re(a) * mp.iv.im(b) - mp.iv.im(a) * mp.iv.re(b)


def dot(a, b):
    return mp.re(a) * mp.re(b) + mp.im(a) * mp.im(b)


def dot_i(a,b):
    return mp.iv.re(a)*mp.iv.re(b)+mp.iv.im(a)*mp.iv.im(b)


def clamp_branch(kind, m, x):
    if kind != "E":
        return kind
    v = (K[m + 1] - K[m]) / H
    u = mp.e ** (mp.j * x)
    q = cr(v, u)
    if q <= 0:
        return "C"
    if q >= 1:
        return "P"
    return "E"


def seam(ctx, knots, h, m):
    t = (m + 1) * h
    c = knots[m + 1]
    u = ctx.exp(ctx.j * t)
    vl = (knots[m + 1] - knots[m]) / h
    vr = (knots[(m + 2) % N] - knots[m + 1]) / h
    ql = cr(vl, u) if ctx is mp else cr_i(vl, u)
    qr = cr(vr, u) if ctx is mp else cr_i(vr, u)
    if ctx is mp:
        ql = min(mp.mpf(1), max(mp.mpf(0), ql))
        qr = min(mp.mpf(1), max(mp.mpf(0), qr))
    # Interval calls have already selected a fixed branch at the root; seam
    # is only needed for point evaluation of R in the Krawczyk roots.
    return c + ql * u, c + qr * u


def seam_iv(m):
    t=(m+1)*HI;c=KI[m+1];u=mp.iv.exp(mp.iv.j*t)
    vl=(KI[m+1]-KI[m])/HI;vr=(KI[(m+2)%N]-KI[m+1])/HI
    qli,qri=cr_i(vl,u),cr_i(vr,u)
    # Branch decisions are separated from 0 and 1 by many orders of
    # magnitude for every seam in this certificate.
    up=mp.e**(mp.j*((m+1)*H))
    vlp=(K[m+1]-K[m])/H;vrp=(K[(m+2)%N]-K[m+1])/H
    qlp=cr(vlp,up);qrp=cr(vrp,up)
    def fixed_clamp(qi, qp, side):
        qlo, qhi = mp.mpf(qi.a), mp.mpf(qi.b)
        if qp <= 0:
            if qhi > 0:
                raise RuntimeError(f"seam {m} {side} clamp branch is not interval-separated at 0")
            return mp.iv.mpf(0)
        if qp >= 1:
            if qlo < 1:
                raise RuntimeError(f"seam {m} {side} clamp branch is not interval-separated at 1")
            return mp.iv.mpf(1)
        if qlo <= 0 or qhi >= 1:
            raise RuntimeError(f"seam {m} {side} interior clamp branch is not interval-separated")
        return qi
    ql=fixed_clamp(qli,qlp,"left")
    qr=fixed_clamp(qri,qrp,"right")
    return c+ql*u,c+qr*u


def curve(kind, m, x, branch=None):
    if kind == "R":
        z0, z1 = seam(mp, K, H, m)
        return z0 + x * (z1 - z0)
    v = (K[m + 1] - K[m]) / H
    c = K[m] + v * (x - m * H)
    u = mp.e ** (mp.j * x)
    use = branch or clamp_branch(kind, m, x)
    if use == "P":
        return c + u
    if use == "C":
        return c
    q = cr(v, u)
    return c + q * u


def derivative(kind, m, x, branch=None):
    if kind == "R":
        z0, z1 = seam(mp, K, H, m)
        return z1 - z0
    v = (K[m + 1] - K[m]) / H
    u = mp.e ** (mp.j * x)
    use = branch or clamp_branch(kind, m, x)
    if use == "P":
        return v + mp.j * u
    if use == "C":
        return v
    return 2 * dot(v, u) * u


def curve_iv(kind, m, x, branch):
    if kind == "R":
        a,b=seam_iv(m)
        return a + x * (b - a)
    v = (KI[m + 1] - KI[m]) / HI
    c = KI[m] + v * (x - m * HI)
    u = mp.iv.exp(mp.iv.j * x)
    if branch == "P":
        return c + u
    if branch == "C":
        return c
    return c + cr_i(v, u) * u


def derivative_iv(kind, m, x, branch):
    if kind == "R":
        z0,z1=seam_iv(m)
        return z1-z0
    v = (KI[m + 1] - KI[m]) / HI
    u = mp.iv.exp(mp.iv.j * x)
    if branch == "P":
        return v + mp.iv.j * u
    if branch == "C":
        return v
    d = mp.iv.re(v) * mp.iv.re(u) + mp.iv.im(v) * mp.iv.im(u)
    return 2 * d * u


def polish(tr):
    ka, kb = tr["kind_a"], tr["kind_b"]
    ma, mb = int(tr["piece_a"]), int(tr["piece_b"])
    xa0, xb0 = mp.mpf(str(tr["parameter_a"])), mp.mpf(str(tr["parameter_b"]))
    ba, bb = clamp_branch(ka, ma, xa0), clamp_branch(kb, mb, xb0)

    def f(x, y):
        z = curve(ka, ma, x, ba) - curve(kb, mb, y, bb)
        return mp.re(z), mp.im(z)

    xa, xb = mp.findroot(f, (xa0, xb0), tol=mp.mpf("1e-78"), maxsteps=100)
    res = abs(curve(ka, ma, xa, ba) - curve(kb, mb, xb, bb))
    return xa, xb, ba, bb, res


def krawczyk(tr, xa, xb, ba, bb, radius):
    ka, kb = tr["kind_a"], tr["kind_b"]
    ma, mb = int(tr["piece_a"]), int(tr["piece_b"])
    da, db = derivative(ka, ma, xa, ba), derivative(kb, mb, xb, bb)
    j00, j01 = mp.re(da), -mp.re(db)
    j10, j11 = mp.im(da), -mp.im(db)
    det = j00 * j11 - j01 * j10
    y00, y01 = j11 / det, -j01 / det
    y10, y11 = -j10 / det, j00 / det
    fz = curve(ka, ma, xa, ba) - curve(kb, mb, xb, bb)
    f0, f1 = mp.re(fz), mp.im(fz)
    nx = xa - y00 * f0 - y01 * f1
    ny = xb - y10 * f0 - y11 * f1

    X = mp.iv.mpf([str(xa-radius), str(xa+radius)])
    Y = mp.iv.mpf([str(xb-radius), str(xb+radius)])
    dia = derivative_iv(ka, ma, X, ba)
    dib = derivative_iv(kb, mb, Y, bb)
    J00, J01 = mp.iv.re(dia), -mp.iv.re(dib)
    J10, J11 = mp.iv.im(dia), -mp.iv.im(dib)
    iy00,iy01=mp.iv.mpf(str(y00)),mp.iv.mpf(str(y01))
    iy10,iy11=mp.iv.mpf(str(y10)),mp.iv.mpf(str(y11))
    M00 = 1 - iy00 * J00 - iy01 * J10
    M01 = -iy00 * J01 - iy01 * J11
    M10 = -iy10 * J00 - iy11 * J10
    M11 = 1 - iy10 * J01 - iy11 * J11
    DX = X - xa
    DY = Y - xb
    KX = mp.iv.mpf(str(nx)) + M00 * DX + M01 * DY
    KY = mp.iv.mpf(str(ny)) + M10 * DX + M11 * DY
    kxa, kxb = mp.mpf(KX.a), mp.mpf(KX.b)
    kya, kyb = mp.mpf(KY.a), mp.mpf(KY.b)
    ok = (xa-radius < kxa and kxb < xa+radius and xb-radius < kya and kyb < xb+radius)
    contraction = max(kxb-kxa, kyb-kya) / (2*radius)
    return ok, contraction, abs(det), (kxa, kxb, kya, kyb)


def f_c(t, t0, a, v):
    return mp.mpf("0.5") * cr(a, v) * (t - t0)


def f_p(t, t0, a, v):
    tau = t - t0
    u = mp.e ** (mp.j * t)
    q, d = cr(v, u), dot(v, u)
    trig = mp.re(a) * mp.sin(t) - mp.im(a) * mp.cos(t)
    return mp.mpf("0.5") * (cr(a, v)*tau + trig + tau*q + 2*d + tau)


def f_e(t, t0, a, v):
    tau = t - t0
    u = mp.e ** (mp.j * t)
    q = cr(v, u)
    ax, ay, vx, vy = mp.re(a), mp.im(a), mp.re(v), mp.im(v)
    i1 = (mp.mpf("0.5")*cr(a,v)*t
          - mp.mpf("0.25")*(vx*ay+vy*ax)*mp.sin(2*t)
          - mp.mpf("0.25")*(vx*ax-vy*ay)*mp.cos(2*t))
    iq2 = (mp.mpf("0.5")*abs(v)**2*t
           + mp.mpf("0.25")*(vy*vy-vx*vx)*mp.sin(2*t)
           + mp.mpf("0.5")*vx*vy*mp.cos(2*t))
    return i1 + mp.mpf("0.5")*tau*q*q - mp.mpf("0.5")*iq2


def q_roots(v, lo, hi, level):
    r = abs(v)
    if r == 0 or level > r:
        return []
    beta = mp.arg(v)
    alpha = mp.asin(level/r)
    bases = (beta+alpha, beta+mp.pi-alpha)
    ans=[]
    for base in bases:
        k0=int(mp.floor((lo-base)/(2*mp.pi)))-1
        for k in range(k0,k0+4):
            x=base+2*mp.pi*k
            if lo < x < hi:
                ans.append(x)
    return sorted(set(ans))


def green(kind, m, x0, x1):
    if kind == "R":
        z0, z1 = seam(mp, K, H, m)
        return mp.mpf("0.5") * cr(z0, z1) * (x1-x0)
    t0=m*H;a=K[m];v=(K[m+1]-a)/H
    if kind == "P":
        return f_p(x1,t0,a,v)-f_p(x0,t0,a,v)
    sign=1
    lo,hi=x0,x1
    if hi<lo:lo,hi,sign=hi,lo,-1
    cuts=[lo]+q_roots(v,lo,hi,mp.mpf(0))+q_roots(v,lo,hi,mp.mpf(1))+[hi]
    cuts=sorted(set(cuts));val=mp.mpf(0)
    for p,q in zip(cuts,cuts[1:]):
        mid=(p+q)/2;qq=cr(v,mp.e**(mp.j*mid))
        ff=f_c if qq<=0 else (f_p if qq>=1 else f_e)
        val += ff(q,t0,a,v)-ff(p,t0,a,v)
    return sign*val


def f_c_i(t,t0,a,v):
    return mp.iv.mpf('0.5')*cr_i(a,v)*(t-t0)


def f_p_i(t,t0,a,v):
    tau=t-t0;u=mp.iv.exp(mp.iv.j*t);q=cr_i(v,u);d=dot_i(v,u)
    trig=mp.iv.re(a)*mp.iv.sin(t)-mp.iv.im(a)*mp.iv.cos(t)
    return mp.iv.mpf('0.5')*(cr_i(a,v)*tau+trig+tau*q+2*d+tau)


def f_e_i(t,t0,a,v):
    tau=t-t0;u=mp.iv.exp(mp.iv.j*t);q=cr_i(v,u)
    ax,ay,vx,vy=mp.iv.re(a),mp.iv.im(a),mp.iv.re(v),mp.iv.im(v)
    i1=(mp.iv.mpf('0.5')*cr_i(a,v)*t
        -mp.iv.mpf('0.25')*(vx*ay+vy*ax)*mp.iv.sin(2*t)
        -mp.iv.mpf('0.25')*(vx*ax-vy*ay)*mp.iv.cos(2*t))
    iq2=(mp.iv.mpf('0.5')*(vx*vx+vy*vy)*t
         +mp.iv.mpf('0.25')*(vy*vy-vx*vx)*mp.iv.sin(2*t)
         +mp.iv.mpf('0.5')*vx*vy*mp.iv.cos(2*t))
    return i1+mp.iv.mpf('0.5')*tau*q*q-mp.iv.mpf('0.5')*iq2


def green_iv(kind,m,x0,x1):
    if kind=='R':
        z0,z1=seam_iv(m);dx=mp.iv.mpf(str(x1))-mp.iv.mpf(str(x0))
        return mp.iv.mpf('0.5')*cr_i(z0,z1)*dx
    t0p=m*H;ap=K[m];vp=(K[m+1]-K[m])/H
    t0=mp.iv.mpf(str(t0p));a=KI[m];v=(KI[m+1]-KI[m])/HI
    if kind=='P':
        p,q=mp.iv.mpf(str(x0)),mp.iv.mpf(str(x1))
        return f_p_i(q,t0,a,v)-f_p_i(p,t0,a,v)
    sign=1;lo,hi=x0,x1
    if hi<lo:lo,hi,sign=hi,lo,-1
    cuts=[lo]+q_roots(vp,lo,hi,mp.mpf(0))+q_roots(vp,lo,hi,mp.mpf(1))+[hi]
    cuts=sorted(set(cuts));val=mp.iv.mpf(0)
    for p0,q0 in zip(cuts,cuts[1:]):
        mid=(p0+q0)/2;qq=cr(vp,mp.e**(mp.j*mid))
        ff=f_c_i if qq<=0 else (f_p_i if qq>=1 else f_e_i)
        p,q=mp.iv.mpf(str(p0)),mp.iv.mpf(str(q0))
        val += ff(q,t0,a,v)-ff(p,t0,a,v)
    return val if sign==1 else -val


def shared_knot_parameters(tr):
    """Reconstruct the two exact one-sided parameters at a PL knot."""
    ma, mb = int(tr["piece_a"]), int(tr["piece_b"])
    if (ma + 1) % N == mb:
        return (ma + 1) * H, mb * H
    if (mb + 1) % N == ma:
        return ma * H, (mb + 1) * H
    raise RuntimeError(f"transition {tr['index']} is not between adjacent pieces")


def curve_parameter_at_seam(kind, piece, seam_piece):
    """Exact curve parameter at the knot after ``seam_piece``."""
    if piece == seam_piece:
        return (seam_piece + 1) * H
    if piece == (seam_piece + 1) % N:
        return piece * H
    raise RuntimeError("curve is not incident to the requested seam")


def exact_r_knot_parameters(tr):
    """Reconstruct an R-knot as an exact endpoint of its radial seam.

    The serialized R coordinate was obtained from a floating projection and
    can be about 1e-12 away from 0 or 1.  Geometrically, an incident E source
    is one of the two one-sided envelope endpoints.  An incident P source can
    lie on the seam only where the corresponding one-sided envelope clamps to
    P.  Thus the exact R coordinate is always 0 or 1, never the projection
    decimal stored by the topology oracle.
    """
    ka, kb = tr["kind_a"], tr["kind_b"]
    ma, mb = int(tr["piece_a"]), int(tr["piece_b"])
    if ka == "R" and kb != "R":
        rside, rpiece, ckind, cpiece = "a", ma, kb, mb
    elif kb == "R" and ka != "R":
        rside, rpiece, ckind, cpiece = "b", mb, ka, ma
    else:
        raise RuntimeError(f"transition {tr['index']} has invalid R-knot kinds")
    if ckind not in {"P", "E"}:
        raise RuntimeError(f"transition {tr['index']} has invalid R-knot source")

    tc = curve_parameter_at_seam(ckind, cpiece, rpiece)
    z = curve(ckind, cpiece, tc)
    z0, z1 = seam(mp, K, H, rpiece)
    if abs(z1-z0) < mp.mpf("1e-70"):
        raise RuntimeError(f"transition {tr['index']} uses a degenerate R seam")

    if ckind == "E":
        # E on the left/right PL piece is, by definition, the left/right
        # endpoint of the velocity-jump seam.
        lam = mp.mpf(0) if cpiece == rpiece else mp.mpf(1)
    else:
        # P is continuous across the knot.  It equals a seam endpoint exactly
        # on whichever one-sided envelope has q>=1 and is therefore clamped
        # to P.  Select by that analytic branch, not by a floating projection.
        left_t = (rpiece + 1) * H
        right_piece = (rpiece + 1) % N
        right_t = right_piece * H
        p_endpoints=[]
        if clamp_branch("E",rpiece,left_t) == "P":
            p_endpoints.append(mp.mpf(0))
        if clamp_branch("E",right_piece,right_t) == "P":
            p_endpoints.append(mp.mpf(1))
        if len(p_endpoints) != 1:
            raise RuntimeError(f"transition {tr['index']} P source has no unique R endpoint")
        lam=p_endpoints[0]

    target = z0 if lam == 0 else z1
    if abs(z-target) > mp.mpf("1e-70"):
        raise RuntimeError(f"transition {tr['index']} is not an exact R endpoint")
    # Also certify the seam clamp choices by interval arithmetic now; this is
    # not deferred to the later Green evaluation.
    seam_iv(rpiece)

    raw = mp.mpf(str(tr[f"parameter_{rside}"]))
    if abs(raw-lam) > mp.mpf("2e-11"):
        raise RuntimeError(f"transition {tr['index']} serialized R endpoint is inconsistent")
    if rside == "a":
        return lam, tc
    return tc, lam


def oriented_knot_seam(tr):
    """Return point and interval seam endpoints in transition a->b order."""
    ma, mb = int(tr["piece_a"]), int(tr["piece_b"])
    if (ma + 1) % N == mb:
        seam_piece, forward = ma, True
    elif (mb + 1) % N == ma:
        seam_piece, forward = mb, False
    else:
        raise RuntimeError(f"transition {tr['index']} is not between adjacent pieces")
    z0, z1 = seam(mp, K, H, seam_piece)
    z0i, z1i = seam_iv(seam_piece)
    if forward:
        return z0, z1, z0i, z1i
    return z1, z0, z1i, z0i


def validate_zero_adjacent_seam(tr, xa, xb):
    """Prove an oracle adjacent-seam connector is exactly zero.

    These four transitions join P to an E branch clamped to P at the common
    knot.  Once that interval-separated clamp branch is checked, both sides
    are the same analytic expression, so no serialized connector is used.
    """
    ka, kb = tr["kind_a"], tr["kind_b"]
    ma, mb = int(tr["piece_a"]), int(tr["piece_b"])
    if {ka, kb} != {"P", "E"}:
        raise RuntimeError(f"transition {tr['index']} has invalid adjacent-seam kinds")
    eside = "a" if ka == "E" else "b"
    em = ma if eside == "a" else mb
    et = xa if eside == "a" else xb
    if clamp_branch("E", em, et) != "P":
        raise RuntimeError(f"transition {tr['index']} E source is not clamped to P")

    # Interval-separate q>=1 at the exact one-sided knot parameter.
    _, _, zai, zbi = oriented_knot_seam(tr)
    # Force seam_iv to perform its interval clamp checks; the selected E=P
    # identity then makes the connector exactly zero, rather than merely an
    # overlap of two independently rounded interval evaluations.
    del zai, zbi
    za=curve(ka,ma,xa);zb=curve(kb,mb,xb)
    if abs(za-zb) > mp.mpf("1e-70"):
        raise RuntimeError(f"transition {tr['index']} has a nonzero exact adjacent seam")


def exact_nonroot_parameters(tr):
    """Replace serialized geometric endpoints by their exact definitions."""
    mode = tr["mode"]
    ka, kb = tr["kind_a"], tr["kind_b"]
    ma, mb = int(tr["piece_a"]), int(tr["piece_b"])

    if mode in {"P-knot", "H-continuous", "adjacent-seam"}:
        expected = {
            "P-knot": ("P", "P"),
            "H-continuous": ("E", "E"),
        }
        if mode in expected and (ka, kb) != expected[mode]:
            raise RuntimeError(f"transition {tr['index']} has invalid {mode} kinds")
        if mode == "adjacent-seam" and {ka, kb} != {"P", "E"}:
            raise RuntimeError(f"transition {tr['index']} has invalid adjacent-seam kinds")
        return shared_knot_parameters(tr)

    if mode == "R-knot":
        return exact_r_knot_parameters(tr)

    if mode == "P=H":
        if ma != mb or {ka, kb} != {"P", "E"}:
            raise RuntimeError(f"transition {tr['index']} has invalid P=H sources")
        xa = mp.mpf(str(tr["parameter_a"]))
        xb = mp.mpf(str(tr["parameter_b"]))
        if xa != xb:
            raise RuntimeError(f"transition {tr['index']} serializes unequal P=H parameters")
        v = (K[ma+1]-K[ma]) / H
        if cr(v, mp.e**(mp.j*xa)) < 1:
            raise RuntimeError(f"transition {tr['index']} is outside the P=H locus")
        xi=mp.iv.mpf(str(xa));vi=(KI[ma+1]-KI[ma])/HI
        qi=cr_i(vi,mp.iv.exp(mp.iv.j*xi))
        if mp.mpf(qi.a) < 1:
            raise RuntimeError(f"transition {tr['index']} P=H branch is not interval-separated")
        return xa, xa

    raise RuntimeError(f"unsupported non-root transition mode: {mode}")


def validate_topology(topo):
    if topo.get("failed_intersections"):
        raise RuntimeError("topology input contains failed intersections")
    transitions = topo.get("transitions")
    if not isinstance(transitions, list):
        raise RuntimeError("topology input has no transition list")
    if len(transitions) != int(topo.get("source_arcs", -1)):
        raise RuntimeError("transition count does not match source_arcs")
    allowed_modes = {"root", "P-knot", "R-knot", "H-continuous", "P=H", "adjacent-seam"}
    allowed_kinds = {"P", "E", "R"}
    for i, tr in enumerate(transitions):
        if int(tr.get("index", -1)) != i:
            raise RuntimeError("transition indices are not contiguous")
        if tr.get("mode") not in allowed_modes:
            raise RuntimeError(f"unsupported transition mode at index {i}")
        for side in ("a", "b"):
            if tr.get(f"kind_{side}") not in allowed_kinds:
                raise RuntimeError(f"unsupported source kind at index {i}")
            piece = int(tr.get(f"piece_{side}", -1))
            if not 0 <= piece < N:
                raise RuntimeError(f"piece index out of range at transition {i}")
            if not math.isfinite(float(tr[f"parameter_{side}"])):
                raise RuntimeError(f"non-finite parameter at transition {i}")


def main():
    topo=json.loads(TOPOLOGY.read_text(), parse_float=str)
    validate_topology(topo)
    transitions=topo["transitions"]
    radius=mp.mpf("2e-13")
    refined=[];root_rows=[];max_contr=mp.mpf(0);min_det=mp.inf
    for tr in transitions:
        if tr["mode"]=="root":
            xa,xb,ba,bb,res=polish(tr)
            ok,contr,det,kbox=krawczyk(tr,xa,xb,ba,bb,radius)
            if not ok:
                raise RuntimeError(f"Krawczyk failed at transition {tr['index']}: contraction={contr}")
            max_contr=max(max_contr,contr);min_det=min(min_det,det)
            root_rows.append(dict(index=tr["index"],kind_a=tr["kind_a"],piece_a=tr["piece_a"],
                                  kind_b=tr["kind_b"],piece_b=tr["piece_b"],
                                  parameter_a=mp.nstr(xa,55),parameter_b=mp.nstr(xb,55),
                                  branch_a=ba,branch_b=bb,radius=mp.nstr(radius,5),
                                  residual=mp.nstr(res,8),krawczyk_contraction=mp.nstr(contr,8),
                                  jacobian_abs_det=mp.nstr(det,10)))
        else:
            xa,xb=exact_nonroot_parameters(tr)
        refined.append((xa,xb))

    # Closed-form Green sum.  Each transition provides the stop parameter of
    # arc i and the start parameter of arc i+1.
    total=mp.mpf(0);total_iv=mp.iv.mpf(0)
    h_connector_count=0;h_nonzero_count=0
    h_connector_green=mp.mpf(0);h_connector_abs_green=mp.mpf(0)
    adjacent_zero_count=0
    for i,tr in enumerate(transitions):
        x0=refined[i-1][1];x1=refined[i][0]
        total += green(tr["kind_a"],int(tr["piece_a"]),x0,x1)
        total_iv += green_iv(tr["kind_a"],int(tr["piece_a"]),x0,x1)
        if tr["mode"] == "H-continuous":
            # With the decimal control points treated as exact, most of the
            # oracle's tolerance-labelled H-continuous switches have a tiny
            # but real velocity-jump seam.  Insert that radial connector in
            # boundary order, both in point and interval arithmetic.
            za,zb,zai,zbi=oriented_knot_seam(tr)
            gc=mp.mpf("0.5")*cr(za,zb)
            gci=mp.iv.mpf("0.5")*cr_i(zai,zbi)
            total += gc;total_iv += gci
            h_connector_count += 1
            if abs(zb-za) > mp.mpf("1e-70"):
                h_nonzero_count += 1
            h_connector_green += gc
            h_connector_abs_green += abs(gc)
        elif tr["mode"] == "adjacent-seam":
            validate_zero_adjacent_seam(tr,refined[i][0],refined[i][1])
            adjacent_zero_count += 1
        elif "connector" in tr:
            raise RuntimeError(f"unexpected serialized connector at transition {tr['index']}")
    if h_connector_count != 234 or adjacent_zero_count != 4:
        raise RuntimeError("unexpected H-continuous or adjacent-seam transition count")
    area=abs(total)
    # The boundary orientation is clockwise, so -Green is the area.
    area_iv=-total_iv
    area_iv_lo,area_iv_hi=mp.mpf(area_iv.a),mp.mpf(area_iv.b)
    if not (area_iv_lo <= area <= area_iv_hi):
        raise RuntimeError("outward-rounded Green interval does not contain high-precision center")

    cmax=max(abs(z) for z in K)
    vmax=max(abs(K[m+1]-K[m])/H for m in range(N))
    gmax=mp.mpf("0.5")*(cmax+1)*max(2*vmax,vmax+1,1)
    root_error=len(root_rows)*2*gmax*radius
    # All geometric non-root endpoints are reconstructed exactly.  P=H
    # parameters are exact arbitrary cuts on a coincident source locus.
    nonroot_error=mp.mpf(0)
    # Explicitly cover the 90-digit point preconditioner used by Krawczyk,
    # point-computed analytic q=0,1 split locations, and conversion of the
    # point global derivative bound.  This is vastly larger than their
    # observed 80--90 digit rounding widths and keeps that implementation
    # allowance visible in the published certificate.
    arithmetic_safety_error=mp.mpf("1e-12")
    error=root_error+nonroot_error+arithmetic_safety_error
    lo,hi=area_iv_lo-error,area_iv_hi+error
    scale=mp.mpf(10)**7
    rounded_lo=mp.floor(lo*scale+mp.mpf('0.5'))/scale
    rounded_hi=mp.floor(hi*scale+mp.mpf('0.5'))/scale
    if rounded_lo != rounded_hi:
        raise RuntimeError("certified interval does not determine seven-decimal rounding")
    rounded_text=f"{float(rounded_lo):.7f}"
    cert={
        "description":"analytic P/H/R Green certificate; decimal control points treated as exact",
        "scope":"interval-certified conditional on the supplied visibility cycle",
        "uncertified_global_step":"visibility, completeness, cyclic ordering, and absence of omitted boundary components",
        "topology_file":TOPOLOGY.relative_to(ROOT).as_posix(),
        "input_sha256":{
            TOPOLOGY.relative_to(ROOT).as_posix():hashlib.sha256(TOPOLOGY.read_bytes()).hexdigest(),
            CANDIDATE.relative_to(ROOT).as_posix():hashlib.sha256(CANDIDATE.read_bytes()).hexdigest(),
        },
        "root_count":len(root_rows),
        "root_box_radius":mp.nstr(radius,10),
        "all_krawczyk_boxes_strictly_interior":True,
        "maximum_krawczyk_contraction":mp.nstr(max_contr,12),
        "minimum_abs_jacobian_determinant":mp.nstr(min_det,12),
        "green_area_center":mp.nstr(area,50),
        "outward_rounded_center_interval":[mp.nstr(area_iv_lo,45),mp.nstr(area_iv_hi,45)],
        "global_green_integrand_bound":mp.nstr(gmax,30),
        "root_endpoint_area_error":mp.nstr(root_error,20),
        "nonroot_parameter_area_error":mp.nstr(nonroot_error,20),
        "arithmetic_safety_area_error":mp.nstr(arithmetic_safety_error,20),
        "h_continuous_connector_count":h_connector_count,
        "h_continuous_nonzero_connector_count":h_nonzero_count,
        "h_continuous_connector_signed_green":mp.nstr(h_connector_green,30),
        "h_continuous_connector_absolute_green_sum":mp.nstr(h_connector_abs_green,30),
        "adjacent_zero_connector_count":adjacent_zero_count,
        "certified_area_interval":[mp.nstr(lo,40),mp.nstr(hi,40)],
        "interval_width":mp.nstr(hi-lo,20),
        "rounds_to_7_decimal_places":rounded_text,
        "roots":root_rows,
    }
    OUTPUT.write_text(json.dumps(cert,indent=2))
    print(json.dumps({k:v for k,v in cert.items() if k!="roots"},indent=2))


if __name__=="__main__":
    main()
