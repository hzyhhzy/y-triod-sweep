# Joint centre–orientation search: regular stars and filled polygons

Research checkpoint, 2026-09-08; repository integration, 2026-09-13.
**Numerical candidates, not global minima or certified area bounds.**

The five-ray row in the original joint-search tables below is now the
monotone control, not the current headline. The subsequent spiky representative
has area approximately 2.2053945; see
[the spike follow-up](../star-spike-structure/OPTIMAL_LIMIT.md) and
[the current six-shape index](../regular-stars/current-constructions.json).

本轮优化了 3、5、6 射线与实心正三角形、正方形。射线长度均为 1；实心多边形外接圆半径均为 1。允许角度回转，没有强制单调。三个射线候选的估计下降都超过 0.0001；两个实心多边形只得到小改进。新候选随后已加入工作区的本地预览页，两个 GitHub 仓库未改动。

## Current interactive player

[Open the single-file player](../regular-stars/rotation-player.html). It contains
the updated four ray counts and two filled polygons. Each ray count also has
its former public motion under **Published / 公开旧版**; five rays additionally
has its earlier local monotone control. There are 11 selectable versions.

The player keeps the path-progress slider, pose-preserving one-loop/full-turn switch, seven-decimal lifted angle, 1024x cursor-centred wheel zoom and drag pan. Filled polygons are drawn with actual filled interiors and a marked material edge, not as radial stars. The centre-path cache is keyed by the complete dataset, so switching between a 3-ray star and a triangle (or between old/new versions) cannot reuse the wrong path. New and old ray versions share a view frame for easier comparison.

```powershell
python build_player.py
node test_player.mjs
```

The repository-adapted builder updates the DATA inside the current player and
its build report. The archived legacy player is an input, never an output.
It uses q=128 fold-aware display outlines with simplification, curve-chord and
rounding guards. The displayed outline is slightly larger than the estimated
sweep, not an exact-area representation or certificate. Inclusion checks cover
**12,791,520 arm-point samples and 17,472 complete filled-polygon poses**,
including all PL joints and intermediate times; see [player_build.json](player_build.json).

[player_test.json](player_test.json) records programmatic DOM/canvas regressions
for all 11 versions, including real 4/5/6-ray backtracking. The checks cover
motion data, full turns, mode switching, filled interiors, cache isolation,
zoom/pan, playback and documentation links. They are not browser visual QA.

## Results of the original joint-search phase

All displayed areas are estimates of the **continuous swept union**, not the area of a finite collection of poses. Extra digits below identify the numerical calculations; they are not certified digits.

| Shape | Previous estimate | New fold-based estimate | Estimated decrease | Retained motion |
|---|---:|---:|---:|---|
| 3 unit rays | 1.7675142343 | 1.7673813231 | 0.0001329112 | [rays3.json](retained/rays3.json) |
| 5 unit rays | 2.2070173996 | 2.2054127500 | 0.0016046496 | [rays5.json](retained/rays5.json) |
| 6 unit rays | 2.3165623281 | 2.3156442528 | 0.0009180754 | [rays6.json](retained/rays6.json) |
| Filled equilateral triangle, circumradius 1 | 2.5275594755 | 2.5274899620 | 0.0000695135 | [triangle.json](retained/triangle.json) |
| Filled square, circumradius 1 | 2.8663502 | 2.8663407666 | 0.0000094334 | [square.json](retained/square.json) |

The useful gains in this round are primarily for 5 and 6 rays. The triangle and square do **not** constitute improvements at the requested 0.0001 scale, so their tiny gains are recorded without further polishing.

The previous square estimate carries numerical uncertainty about 0.0000012 in this normalization. Its existing certified statement, **area below 2.868**, is unchanged and was not re-certified here. It is incorrect to promote the new square estimate to a certified bound.

For the triangle, compare against the previous continuous radial estimate 2.527559475511, **not** its looser floating outer approximation 2.527664266265. Comparing to that outer approximation would overstate the gain from changing the motion.

Machine-readable values, baseline references, software versions, motion audits and retained-file hashes are in [summary.json](summary.json).

## The motion is continuous and completes a full turn

Let $n$ be the number of rays or polygon sides, $s=n+1$, and define

$$
\Omega=\exp(-2\pi i/s),\qquad \Delta=2\pi/(ns).
$$

Each JSON stores $m$ complex centre nodes $z_0,\ldots,z_{m-1}$ and $m+1$ orientation fractions $f_0,\ldots,f_m$, with $f_0=0$ and $f_m=1$. Define $z_m=\Omega z_0$. On interval $j$, interpolate both the centre and lifted angle linearly:

$$
c_j(t)=(1-t)z_j+tz_{j+1},\qquad
\theta_j(t)=\Delta((1-t)f_j+tf_{j+1}),\qquad 0\le t\le1.
$$

