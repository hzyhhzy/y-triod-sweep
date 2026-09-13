"""Explore non-monotone orientation timing for the four-sector Y motion.

The committed construction ties centre-path progress to the orientation angle.
Here the 97 half-sector orientation fractions are variables.  Reflection makes
one 30-degree sector, four rotated copies close a 120-degree geometric Y loop,
and three repetitions give a literal full turn.  Fractions are not constrained
to be monotone, so cross-like orientation backtracking is allowed.
"""

from __future__ import annotations

import argparse
import json
import math
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import torch

from optimize_local import (
    DEFAULT_BOUNDARY,
    DEFAULT_CANDIDATE,
    PrimitiveArc,
    cross,
    decode_controls,
    expand_torch,
    expanded_orientation_times,
    preprocess,
)


@dataclass(frozen=True)
class LocalArc:
    branch: str
    piece: int
    start: float
    stop: float
    coefficient: float = 1.0


def localise(arc: PrimitiveArc, baseline_times: np.ndarray) -> LocalArc:
    if arc.branch == "R":
        return LocalArc(arc.branch, arc.piece, arc.start, arc.stop, arc.coefficient)
    return LocalArc(
        arc.branch,
        arc.piece,
        (arc.start - baseline_times[arc.piece])
        / (baseline_times[arc.piece + 1] - baseline_times[arc.piece]),
        (arc.stop - baseline_times[arc.piece])
        / (baseline_times[arc.piece + 1] - baseline_times[arc.piece]),
        arc.coefficient,
    )


