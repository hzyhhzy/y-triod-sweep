"""Local analytic-gradient exploration around the committed Y-triod path.

The stored visible boundary is a cycle of P/E/R analytic arcs.  At a genuine
intersection, the endpoint terms in the first variation of the Green line
integral cancel between the two incident arcs.  Consequently the derivative
with respect to centre-path controls can be evaluated while holding the
current intersection parameters fixed.  This script builds that fixed-
topology Green functional in PyTorch and exposes gradients and trust-region
trial candidates.  Every accepted candidate must still be checked by a fresh
topology extraction or polygonal sweep; the fixed-topology objective is a
local search model, not a certificate.
"""

from __future__ import annotations

import argparse
import json
import math
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import torch


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CANDIDATE = ROOT / "data" / "candidate_m96.json"
DEFAULT_BOUNDARY = ROOT / "data" / "boundary_cycle_n18432.json"


def cross_np(a: complex, b: complex) -> float:
    return float(a.real * b.imag - a.imag * b.real)


def expand_numpy(base: np.ndarray) -> np.ndarray:
    reflected = np.column_stack((-base[-2::-1, 1], -base[-2::-1, 0]))
    wedge = np.vstack((base, reflected))
    pieces = []
    for r in range(12):
        x, y = wedge[:-1, 0], wedge[:-1, 1]
        if r % 4 == 0:
            pieces.append(np.column_stack((x, y)))
        elif r % 4 == 1:
            pieces.append(np.column_stack((y, -x)))
        elif r % 4 == 2:
            pieces.append(np.column_stack((-x, -y)))
        else:
            pieces.append(np.column_stack((-y, x)))
    full = np.vstack(pieces)
    return np.vstack((full, full[0]))


def roots_in(lo: float, hi: float, v: complex, level: float) -> list[float]:
    radius = abs(v)
    if radius == 0 or level > radius:
        return []
    beta = math.atan2(v.imag, v.real)
    alpha = math.asin(level / radius)
    ans: list[float] = []
    for base in (beta + alpha, beta + math.pi - alpha):
        k0 = math.floor((lo - base) / (2 * math.pi)) - 1
        for k in range(k0, k0 + 5):
            x = base + k * 2 * math.pi
            if lo < x < hi:
                ans.append(x)
    return sorted(set(ans))


def expanded_orientation_times(candidate_raw: dict, n: int) -> np.ndarray:
    """Orientation at every centre-path knot, including nonuniform timing."""
    if "sector_orientation_fractions_half" not in candidate_raw:
        return np.linspace(0.0, 2 * math.pi, n + 1)
    half = np.asarray(candidate_raw["sector_orientation_fractions_half"], dtype=float)
    if half.shape != (97,) or abs(half[0]) > 1e-15 or abs(half[-1] - 0.5) > 1e-15:
        raise ValueError("variable timing requires 97 half-sector fractions from 0 to 1/2")
    sector = np.r_[half, 1.0 - half[-2::-1]]
    core = sector[:-1]
    times = np.r_[np.concatenate([(r + core) * (math.pi / 6) for r in range(12)]), 2 * math.pi]
    if times.shape != (n + 1,):
        raise ValueError("orientation timing and centre path have incompatible knot counts")
    return times


@dataclass(frozen=True)
class PrimitiveArc:
    branch: str
    piece: int
    start: float
    stop: float
    coefficient: float = 1.0


@dataclass(frozen=True)
class SeamConnector:
    piece: int
    coefficient: float


def preprocess(candidate: Path, boundary: Path):
    candidate_raw = json.loads(candidate.read_text())
    base = np.asarray(candidate_raw["control_points_re_im"], dtype=float)
    full = expand_numpy(base)
    n = len(full) - 1
    times = expanded_orientation_times(candidate_raw, n)
    raw = json.loads(boundary.read_text())

    primitive: list[PrimitiveArc] = []
    radial: list[PrimitiveArc] = []
    ordered: list[PrimitiveArc] = []
    for arc in raw["arcs"]:
        kind = arc["kind"]
        if kind == "R-auto":
            # These four serialized seams are exactly zero in the analytic
            # replay; their moving versions are handled by the corresponding
            # adjacent-seam checks, so they contribute no first variation.
            continue
        piece = int(arc["piece"])
        start = float(arc["parameter_start"])
        stop = float(arc["parameter_stop"])
        ordered.append(PrimitiveArc(kind, piece, start, stop))
        if kind == "R":
            radial.append(PrimitiveArc(kind, piece, start, stop))
            continue
        if kind == "P":
            primitive.append(PrimitiveArc("P", piece, start, stop))
            continue

        sign = 1.0
        lo, hi = start, stop
        if hi < lo:
            lo, hi = hi, lo
            sign = -1.0
        a = complex(*full[piece])
        b = complex(*full[piece + 1])
        dt = times[piece + 1] - times[piece]
        if abs(dt) < 1e-14:
            raise ValueError(f"orientation is stationary on master piece {piece}")
        v = (b - a) / dt
        cuts = [lo] + roots_in(lo, hi, v, 0.0) + roots_in(lo, hi, v, 1.0) + [hi]
        cuts = sorted(set(cuts))
        for left, right in zip(cuts, cuts[1:]):
            mid = 0.5 * (left + right)
            u = complex(math.cos(mid), math.sin(mid))
            q = cross_np(v, u)
            branch = "C" if q <= 0 else "P" if q >= 1 else "E"
            primitive.append(PrimitiveArc(branch, piece, left, right, sign))

    return base, primitive, radial, ordered