For sector $k=0,\ldots,s-1$, use centre $\Omega^k c_j(t)$ and angle $k\Delta+\theta_j(t)$. Adjacent sectors join exactly by construction. The centre closes because $\Omega^s=1$, and the net lifted angle of this closed centre cycle is $s\Delta=2\pi/n$.

Why may the swept sector be copied by a spatial rotation? The difference between $k\Delta$ and $-2\pi k/s$ is $2\pi k/n$, a symmetry of the moving regular star/polygon. Repeat the closed centre cycle **n times**, adding $2\pi/n$ to the lifted angle on each repetition, to obtain a literal continuous 360-degree rotation without increasing the swept set. Backtracking inside a cycle does not change this argument.

This is an explicit admissible family. The original problem does not require this centre closure, spatial symmetry or piecewise-linear form; imposing them here restricts the search and cannot establish global optimality.

| Retained shape | Nodes per sector | Spatial sectors | Net angle per centre cycle | Backward intervals per sector | Total backward angle per centre cycle |
|---|---:|---:|---:|---:|---:|
| 3 rays | 96 | 4 | 120 degrees | 0 | 0 |
| 5 rays | 64 | 6 | 72 degrees | 0 | 0 |
| 6 rays | 64 | 7 | 60 degrees | 4 | 0.932967633 degrees |
| Filled triangle | 128 | 4 | 120 degrees | 0 | 0 |
| Filled square | 64 | 5 | 90 degrees | 0 | 0 |

For 6 rays the negative intervals have zero-based indices **6, 7, 56, 57** in each sector. They are two backtracking stretches, each spanning two intervals. Over a literal 360-degree turn the accumulated backward travel is about 5.597806 degrees.

Thus an improved 6-ray candidate **can use backtracking**. This is not evidence that its boundary is fractal, that dense spikes help, or that backtracking is necessary for the best possible 6-ray motion. Centre and angle were optimized together, so the total gain cannot be attributed solely to reversal.

## Area evaluator: include the folds

For a body edge $p+ub$ and one linear centre/angle interval, its sweep is

$$
F(t,u)=c_0+t d_c+e^{i(a_0+t d_a)}(p+ub),\qquad 0\le t,u\le1.
$$

Its Jacobian is

$$
\det(F_t,F_u)=\operatorname{Im}(\overline{d_c}e^{i(a_0+t d_a)}b)
-d_a(\operatorname{Re}(\overline p b)+u|b|^2).
$$

When $d_a\ne0$, the internal fold occurs at

$$
u_*(t)=\frac{\operatorname{Im}(\overline{d_c}e^{i(a_0+t d_a)}b)/d_a-\operatorname{Re}(\overline p b)}{|b|^2}.
$$

[geometry.py](geometry.py) finds the sine-equation events $u_*=0,1$, splits the parameter rectangle into sheets, samples their boundary curves, and unions the resulting planar pieces. Including the internal fold prevents an endpoint-only boundary construction from missing part of the sweep. Even stars are represented as $n/2$ full diameter bars; odd stars as $n$ radial segments.

For **filled polygons**, the union includes the initial filled polygon plus the sweep of every polygon edge. This covers the full swept interior: any point absent initially but present later must first enter through a moving boundary. The computation is therefore not an optimization of just the polygon outline.

The represented motion is finite piecewise-linear centre/angle data. Its true swept boundary can contain curved endpoint and fold envelopes; the evaluator approximates these curves by chords. It does not assert that the exact swept boundary is polygonal.

## Search performed

There were **16 optimizer runs and 23,378 recorded objective evaluations**. These are bounded local searches, not exhaustive global optimization.

The optimizer changes centre coordinates **and independent angle timing** together. It first uses Fourier deformation fields on the existing knots, then releases half-sector knot changes with reflected counterparts. The existing tiny reflection asymmetry of the 5/6-ray seeds is retained. No monotonic-angle constraint is applied; the retained 3/5-ray and polygon motions happen to remain monotone.

SLSQP uses finite-difference derivatives, centre/angle scales 0.025/0.02, bounded deformation parameters, and explicit evaluation/time budgets. Most runs stopped at these budgets, not at a demonstrated optimum. A low-resolution objective (`q=2` or `q=3`) is only a search proxy; retained candidates receive finer checks below.

Lineages:

- 3 rays: repository seed, 4-mode field, 12-mode field, resample from 192 to 96 nodes, joint knot refinement.
- 5 rays: repository seed, 5-mode field, 10-mode field, 64-node joint knot refinement.
- 6 rays: repository seed, 5-mode field, 10-mode field, 64-node joint knot refinement.
- Filled triangle: previous 19-Fourier-mode motion sampled at 128 nodes, 5-mode field, 12-mode field. The subsequent 64-node knot branch was worse and was not retained.
- Filled square: imported semantic/contact motion scaled from side 1 to circumradius 1, joint field and knot searches; the retained branch uses 64 nodes.