class VariableTimingGreen:
    def __init__(self, base: np.ndarray, primitive, radial, ordered, baseline_times: np.ndarray):
        self.n = 2304
        self.h = 2 * math.pi / self.n
        controls = torch.tensor(np.r_[base[0, 0], base[1:96].ravel(), base[96, 0]])
        self.knots = expand_torch(decode_controls(controls)).detach()
        self.primitive = [localise(a, baseline_times) for a in primitive]
        self.radial = [localise(a, baseline_times) for a in radial]
        self.ordered = [localise(a, baseline_times) for a in ordered]

    def times(self, interior: torch.Tensor):
        g = torch.cat((interior.new_zeros(1), interior, interior.new_tensor([0.5])))
        sector = torch.cat((g, 1.0 - torch.flip(g[:-1], dims=(0,))))
        core = sector[:-1]
        parts = [(r + core) * (math.pi / 6) for r in range(12)]
        return torch.cat((*parts, interior.new_tensor([2 * math.pi])))

    def _segment(self, piece: int, times: torch.Tensor):
        t0, t1 = times[piece], times[piece + 1]
        a = self.knots[piece]
        v = (self.knots[piece + 1] - a) / (t1 - t0)
        return t0, t1, a, v

    def _primitive(self, branch: str, piece: int, lam: float, times: torch.Tensor):
        t0, t1, a, v = self._segment(piece, times)
        t = t0 + lam * (t1 - t0)
        tau = t - t0
        u = torch.stack((torch.cos(t), torch.sin(t)))
        av = cross(a, v)
        if branch == "C":
            return 0.5 * av * tau
        q = cross(v, u)
        dot = (v * u).sum()
        trig = a[0] * torch.sin(t) - a[1] * torch.cos(t)
        if branch == "P":
            return 0.5 * (av * tau + trig + tau * q + 2 * dot + tau)
        ax, ay, vx, vy = a[0], a[1], v[0], v[1]
        i1 = (
            0.5 * av * t
            - 0.25 * (vx * ay + vy * ax) * torch.sin(2 * t)
            - 0.25 * (vx * ax - vy * ay) * torch.cos(2 * t)
        )
        iq2 = (
            0.5 * (vx * vx + vy * vy) * t
            + 0.25 * (vy * vy - vx * vx) * torch.sin(2 * t)
            + 0.5 * vx * vy * torch.cos(2 * t)
        )
        return i1 + 0.5 * tau * q * q - 0.5 * iq2

    def _seam(self, piece: int, times: torch.Tensor):
        t = times[piece + 1]
        c = self.knots[piece + 1]
        u = torch.stack((torch.cos(t), torch.sin(t)))
        _tl0, _tl1, _al, vl = self._segment(piece, times)
        right = (piece + 1) % self.n
        _tr0, _tr1, _ar, vr = self._segment(right, times)
        return (
            c + torch.clamp(cross(vl, u), 0.0, 1.0) * u,
            c + torch.clamp(cross(vr, u), 0.0, 1.0) * u,
        )

    def _curve(self, arc: LocalArc, at_stop: bool, times: torch.Tensor):
        lam = arc.stop if at_stop else arc.start
        if arc.branch == "R":
            z0, z1 = self._seam(arc.piece, times)
            return z0 + lam * (z1 - z0)
        t0, t1, a, v = self._segment(arc.piece, times)
        t = t0 + lam * (t1 - t0)
        c = a + v * (t - t0)
        u = torch.stack((torch.cos(t), torch.sin(t)))
        if arc.branch == "P":
            return c + u
        return c + torch.clamp(cross(v, u), 0.0, 1.0) * u

    def __call__(self, interior: torch.Tensor):
        times = self.times(interior)
        total = interior.new_zeros(())
        for arc in self.primitive:
            total = total + arc.coefficient * (
                self._primitive(arc.branch, arc.piece, arc.stop, times)
                - self._primitive(arc.branch, arc.piece, arc.start, times)
            )
        for arc in self.radial:
            z0, z1 = self._seam(arc.piece, times)
            total = total + 0.5 * cross(z0, z1) * (arc.stop - arc.start)
        for i, arc in enumerate(self.ordered):
            nxt = self.ordered[(i + 1) % len(self.ordered)]
            total = total + 0.5 * cross(
                self._curve(arc, True, times), self._curve(nxt, False, times)
            )
        return -total


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidate", type=Path, default=DEFAULT_CANDIDATE)
    parser.add_argument("--boundary", type=Path, default=DEFAULT_BOUNDARY)
    parser.add_argument("--trust-radius", type=float, default=0.0)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    torch.set_default_dtype(torch.float64)
    raw = json.loads(args.candidate.read_text())
    base, primitive, radial, ordered = preprocess(args.candidate, args.boundary)
    baseline_times = expanded_orientation_times(raw, 2304)
    model = VariableTimingGreen(base, primitive, radial, ordered, baseline_times)
    if "sector_orientation_fractions_half" in raw:
        half = np.asarray(raw["sector_orientation_fractions_half"], dtype=float)
    else:
        half = np.arange(97, dtype=float) / 192.0
    x = torch.tensor(half[1:-1], requires_grad=True)
    value = model(x)
    value.backward()
    gradient = x.grad.detach()
    print(f"fixed_topology_area={value.item():.16f}")
    print(f"timing_gradient_l2={torch.linalg.vector_norm(gradient).item():.16g}")
    print(f"timing_gradient_linf={torch.max(torch.abs(gradient)).item():.16g}")
    top = torch.topk(torch.abs(gradient), 12)
    for magnitude, index in zip(top.values.tolist(), top.indices.tolist()):
        print(f"  half knot {index + 1:2d}: grad={gradient[index].item():+.16g}")
    if args.trust_radius <= 0:
        return
    trial = x.detach() - args.trust_radius * gradient / torch.linalg.vector_norm(gradient)
    trial_value = model(trial).item()
    full_half = np.r_[0.0, trial.numpy(), 0.5]
    differences = np.diff(full_half)
    print(f"trial_area={trial_value:.16f}")
    print(f"model_improvement={value.item() - trial_value:.16g}")
    print(f"minimum_half_fraction_step={differences.min():.16g}")
    print(f"backtracking_intervals={int(np.count_nonzero(differences < 0))}")
    if args.output:
        raw["sector_orientation_fractions_half"] = full_half.tolist()
        raw["timing_optimization"] = {
            "fixed_topology_baseline": value.item(),
            "fixed_topology_trial": trial_value,
            "trust_radius_l2": args.trust_radius,
            "minimum_half_fraction_step": float(differences.min()),
            "backtracking_intervals": int(np.count_nonzero(differences < 0)),
        }
        args.output.write_text(json.dumps(raw, indent=2) + "\n", encoding="utf-8")
        print(args.output)


if __name__ == "__main__":
    main()
