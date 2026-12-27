# Fold-aware optimization of a rotating cross

Research checkpoint: 2026-09-08. All areas below use **four arms of length 1**,
unless explicitly labelled otherwise. These are numerical constructions, not
proofs of global optimality. This formerly local study was integrated into the
research repository on 2026-09-13.

For the current six-shape player and portable reproduction commands, use
[the module README](../regular-stars/README.md). The historical preview section
below describes an earlier four-dataset-only stage. The old triangulation
audit report is retained, but the third-party source archive is not included.
Without that original workspace, verify.py delegates to our bundled,
fold-independent endpoint-hull checker (arguments: --q and --output).

## 本轮结论

本轮确实改进了已有候选，但没有达到面积小于 2 的目标。

| 每根射线的长度 | 上一版 | 本轮保留候选 |
|---|---:|---:|
| 1 | 约 2.0171936 | **约 2.0165604** |
| 0.5 | 约 0.5042984 | **约 0.5041401** |

在同一套折叠包络计算中，单位射线面积下降约 `0.0006332`，约为
`0.0314%`。这不是突破到另一类构型；形状仍属于五重空间对称、允许角度
折返的那一类。新自由度使中心路径和转角能协同变化。

保留文件：[`joint40_from20.json`](joint40_from20.json)。它含每个基本扇区的
40 个中心路径节点和 41 个提升角节点，共 59 个反射对称的实参数。
中心与提升角在相邻节点之间都按路径参数线性插值。这里的“40 段”是运动
模型的自由度，不是拿 40 张静态十字的并集冒充连续扫掠。

## What changed in the area evaluator

The earlier direct evaluator takes the convex hull of the two end poses of
each ray on every small time cell. This is a useful outer approximation after
an interpolation buffer, but it fills in folds in the sweep. For these motions
its leading area error is approximately first order in the cell width. An
optimizer can consequently prefer a discretization artifact to a better motion.

For one full bar, write its swept map as

```text
F(t,s) = c0 + t*dc + s*exp(i*(a0 + t*da)),  0 <= t <= 1, -1 <= s <= 1.
```

Its Jacobian is

```text
det(F_t,F_s) = Im(conj(dc)*exp(i*(a0+t*da))) - s*da.
```

Thus, when `da != 0`, the fold is known explicitly:

```text
s_fold(t) = Im(conj(dc)*exp(i*(a0+t*da))) / da.
```

`envelope.py` splits the parameter rectangle at this fold and at the analytic
events `s_fold = +/-1`. It constructs the images of the resulting sheets from
their endpoint and fold curves. Both perpendicular full bars are included.
The union retains concavities; it is not a radial hull or a star-shaped fill.
Pure translations are handled separately. Degenerate line pieces are not
intentionally discarded.

The curves are still approximated by chords for GEOS polygon operations. This
is **not** an exact curved-boundary arrangement or a formal certificate. On the
retained candidates, the convergence is approximately second order. General
inputs that make sheets self-overlap should always be independently checked;
the tests below do not prove the evaluator correct for every possible motion.

### Calibration on the unchanged previous candidate

| Method | subdivisions per original motion interval | area |
|---|---:|---:|
| old direct convex-hull union | 2048 | 2.017241237046 |
| fold sheets | 32 | 2.017203298882 |
| fold sheets | 128 | 2.017194199488 |
| fold sheets | 256 | 2.017193749087 |
| fold sheets, last-pair second-order extrapolation | — | 2.01719359895 |

This is why the new search can use a relatively small boundary discretization
without inheriting the old convex-hull bias. It is not merely a larger sampling
run of the same objective. See `baseline_convergence.json`.

## Search experiments

1. **Joint motion optimization.** Centres and lifted angles are optimized
   together. Angles are not required to increase. L-BFGS-B sometimes stalled
   at the nonsmooth contacts; SLSQP made the useful additional progress.
2. **Preserve useful exact relations.** The `plateaus` model has genuine
   constant-angle slides. The `aligned` model also ties slide directions to
   the corresponding bar directions. This reduces spurious transverse strips
   when several parameters should move together. These relations define
   optional subfamilies, not restrictions imposed by the original problem.
3. **Release trajectory shape.** Subdivision preserves the old continuous
   path exactly at initialization, then releases the new centre and angle
   nodes. We tested 10, 20, and 40 intervals per sector, rather than only
   refining the area sampling of a fixed trajectory.
4. **Change the backtracking structure.** `ladder_search.py` replaces one
   tilted slide by two independently tilted slides, with an intervening
   rotation/translation. Five initial second-tilt offsets were tried:
   `0, -0.01, +0.01, -0.025, +0.04` radians. None beat the retained candidate.
   This is evidence about these trials, not a proof that further spikes cannot
   help.
5. **Larger restarts.** An aligned 10-interval perturbation returned to the
   same basin. A 20-interval restart with centre perturbations of typical size
   `0.012` ended near `2.0167784`, worse than the retained continuation run.

Representative independently refined values:

| experiment | approximate area |
|---|---:|
| previous compact-10 candidate | 2.0171936 |
| jointly optimized exact-plateau 10-interval model | 2.0169575 |
| free 20-interval SLSQP model | 2.0166704 |
| free 40-interval continuation, retained | **2.0165604** |
| two-level tilted-slide trials | 2.0169577 to 2.0169649 |
| larger free 20-interval restart | 2.0167784 |

Several long runs, including the final 40-interval run, were manually stopped
after progress had become very small. Their best evaluated parameters are
saved continuously. A stopped run is not being reported as a converged local
minimum, much less as a global optimum. Completed runs additionally have
`.log.json` files. The two-level trials have `ladder/summary.json`.

## Independent numerical verification

