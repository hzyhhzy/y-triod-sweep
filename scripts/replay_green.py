"""Replay the analytic P/H/R Green sum from the stored topology.

The topology JSON is used only for the cyclic source labels and initial
guesses.  Its rounded endpoint coordinates are not treated as geometry:

* every genuine source intersection is polished at high precision;
* knot and P=H parameters are reconstructed from their exact definitions;
* every R-knot coordinate is snapped analytically to the exact endpoint 0/1;
* the tiny radial seams at H-continuous velocity jumps are inserted; and
* the four adjacent P/H seams are checked to be identically zero.

As in ``verify_interval.py``, decimal candidate coordinates are treated as
exact input data.  This script is a high-precision replay, not an interval
proof; use ``verify_interval.py`` for the rigorous enclosure.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path

import mpmath as mp


ROOT = Path(__file__).resolve().parents[1]
CANDIDATE = ROOT / "data" / "candidate_m96.json"
DEFAULT_BOUNDARY = ROOT / "data" / "boundary_cycle_n18432.json"


def cross(a, b):
    return a.real * b.imag - a.imag * b.real


def dot(a, b):
    return a.real * b.real + a.imag * b.imag


def load_knots():
    """Load the exact decimal controls and expand the stored symmetry."""
    raw = json.loads(CANDIDATE.read_text(), parse_float=str)
    b = [mp.mpc(mp.mpf(x), mp.mpf(y)) for x, y in raw["control_points_re_im"]]
    wedge = b + [-mp.j * mp.conj(b[96 - k]) for k in range(1, 97)]
    out = []
    for r in range(12):
        out.extend(((-mp.j) ** r) * z for z in wedge[:-1])
    out.append(out[0])
    return out


def clamp01(x):
    return min(mp.mpf(1), max(mp.mpf(0), x))


def roots_in(lo, hi, v, level):
    r = abs(v)
    if r == 0 or level > r:
        return []
    beta = mp.arg(v)
    alpha = mp.asin(level / r)
    twopi = 2 * mp.pi
    ans = []
    for base in (beta + alpha, beta + mp.pi - alpha):
        k0 = int(mp.floor((lo - base) / twopi)) - 1
        for k in range(k0, k0 + 5):
            x = base + k * twopi
            if lo < x < hi:
                ans.append(x)
    return sorted(set(ans))


@dataclass(frozen=True)
class ReplayResult:
    signed_green: mp.mpf
    area: mp.mpf
    root_count: int
    r_knot_count: int
    h_connector_count: int
    h_nonzero_connector_count: int
    h_connector_signed_green: mp.mpf
    adjacent_zero_connector_count: int
    maximum_root_residual: mp.mpf


def replay(cert_path: Path, dps: int) -> ReplayResult:
    if dps < 50:
        raise ValueError("--dps must be at least 50 for reliable root polishing")
    mp.mp.dps = dps
    knots = load_knots()
    n = len(knots) - 1
    h = 2 * mp.pi / n
    exact_tol = mp.power(10, -min(70, dps - 15))
    root_tol = mp.power(10, -(dps - 12))

    def seg(m):
        a = m * h
        c = knots[m]
        v = (knots[m + 1] - c) / h
        return a, c, v

    def seam(m):
        t = (m + 1) * h
        c = knots[m + 1]
        u = mp.e ** (mp.j * t)
        vl = seg(m)[2]
        vr = seg((m + 1) % n)[2]
        return (
            c + clamp01(cross(vl, u)) * u,
            c + clamp01(cross(vr, u)) * u,
        )

    def clamp_branch(kind, m, x):
        if kind != "E":
            return kind
        _, _, v = seg(m)
        q = cross(v, mp.e ** (mp.j * x))
        if q <= 0:
            return "C"
        if q >= 1:
            return "P"
        return "E"

    def curve(kind, m, x, branch=None):
        if kind == "R":
            z0, z1 = seam(m)
            return z0 + x * (z1 - z0)
        t0, a, v = seg(m)
        c = a + v * (x - t0)
        u = mp.e ** (mp.j * x)
        use = branch or clamp_branch(kind, m, x)
        if use == "P":
            return c + u
        if use == "C":
            return c
        return c + cross(v, u) * u

    def f_c(m, t):
        t0, a, v = seg(m)
        return mp.mpf("0.5") * cross(a, v) * (t - t0)

    def f_p(m, t):
        t0, a, v = seg(m)
        tau = t - t0
        u = mp.e ** (mp.j * t)
        q = cross(v, u)
        d = dot(v, u)
        trig = a.real * mp.sin(t) - a.imag * mp.cos(t)
        return mp.mpf("0.5") * (
            cross(a, v) * tau + trig + tau * q + 2 * d + tau
        )

    def f_e(m, t):
        t0, a, v = seg(m)
        tau = t - t0
        u = mp.e ** (mp.j * t)
        q = cross(v, u)
        ax, ay, vx, vy = a.real, a.imag, v.real, v.imag
        i1 = (
            mp.mpf("0.5") * cross(a, v) * t
            - mp.mpf("0.25") * (vx * ay + vy * ax) * mp.sin(2 * t)
            - mp.mpf("0.25") * (vx * ax - vy * ay) * mp.cos(2 * t)
        )
        iq2 = (
            mp.mpf("0.5") * abs(v) ** 2 * t
            + mp.mpf("0.25") * (vy**2 - vx**2) * mp.sin(2 * t)
            + mp.mpf("0.5") * vx * vy * mp.cos(2 * t)
        )
        return i1 + mp.mpf("0.5") * tau * q * q - mp.mpf("0.5") * iq2

    def green(kind, m, x0, x1):
        if kind == "R":
            z0, z1 = seam(m)
            return mp.mpf("0.5") * cross(z0, z1) * (x1 - x0)
        if kind == "P":
            return f_p(m, x1) - f_p(m, x0)
        sign = mp.mpf(1)
        if x1 < x0:
            x0, x1, sign = x1, x0, -sign
        _, _, v = seg(m)
        cuts = (
            [x0]
            + roots_in(x0, x1, v, mp.mpf(0))
            + roots_in(x0, x1, v, mp.mpf(1))
            + [x1]
        )
        cuts = sorted(set(cuts))
        ans = mp.mpf(0)
        for a, b in zip(cuts, cuts[1:]):
            q = cross(v, mp.e ** (mp.j * ((a + b) / 2)))
            primitive = f_c if q <= 0 else f_p if q >= 1 else f_e
            ans += primitive(m, b) - primitive(m, a)
        return sign * ans

    def polish(tr):
        ka, kb = tr["kind_a"], tr["kind_b"]
        ma, mb = int(tr["piece_a"]), int(tr["piece_b"])
        xa0 = mp.mpf(str(tr["parameter_a"]))
        xb0 = mp.mpf(str(tr["parameter_b"]))
        ba = clamp_branch(ka, ma, xa0)
        bb = clamp_branch(kb, mb, xb0)

        def equations(x, y):
            z = curve(ka, ma, x, ba) - curve(kb, mb, y, bb)
            return z.real, z.imag

        xa, xb = mp.findroot(
            equations, (xa0, xb0), tol=root_tol, maxsteps=100
        )
        residual = abs(curve(ka, ma, xa, ba) - curve(kb, mb, xb, bb))
        return xa, xb, residual

    def shared_knot_parameters(tr):
        ma, mb = int(tr["piece_a"]), int(tr["piece_b"])
        if (ma + 1) % n == mb:
            return (ma + 1) * h, mb * h
        if (mb + 1) % n == ma:
            return ma * h, (mb + 1) * h
        raise RuntimeError(f"transition {tr['index']} is not between adjacent pieces")

    def curve_parameter_at_seam(piece, seam_piece):
        if piece == seam_piece:
            return (seam_piece + 1) * h
        if piece == (seam_piece + 1) % n:
            return piece * h
        raise RuntimeError("curve is not incident to the requested seam")

    def exact_r_knot_parameters(tr):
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

        tc = curve_parameter_at_seam(cpiece, rpiece)
        z = curve(ckind, cpiece, tc)
        z0, z1 = seam(rpiece)
        if abs(z1 - z0) < exact_tol:
            raise RuntimeError(f"transition {tr['index']} uses a degenerate R seam")

        if ckind == "E":
            lam = mp.mpf(0) if cpiece == rpiece else mp.mpf(1)
        else:
            left_t = (rpiece + 1) * h
            right_piece = (rpiece + 1) % n
            right_t = right_piece * h
            endpoints = []
            if clamp_branch("E", rpiece, left_t) == "P":
                endpoints.append(mp.mpf(0))
            if clamp_branch("E", right_piece, right_t) == "P":
                endpoints.append(mp.mpf(1))
            if len(endpoints) != 1:
                raise RuntimeError(
                    f"transition {tr['index']} P source has no unique R endpoint"
                )
            lam = endpoints[0]

        target = z0 if lam == 0 else z1
        if abs(z - target) > exact_tol:
            raise RuntimeError(f"transition {tr['index']} is not an exact R endpoint")
        raw = mp.mpf(str(tr[f"parameter_{rside}"]))
        if abs(raw - lam) > mp.mpf("2e-11"):
            raise RuntimeError(
                f"transition {tr['index']} serialized R endpoint is inconsistent"
            )
        return (lam, tc) if rside == "a" else (tc, lam)

    def exact_nonroot_parameters(tr):
        mode = tr["mode"]
        ka, kb = tr["kind_a"], tr["kind_b"]
        ma, mb = int(tr["piece_a"]), int(tr["piece_b"])
        if mode in {"P-knot", "H-continuous", "adjacent-seam"}:
            return shared_knot_parameters(tr)
        if mode == "R-knot":
            return exact_r_knot_parameters(tr)
        if mode == "P=H":
            if ma != mb or {ka, kb} != {"P", "E"}:
                raise RuntimeError(f"transition {tr['index']} has invalid P=H sources")
            xa = mp.mpf(str(tr["parameter_a"]))
            xb = mp.mpf(str(tr["parameter_b"]))
            if xa != xb:
                raise RuntimeError(
                    f"transition {tr['index']} serializes unequal P=H parameters"
                )
            _, _, v = seg(ma)
            if cross(v, mp.e ** (mp.j * xa)) < 1:
                raise RuntimeError(f"transition {tr['index']} is outside the P=H locus")
            return xa, xa
        raise RuntimeError(f"unsupported non-root transition mode: {mode}")

    def oriented_knot_seam(tr):
        ma, mb = int(tr["piece_a"]), int(tr["piece_b"])
        if (ma + 1) % n == mb:
            z0, z1 = seam(ma)
            return z0, z1
        if (mb + 1) % n == ma:
            z0, z1 = seam(mb)
            return z1, z0
        raise RuntimeError(f"transition {tr['index']} is not between adjacent pieces")

    def validate_zero_adjacent_seam(tr, xa, xb):
        ka, kb = tr["kind_a"], tr["kind_b"]
        ma, mb = int(tr["piece_a"]), int(tr["piece_b"])
        if {ka, kb} != {"P", "E"}:
            raise RuntimeError(
                f"transition {tr['index']} has invalid adjacent-seam kinds"
            )
        em = ma if ka == "E" else mb
        et = xa if ka == "E" else xb
        if clamp_branch("E", em, et) != "P":
            raise RuntimeError(
                f"transition {tr['index']} E source is not clamped to P"
            )
        if abs(curve(ka, ma, xa) - curve(kb, mb, xb)) > exact_tol:
            raise RuntimeError(
                f"transition {tr['index']} has a nonzero exact adjacent seam"
            )

    cert = json.loads(cert_path.read_text(), parse_float=str)
    transitions = cert["transitions"]
    if len(transitions) != int(cert["source_arcs"]):
        raise RuntimeError("transition count does not equal source_arcs")

    refined = []
    root_count = 0
    r_knot_count = 0
    maximum_root_residual = mp.mpf(0)
    for i, tr in enumerate(transitions):
        if int(tr["index"]) != i:
            raise RuntimeError("transition indices are not contiguous")
        if tr["mode"] == "root":
            xa, xb, residual = polish(tr)
            root_count += 1
            maximum_root_residual = max(maximum_root_residual, residual)
        else:
            xa, xb = exact_nonroot_parameters(tr)
            if tr["mode"] == "R-knot":
                r_knot_count += 1
        refined.append((xa, xb))

    total = mp.mpf(0)
    h_connector_count = 0
    h_nonzero_connector_count = 0
    h_connector_signed_green = mp.mpf(0)
    adjacent_zero_connector_count = 0
    for i, tr in enumerate(transitions):
        x0 = refined[i - 1][1]
        x1 = refined[i][0]
        total += green(tr["kind_a"], int(tr["piece_a"]), x0, x1)
        if tr["mode"] == "H-continuous":
            za, zb = oriented_knot_seam(tr)
            connector = mp.mpf("0.5") * cross(za, zb)
            total += connector
            h_connector_signed_green += connector
            h_connector_count += 1
            if abs(zb - za) > exact_tol:
                h_nonzero_connector_count += 1
        elif tr["mode"] == "adjacent-seam":
            validate_zero_adjacent_seam(tr, refined[i][0], refined[i][1])
            adjacent_zero_connector_count += 1
        elif "connector" in tr:
            raise RuntimeError(
                f"unexpected serialized connector at transition {tr['index']}"
            )

    expected = {
        "root": (root_count, 712),
        "R-knot": (r_knot_count, 312),
        "H-continuous": (h_connector_count, 234),
        "adjacent-seam": (adjacent_zero_connector_count, 4),
    }
    for label, (actual, wanted) in expected.items():
        if actual != wanted:
            raise RuntimeError(f"expected {wanted} {label} events, found {actual}")

    return ReplayResult(
        signed_green=total,
        area=abs(total),
        root_count=root_count,
        r_knot_count=r_knot_count,
        h_connector_count=h_connector_count,
        h_nonzero_connector_count=h_nonzero_connector_count,
        h_connector_signed_green=h_connector_signed_green,
        adjacent_zero_connector_count=adjacent_zero_connector_count,
        maximum_root_residual=maximum_root_residual,
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "certificate", nargs="?", type=Path, default=DEFAULT_BOUNDARY
    )
    ap.add_argument("--dps", type=int, default=90)
    args = ap.parse_args()
    result = replay(args.certificate, args.dps)
    print(f"signed_green = {mp.nstr(result.signed_green, args.dps)}")
    print(f"green_area_center = {mp.nstr(result.area, args.dps)}")
    print(f"root_count = {result.root_count}")
    print(f"r_knot_endpoint_count = {result.r_knot_count}")
    print(f"h_continuous_connector_count = {result.h_connector_count}")
    print(
        "h_continuous_nonzero_connector_count = "
        f"{result.h_nonzero_connector_count}"
    )
    print(
        "h_continuous_connector_signed_green = "
        f"{mp.nstr(result.h_connector_signed_green, 30)}"
    )
    print(
        "adjacent_zero_connector_count = "
        f"{result.adjacent_zero_connector_count}"
    )
    print(
        "maximum_root_residual = "
        f"{mp.nstr(result.maximum_root_residual, 10)}"
    )


if __name__ == "__main__":
    main()