Structural checks that did not beat the retained result:

- A historical spiky 6-ray seed was rescaled from arm length 0.5 to 1 and reoptimized. Its `q=16` area reached 2.3157804986 with about 4.739 degrees of backward travel per 60-degree cycle: below the old baseline, but above the new 2.3156443 candidate.
- A strongly reversing square start did not beat the original starting trajectory within its budget. This does **not** rule out useful square backtracking.
- Polar-warped cross seeds were generated for 5 and 6 rays. Only the 6-ray seed was screened (area about 2.92); neither was optimized. Generated seeds must not be counted as completed searches.

Releasing spatial symmetry, using qualitatively different centre loops, and discovering new contact patterns remain open directions. No conclusion about parity or unavoidable boundary spikes follows from this finite search.

## Independent checks and accuracy limits

[validate.py](validate.py) uses a separate swept-cover construction with **no fold equations**: it constructs the full cycle explicitly, takes adjacent-pose convex hulls for each ray (or the whole filled polygon), and adds a rotational interpolation guard. For a point at radius at most 1, the rotational chord error is at most $(\delta\theta)^2/8$; an additional floating tolerance and polygonal-buffer compensation are included.

Both implementations use floating-point GEOS boolean geometry. The guard is analytically motivated, but its current implementation is **not an outward-rounded/exact certificate**. The independence is in the sweep construction, not in the underlying polygon-union library.

Fold evaluator convergence (subdivisions **per motion interval**, not total poses):

| Shape | q=8 | q=16 | q=32 | O(q^-2) intercept from final pair |
|---|---:|---:|---:|---:|
| 3 rays | 1.7673816420 | 1.7673814034 | 1.7673813432 | 1.7673813231 |
| 5 rays | 2.2054131085 | 2.2054128396 | 2.2054127724 | 2.2054127500 |
| 6 rays | 2.3156444285 | 2.3156442971 | 2.3156442638 | 2.3156442528 |
| Filled triangle | 2.5274898924 | 2.5274899446 | 2.5274899577 | 2.5274899620 |
| Filled square | 2.8663406359 | 2.8663407339 | 2.8663407584 | 2.8663407666 |

Independent adjacent-pose cover results:

| Shape | q values | Finest floating outer area | Quadratic-in-1/q intercept | Difference from fold intercept |
|---|---|---:|---:|---:|
| 3 rays | 32, 64, 128 | 1.7674193287 | 1.7673812934 | 0.000000030 |
| 5 rays | 32, 64, 128 | 2.2054524066 | 2.2054119030 | 0.000000847 |
| 6 rays | 32, 64, 128 | 2.3156621138 | 2.3156441658 | 0.000000087 |
| Filled triangle | 128, 256, 512 | 2.5274991616 | 2.5274877590 | 0.000002203 |
| Filled square | 128, 256, 512 | 2.8663480976 | 2.8663397448 | 0.000001022 |

Each report stores all three independent resolutions, raw hull areas and guard sizes. All finest floating outer areas are below their previous point estimates, although the square margin is very small. Extrapolation differences are **diagnostics, not rigorous error bars**. In particular, do not claim seven-decimal accuracy for these new results. The polygon estimates should be quoted as roughly **2.52749** and **2.86634**.

Tests cover fixed-centre rotation against the disk approximation, pure translation of a square, the old analytically evaluated triod, the previous cross evaluator, and retained-data/motion consistency.

## Reproduce

Run from this directory with Python, NumPy, SciPy, Shapely and threadpoolctl installed. The tested environment was Python 3.13.5, NumPy 2.1.3, SciPy 1.15.3, Shapely 2.1.1 / GEOS 3.13.1.

```powershell
python test_geometry.py
python geometry.py retained/rays6.json --q 8 16 32
python validate.py retained/rays6.json --q 32 64 128 --output rays6_recheck.validation.json
python validate.py retained/triangle.json --q 128 256 512 --output triangle_recheck.validation.json
```

Each optimizer `.log.json` stores the exact arguments, progress history, stop reason and post-search checks. For example, replay the final 6-ray stage to a **new** output file:

```powershell
python optimize.py rays6_modes10.json replay_rays6.json --full-knots --q 3 --calls 2400 --seconds 360 --iterations 100
```

Time-limited replays may stop at different evaluations on different machines. The saved retained trajectories, rather than identical optimizer termination, are the reproducibility targets.

`prepare.py` imports the old candidates; `prepare_variants.py` and `prepare_legacy_spike.py` construct branch seeds. Their input paths are recorded in the JSONs and require the sibling local research directories. `finalize.py` exports the five retained motions and refreshes `summary.json` without touching those input directories. Early inherited seed diagnostics were removed from local candidate files; use the corresponding local logs/validation reports. No source repository or archive was overwritten.