def decode_controls(x: torch.Tensor) -> torch.Tensor:
    if x.numel() != 192:
        raise ValueError("M96 D4 parameter vector must have 192 entries")
    rows = [torch.stack((x[0], x.new_zeros(())))]
    interior = x[1:191].reshape(95, 2)
    rows.extend(interior.unbind())
    rows.append(torch.stack((x[191], -x[191])))
    return torch.stack(rows)


def encode_controls(base: np.ndarray) -> np.ndarray:
    return np.r_[base[0, 0], base[1:96].ravel(), base[96, 0]]


def expand_torch(base: torch.Tensor) -> torch.Tensor:
    rev = torch.flip(base[:-1], dims=(0,))
    reflected = torch.stack((-rev[:, 1], -rev[:, 0]), dim=1)
    wedge = torch.cat((base, reflected), dim=0)
    core = wedge[:-1]
    pieces = []
    for r in range(12):
        x, y = core[:, 0], core[:, 1]
        if r % 4 == 0:
            pieces.append(torch.stack((x, y), dim=1))
        elif r % 4 == 1:
            pieces.append(torch.stack((y, -x), dim=1))
        elif r % 4 == 2:
            pieces.append(torch.stack((-x, -y), dim=1))
        else:
            pieces.append(torch.stack((-y, x), dim=1))
    full = torch.cat(pieces, dim=0)
    return torch.cat((full, full[:1]), dim=0)


def cross(a: torch.Tensor, b: torch.Tensor) -> torch.Tensor:
    return a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]


class FixedTopologyGreen:
    def __init__(self, primitive, radial, ordered, times: np.ndarray | None = None,
                 dtype=torch.float64):
        self.dtype = dtype
        self.primitive = primitive
        self.radial = radial
        self.ordered = ordered
        self.n = 2304
        self.h = 2 * math.pi / self.n
        self.times = np.linspace(0.0, 2 * math.pi, self.n + 1) if times is None else np.asarray(times)

    def _primitive(self, branch: str, piece: int, t: float, knots: torch.Tensor):
        t_tensor = knots.new_tensor(t)
        t0 = knots.new_tensor(self.times[piece])
        a = knots[piece]
        v = (knots[piece + 1] - a) / knots.new_tensor(self.times[piece + 1] - self.times[piece])
        tau = t_tensor - t0
        u = torch.stack((torch.cos(t_tensor), torch.sin(t_tensor)))
        av = cross(a, v)
        if branch == "C":
            return 0.5 * av * tau
        q = cross(v, u)
        dot = (v * u).sum()
        trig = a[0] * torch.sin(t_tensor) - a[1] * torch.cos(t_tensor)
        if branch == "P":
            return 0.5 * (av * tau + trig + tau * q + 2 * dot + tau)

        ax, ay = a[0], a[1]
        vx, vy = v[0], v[1]
        i1 = (
            0.5 * av * t_tensor
            - 0.25 * (vx * ay + vy * ax) * torch.sin(2 * t_tensor)
            - 0.25 * (vx * ax - vy * ay) * torch.cos(2 * t_tensor)
        )
        iq2 = (
            0.5 * (vx * vx + vy * vy) * t_tensor
            + 0.25 * (vy * vy - vx * vx) * torch.sin(2 * t_tensor)
            + 0.5 * vx * vy * torch.cos(2 * t_tensor)
        )
        return i1 + 0.5 * tau * q * q - 0.5 * iq2

    def _seam(self, piece: int, knots: torch.Tensor):
        t = knots.new_tensor(self.times[piece + 1])
        c = knots[piece + 1]
        u = torch.stack((torch.cos(t), torch.sin(t)))
        vl = (knots[piece + 1] - knots[piece]) / knots.new_tensor(
            self.times[piece + 1] - self.times[piece]
        )
        right = (piece + 1) % self.n
        vr = (knots[right + 1] - knots[right]) / knots.new_tensor(
            self.times[right + 1] - self.times[right]
        )
        ql = torch.clamp(cross(vl, u), 0.0, 1.0)
        qr = torch.clamp(cross(vr, u), 0.0, 1.0)
        return c + ql * u, c + qr * u

    def _curve(self, kind: str, piece: int, parameter: float, knots: torch.Tensor):
        if kind == "R":
            z0, z1 = self._seam(piece, knots)
            lam = knots.new_tensor(parameter)
            return z0 + lam * (z1 - z0)
        t = knots.new_tensor(parameter)
        t0 = knots.new_tensor(self.times[piece])
        c0 = knots[piece]
        v = (knots[piece + 1] - c0) / knots.new_tensor(
            self.times[piece + 1] - self.times[piece]
        )
        c = c0 + v * (t - t0)
        u = torch.stack((torch.cos(t), torch.sin(t)))
        if kind == "P":
            return c + u
        return c + torch.clamp(cross(v, u), 0.0, 1.0) * u

    def __call__(self, x: torch.Tensor) -> torch.Tensor:
        knots = expand_torch(decode_controls(x))
        total = x.new_zeros(())
        for arc in self.primitive:
            total = total + arc.coefficient * (
                self._primitive(arc.branch, arc.piece, arc.stop, knots)
                - self._primitive(arc.branch, arc.piece, arc.start, knots)
            )
        for arc in self.radial:
            z0, z1 = self._seam(arc.piece, knots)
            total = total + 0.5 * cross(z0, z1) * (arc.stop - arc.start)
        # Close the fixed-parameter arc chain explicitly.  At the baseline,
        # these are the genuine H-knot seams or zero-length intersection
        # connectors.  Under a control perturbation they supply exactly the
        # first-order endpoint term that would otherwise be lost by freezing
        # the moving intersection parameters.
        for i, arc in enumerate(self.ordered):
            nxt = self.ordered[(i + 1) % len(self.ordered)]
            z0 = self._curve(arc.branch, arc.piece, arc.stop, knots)
            z1 = self._curve(nxt.branch, nxt.piece, nxt.start, knots)
            total = total + 0.5 * cross(z0, z1)
        return -total


