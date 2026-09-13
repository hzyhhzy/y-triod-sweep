# Current regular-star and filled-polygon sweeps · [中文](README.zh-CN.md)

Integrated 2026-09-13 from the 2026-09-08 research checkpoint. Every radial arm
has length 1; filled polygons have circumradius 1. The optimization concerns
the continuous motion of the complete rigid body, with angular backtracking
allowed. No current numerical headline is a certified minimum.

## Current candidates

| Body | Numerical area | Orientation | Source motion |
|---|---:|---|---|
| 3 rays | **1.7673813** | increasing | [96-interval sector](../multi-shape-envelope-search/retained/rays3.json) |
| 4 rays | **2.0165604** | backtracking | [40-interval sector](../n4-envelope-search/joint40_from20.json) |
| 5 rays | **2.2053945** | backtracking | [32-interval spiky representative](../star-spike-structure/five-ray-followups/from4_best32.json) |
| 6 rays | **2.3156443** | backtracking | [64-interval sector](../multi-shape-envelope-search/retained/rays6.json) |
| Filled equilateral triangle | **2.52749** | increasing | [128-interval sector](../multi-shape-envelope-search/retained/triangle.json) |
| Filled square | **2.86634** | increasing | [64-interval sector](../multi-shape-envelope-search/retained/square.json) |

These are estimates of continuous swept unions, not unions of finitely many
static poses. Seven printed decimals do not imply seven certified decimals.
The two polygon improvements are small; they are not new rigorous certificates.
The cross still has no construction below area 2.

<table><tr>
  <td align="center"><img src="figures/n3.png" alt="Current three-ray sweep" width="230"></td>
  <td align="center"><img src="figures/n4-cross.png" alt="Current four-ray sweep" width="230"></td>
  <td align="center"><img src="figures/n5.png" alt="Current five-ray sweep" width="230"></td>
  <td align="center"><img src="figures/n6.png" alt="Current six-ray sweep" width="230"></td>
</tr></table>

<table><tr>
  <td align="center"><img src="figures/triangle.png" alt="Filled triangle sweep" width="280"></td>
  <td align="center"><img src="figures/square.png" alt="Filled square sweep" width="280"></td>
</tr></table>

[current-constructions.json](current-constructions.json) is the current result
index: it records the source-file hashes, area estimates, motion parameters,
backward angular travel and old-reference comparisons. Source JSONs retain
their original provenance; later validation status is in the linked reports.

## Player and exact motion convention

Open [rotation-player.html](rotation-player.html), or download it and open it
locally. All geometry and motion data are inline. The selector contains six
current bodies, the four former public ray motions, and the earlier local
monotone five-ray control: **11 versions in total**.

The slider measures path progress, so genuine reversals for 4, 5 and 6 rays
remain visible. By default it traverses one closed centre cycle, with net
orientation increase `360°/n`. Disable **One centre loop** for n repetitions
and a literal 360-degree material turn. The lifted angle has seven decimals;
the mode switch preserves the pose. Wheel zoom reaches 1024x, with drag pan
and view reset.

For n rays or polygon sides, let s=n+1, omega=exp(-2 pi i/s) and
Delta=2 pi/(ns). Each file stores centre knots z_0,...,z_(m-1) and angle
fractions f_0,...,f_m, with f_0=0 and f_m=1. Define z_m=omega z_0.
Interpolate centre and lifted angle linearly between knots. Sector k uses
centre omega^k c and angle k Delta+theta. Adjacent sectors join continuously;
s sectors close the centre and advance the lifted angle by 2 pi/n.
Repeating that cycle n times completes a literal full turn without enlarging
the sweep. Nonmonotone fractions are allowed. These symmetry/closure choices
restrict the search family; the unrestricted problem does not impose them.

The outline has small numerical display guards to preserve narrow tongues.
Its filled area is slightly larger than the separately reported sweep estimate.
Sample inclusion checks are not exact-arithmetic area certificates.

## Spikes and theory

The current five-ray representative has 12 numerically checked acute tips,
opening approximately 0.2660616 degrees. Its area is about 0.0000183 below the
earlier local monotone control at 2.2054127500. A net 72-degree centre cycle
has about 10.8050557 degrees of backward travel. Later roughly 5e-8 local
refinements are retained in the research logs, not promoted to the headline.