`verify.py` reuses the earlier audit's direct-union and parameter-triangulation
implementations. Neither uses the new fold-sheet boundary construction.

Fold-sheet convergence for the retained 40-interval candidate:

| q | area |
|---:|---:|
| 32 | 2.016560879543945 |
| 64 | 2.016560501585086 |
| 128 | 2.016560407315374 |
| 256 | 2.016560383792941 |
| last-pair second-order extrapolation | 2.016560375952130 |

Independent calculations:

| q | old direct union | parameter triangulation (4 radial cells) |
|---:|---:|---:|
| 16 | — | 2.016824532678381 |
| 32 | — | 2.016692672214614 |
| 64 | — | 2.016626296092584 |
| 128 | 2.016765161505799 | — |
| 256 | 2.016662029495372 | — |
| 512 | 2.016610493236709 | — |
| three-resolution quadratic fit in 1/q | 2.016558976809083 | 2.016559622710458 |

The three extrapolations differ by at most about `1.4e-6`; they all support
the conservative numerical summary **A ~= 2.01656**. The extra digits in the
fold estimate document convergence, not a rigorously certified area interval.

For continuous-time coverage, a unit endpoint on a refined cell differs from
its chord by at most `1-cos(abs(delta_angle)/2)`. The old convex-hull cell
contains the chord-interpolated ray. The direct union was therefore buffered
by this error plus a numerical margin, with the GEOS circular buffer enlarged
to compensate for its inscribed polygon. At `q=512` this gives

```text
floating-point continuous-time outer-cover area = 2.0166105032264934.
```

This is a conservative geometric construction **evaluated in floating point**,
not an exact-arithmetic proof. It is nevertheless comfortably below the
previous candidate, so the improvement is not dependent on tiny differences
between extrapolation formulas.

An additional inclusion check tested 680,400 points on moving bars, including
endpoints and off-grid intermediate times, against the fold geometry with
approximately `2.95e-8` boundary padding. No uncovered sample was found. This
sample test is explicitly not a substitute for a continuous-time certificate.
All machine-readable results are in [`verification.json`](verification.json).

## Does it turn all the way around?

Yes, the *specified motion* is continuous and can be repeated to make a literal
full turn. Let `omega = exp(-2*pi*i/5)` and `delta = pi/10`.
The next sector rotates the centre path by `omega` and advances the lifted
orientation by `delta`. These transformations differ by 90 degrees, which is
a symmetry of the cross. Five sectors close the centre path and advance the
orientation by 90 degrees. Repeating that closed cycle four times advances
the labelled cross by 360 degrees without enlarging the swept set.

The retained cycle has about `10.1533` degrees of total backward angular
travel while its net advance is 90 degrees. No monotonic-angle restriction
was used.

Fivefold symmetry, reflection, and a closed 90-degree centre cycle are retained
**search assumptions**, not necessary conditions in the original problem.
In particular, a general motion through 360 degrees need not return its
centre to its starting position. This experiment does not exclude asymmetric
or open-centre-path constructions that might be much better.

## What this does and does not suggest

The new evaluator plus joint trajectory optimization works better than the
previous coarse convex-hull objective. But the remaining gap to 2 is about
`0.01656`, much larger than the latest refinements. Further subdivision alone
is not evidence that this gap will disappear. A substantial next attempt
should change which portions of the motion share or constrain the same
exposed boundary, or explore a different motion family; merely adding
another tilted-slide phase did not succeed in the trials recorded here.

## Reproduction

Dependencies: Python, NumPy, SciPy, Shapely, and threadpoolctl. Tested here with
NumPy 2.1.3, SciPy 1.15.3, and Shapely 2.1.1. Keep the earlier
`polygon-sweep-study/archive-audit/cross` directory beside this directory for
the independent checks.

From this directory:

```bash
python test_envelope.py
python envelope.py joint40_from20.json --q 32 64 128 256
python verify.py joint40_from20.json --output verification_repeated.json
python optimize.py joint20_slsqp.json trial40.json --factor 2 --q 8 --richardson --method SLSQP --iterations 100
python ladder_search.py aligned10.json ladder_repeated --q 16 --iterations 130
```

Six sanity tests passed: zero-area stationary cross, translated cross area,
fixed-centre rotation area, analytic fold/endpoint event, encode/decode
consistency, and agreement between explicit five-sector motion and rotated
sector unions. These are sanity checks, not a formal proof of the geometry
library.

## September player preview

The [September archive](../regular-stars/rotation-player-2026-09.html) includes the direct four-ray candidate discussed here. The [current cross](../regular-stars/research/cross-existence.md) uses recursive slides. The following details describe the earlier preview.

The existing unit-loop/full-turn switch, seven-decimal angles, playback,
1024x wheel zoom, and drag-to-pan controls are retained. The displayed centre
trajectory includes every actual PL knot instead of cutting across corners.

The new display outline uses fold curves at q=128, a 5e-8 simplification
tolerance, and an outward guard before nine-decimal serialization. It contains
the input numerical geometry, and all 680,400 checked moving-bar points were
inside the serialized display polygon. The displayed region is slightly
enlarged for visibility/containment; the area label is the motion's numerical
area estimate, not the area of that enlarged display polygon.

```bash
python build_preview.py
node test_preview.mjs
```

The interaction regression suite and candidate/data checks passed in a Node
DOM mock. Real-browser visual inspection could not be completed: the browser
tool's URL policy rejected the local file URL. No alternate route was used to
bypass that restriction. Open the HTML manually to view it. Neither the
research repository's original player nor the github.io copy was modified;
their SHA-256 hashes remained unchanged. No commit or push was performed.
See `preview_build.json` for the display-generation checks.