def write_candidate(path: Path, base: np.ndarray, source: Path, diagnostics: dict) -> None:
    raw = json.loads(source.read_text())
    raw["description"] = "Local fixed-topology analytic-gradient trial; requires independent topology validation"
    raw["control_points_re_im"] = base.tolist()
    raw["local_optimization"] = diagnostics
    path.write_text(json.dumps(raw, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidate", type=Path, default=DEFAULT_CANDIDATE)
    parser.add_argument("--boundary", type=Path, default=DEFAULT_BOUNDARY)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--trust-radius", type=float, default=0.0)
    parser.add_argument("--iterations", type=int, default=40)
    parser.add_argument("--method", choices=("gradient", "lbfgs"), default="gradient")
    args = parser.parse_args()

    torch.set_default_dtype(torch.float64)
    base, primitive, radial, ordered = preprocess(args.candidate, args.boundary)
    candidate_raw = json.loads(args.candidate.read_text())
    model = FixedTopologyGreen(
        primitive, radial, ordered,
        times=expanded_orientation_times(candidate_raw, 2304),
    )
    x0_np = encode_controls(base)
    x = torch.tensor(x0_np, requires_grad=True)
    value = model(x)
    value.backward()
    gradient = x.grad.detach().clone()
    print(f"fixed_topology_area={value.item():.16f}")
    print(f"gradient_l2={torch.linalg.vector_norm(gradient).item():.16g}")
    print(f"gradient_linf={torch.max(torch.abs(gradient)).item():.16g}")
    top = torch.topk(torch.abs(gradient), 12)
    print("largest_gradient_coordinates=")
    for magnitude, index in zip(top.values.tolist(), top.indices.tolist()):
        print(f"  {index:3d}: grad={gradient[index].item():+.16g}")

    if args.trust_radius <= 0:
        return

    if args.method == "gradient":
        trial = (
            x.detach()
            - args.trust_radius * gradient / torch.linalg.vector_norm(gradient)
        )
    else:
        # Optimise the local model inside an L2 ball around the committed path.
        y = torch.zeros_like(x, requires_grad=True)
        optimizer = torch.optim.LBFGS(
            [y], max_iter=args.iterations, tolerance_grad=1e-13,
            tolerance_change=1e-16, line_search_fn="strong_wolfe"
        )

        def projected():
            norm = torch.linalg.vector_norm(y)
            factor = torch.clamp(args.trust_radius / torch.clamp(norm, min=1e-300), max=1.0)
            return x.detach() + factor * y

        def closure():
            optimizer.zero_grad()
            loss = model(projected())
            loss.backward()
            return loss

        optimizer.step(closure)
        trial = projected().detach()
    displacement = trial - x.detach()
    trial_value = model(trial).item()
    print(f"trial_area={trial_value:.16f}")
    print(f"model_improvement={value.item() - trial_value:.16g}")
    print(f"displacement_l2={torch.linalg.vector_norm(displacement).item():.16g}")
    print(f"displacement_linf={torch.max(torch.abs(displacement)).item():.16g}")
    if args.output:
        diagnostics = {
            "fixed_topology_baseline": value.item(),
            "fixed_topology_trial": trial_value,
            "trust_radius_l2": args.trust_radius,
            "displacement_l2": torch.linalg.vector_norm(displacement).item(),
            "displacement_linf": torch.max(torch.abs(displacement)).item(),
        }
        write_candidate(args.output, decode_controls(trial).numpy(), args.candidate, diagnostics)
        print(args.output)


if __name__ == "__main__":
    main()