The cross remains especially thin and multiply switched, but acute tips also
occur in the 3-, 5- and 6-ray candidates. The 6-ray path backtracks by about
0.9329676 degrees per net 60-degree cycle. There is no proved parity law.

See [THEORY.md](../star-spike-structure/THEORY.md),
[OPTIMAL_LIMIT.md](../star-spike-structure/OPTIMAL_LIMIT.md) and
[LARGE_N_LIMIT.md](../star-spike-structure/LARGE_N_LIMIT.md) for:

- finite analytic decomposition of each fixed finite analytic motion;
- equal area infima for finite PL and unrestricted continuous motions;
- legal infinite-tip and higher-dimensional fractal-boundary constructions;
- the total-curvature necessary condition for infinitely many uniformly sharp tips;
- the still unresolved structure/existence of an exact fixed-n optimizer;
- the direct proof that A_n tends to pi as equally spaced unit rays become dense,
  without imposing monotone angles or finite motion complexity.

## Algorithms and independent checks

[Joint search](../multi-shape-envelope-search/README.md) releases centre
coordinates and independent angle timing together. Its evaluator splits swept
parameter rectangles at analytic fold events, then unions approximations to
the sheet boundaries. Filled polygons include the initial solid body and all
moving edge sweeps, not just the vertices.

The independent [endpoint-hull checker](../multi-shape-envelope-search/validate.py)
uses no fold equations. It convex-hulls adjacent poses of each ray, or each
complete filled polygon, and adds a rotational interpolation guard.
Both pipelines use floating-point GEOS: their agreement is evidence, not
a formal interval certificate. The [cross report](../n4-envelope-search/README.md)
retains the earlier direct-union and parameter-triangulation checks.

## Reproduce from a clean clone

From the repository root:

```bash
python -m pip install -r research-requirements.txt
python multi-shape-envelope-search/test_geometry.py
python n4-envelope-search/test_envelope.py
python star-spike-structure/test_structure.py
python star-spike-structure/test_limit_research.py
python star-spike-structure/test_large_n.py
python regular-stars/scripts/validate_assets.py
python regular-stars/scripts/test_current_snapshot.py
node regular-stars/scripts/test_rotation_player.mjs

# Rebuild current display data, matched figures and result index
python regular-stars/scripts/build_rotation_player.py
python regular-stars/scripts/export_current_results.py

# Re-evaluate a saved trajectory; always write a separate generated result
python multi-shape-envelope-search/geometry.py multi-shape-envelope-search/retained/rays6.json --q 8 16 32
python multi-shape-envelope-search/validate.py n4-envelope-search/joint40_from20.json --q 32 64 128 --output results/cross_recheck.generated.json
```

`test_large_n.py` checks algebra and example paths; the written analytic proof,
not finite testing, establishes the large-n theorem. The player tests are
programmatic DOM/canvas regressions, not screenshots or browser visual QA.

The video renderer reads the latest four ray datasets from the player and
ignores the additional solid bodies. It retains the existing 15-second,
one-cycle, 2880x2160 output format:

```bash
python regular-stars/scripts/generate_rotation_videos.py
```

Original seed-import helpers and historical cross-preview scripts retain some
original-workspace/archive paths. They are not needed for the portable
commands above: all retained candidates and search seeds are bundled.
Third-party archives and their source projects have not been redistributed.

## Historical data and certificates

The directories `n3/`, `n4-cross/`, `n5/` and `n6/` retain the former normalized
candidates and original result files. They are **historical baselines**, not the
current result index. The former public player is
[legacy-rotation-player.html](legacy-rotation-player.html), and the earlier
full documentation and figures are in
[the historical module README](../docs/history/regular-stars.original.md).

The exact secondary four-ray certificate is unchanged:

$$
A\le 2.01915837676665297256871<2.02.
$$

It certifies its own construction, not the newer 2.0165604 numerical motion.
The historical three-ray interval at 1.7675370 remains conditional on the
stored visible-boundary cycle, as explained in the main README.

```bash
python regular-stars/n4-cross/verify_unit_certificate.py regular-stars/n4-cross/cross_strict_certificate_base_half_length.json --result results/cross_strict.generated.json

# Explicit historical player mode; never overwrites the current player
python regular-stars/scripts/build_rotation_player.py --legacy
node regular-stars/scripts/test_rotation_player.mjs --legacy
```

No build or evaluation command commits, pushes, or deploys the website.
