# Rotating regular stars in small areas · [中文](README.zh-CN.md)

How little area can a rigid star sweep as it turns through 360°? The star has $n$ equally spaced arms of length 1. Its centre can translate, and a marked arm can pause or turn back. We count each covered point once.

**More than 99% of this project was completed by GPT-5.6-Sol, with a total working time of approximately 24 hours.**

[Open the bilingual player](https://hzyhhzy.github.io/regular-star-sweeps/regular-star-sweeps.html) · [Proofs and certificates](regular-stars/research/README.md) · [Reproduce the results](regular-stars/README.md) · [Result data](regular-stars/current-constructions.json)

## Bounds for three to eight rays

Let $A_n$ be the infimum of swept area over continuous motions whose lifted angle increases by a net $2\pi$. The lower bounds allow arbitrary continuous centre paths, including open paths. Each upper bound comes from a specific motion that returns the centre to its starting point. The exact minima and their attainment remain open here.

| Rays | Lower bound ≤ $A_n$ | $A_n$ < strict upper bound | Motion in the player | Input |
|---:|---:|---:|---|---|
| 3 | $2\pi/9$ | **1.7639916** | Reversals | [b3](regular-stars/research/proofs/b3.json) |
| 4 | $6/5$ | **2.0084920** | Slides and tiny reversals | [wfold2](regular-stars/research/proofs/wfold2.json) · [recursion](regular-stars/research/dyadic-proof.md) |
| 5 | 1.2657342 | **2.2053341** | Reversals | [a5](regular-stars/research/proofs/a5.json) |
| 6 | 1.3213257 | **2.3144530** | Reversals | [a6](regular-stars/research/proofs/a6.json) |
| 7 | 1.3144299 | **2.4237993** | Strictly increasing angle | [a7](regular-stars/research/proofs/a7.json) |
| 8 | 1.3624414 | **2.4960788** | Reversals | [a8](regular-stars/research/proofs/a8.json) |

[![Six swept regions with an orange star at one pose. Pink strokes mark selected protruding tips of the cross.](regular-stars/figures/current-overview.png)](https://hzyhhzy.github.io/regular-star-sweeps/regular-star-sweeps.html)

Blue shows a covering polygon. For the cross, **pink marks sampled tips outside the blue polygon**, drawn wider so they remain visible. Orange shows one pose. The grey curve tracks the centre, or the midline of the slides for the cross. Each panel is scaled to fit.

### Why the cross is different

The cross can shuttle along one bar while the perpendicular bar sweeps a narrow rectangle. A finite recursive motion arranges for the projecting tips to overlap heavily. At the initial pose each end sticks out by about 0.06993. Over the entire motion the extra area is at most $2.436\times10^{-8}$.

- The [specified finite path](regular-stars/research/cross-existence.md) gives **area ≤ 2.00849199531390754066005**. With each full bar scaled to length 1, the area is **< 0.502123**.
- The [approximation argument](regular-stars/research/relax.md) gives $A_4\le 2.00849197095833379836005$. This number is the area of the common polygon. The polygon alone cannot even hold a horizontal and vertical cross.
- A [separate strictly increasing motion](regular-stars/research/proofs/mono0.json) gives area **< 2.0465542**. Whether unrestricted motion can beat 2 remains open.

The player starts with one centre loop. It gains $360^\circ/n$ and repeats $n$ times for a full turn over the same set. Switch off **One centre loop** to follow the marked arm through 360°. For the cross, choose **Left tip** or **Right tip** to inspect consecutive slides. The global timeline skips many intermediate moves.

## What happens as the ray count grows?

For every $n\ge 3$, the [general bounds](regular-stars/research/asymptotics.md) give

$$
\max\left\lbrace\frac{2\pi}{9},\,\pi-\frac{207}{n}\right\rbrace
\le A_n\le\pi\left(1-\frac{n}{(n+2)^2}\right).
$$

Thus $A_n\to\pi$ and $\pi-A_n=\Theta(1/n)$. After aligning initial centres, near-minimal sweeps converge to the closed unit disk in Hausdorff distance and in area of symmetric difference. The [circular centre family](regular-stars/research/circle-family.md) improves the asymptotic construction to $\pi-2\pi/n+O(n^{-2})$. The sharp leading constant over all motions is unknown here.

The [lower-bound proofs](regular-stars/research/radial-bounds.md) use restrictions on points missed throughout a turn. The [Kakeya note](regular-stars/research/kakeya.md) extracts short segments in an interval of directions from the protrusions of the cross. Neither the construction nor the [spike analysis](star-spike-structure/OPTIMAL_LIMIT.md) settles whether a minimizer needs infinitely many spikes.

## Reproduce and explore

From the repository root, use Python 3.11+ for the certificate calculations and Node.js 20+ for the trajectory sampler.

```sh
python regular-stars/research/verify_all.py
node regular-stars/research/sample.mjs 4 240 --full > cross.csv
```

The verification uses the Python standard library. It checks integer and rational calculations for continuous intervals. The geometric arguments are supplied as [written proofs](regular-stars/research/README.md). Frame samples and floating-point searches serve separate purposes.

The [standalone HTML](regular-stars/rotation-player.html) also includes a **filled equilateral triangle** (area ≈ 2.52749) and a **filled square** (≈ 2.86634), each of circumradius 1. These are [numerical estimates](multi-shape-envelope-search/README.md). See the [module guide](regular-stars/README.md) for search, rendering, video and archive instructions.

The repository began with the [analytic three-ray calculation](docs/TECHNICAL.md). Its earlier conditional result, the [September snapshot](https://github.com/hzyhhzy/y-triod-sweep/tree/23a2d6e39f0726a77c2d2a93e7021d6b1735dfcc) and the [earlier convergence proof](star-spike-structure/LARGE_N_LIMIT.md) remain available.

[MIT License](LICENSE)
