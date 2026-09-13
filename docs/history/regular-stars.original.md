> Historical snapshot before the 2026-09-13 integration; these are not the latest headline results. See the repository README.

# Low-area rotations of regular unit-ray stars, n = 3, 4, 5, 6 · [中文](regular-stars.original.zh-CN.md)

This module puts the three-, four-, five-, and six-ray constructions in one
format. **Every ray has length 1.** Historical searches for `n = 4,5,6` used
length `0.5`; those centre paths are enlarged by exactly 2 and their reported
areas by exactly 4. No headline table mixes the two normalizations.

For path progress `p`, the moving set is

$$
X_{n,p}=\bigcup_{k=0}^{n-1}
\left\{c(p)+s e^{i(\phi(p)+2\pi k/n)}:0\le s\le1\right\}.
$$

## Current results

| Rays | Best reported area | Status | Orientation behaviour |
|---:|---:|---|---|
| 3 | **approximately 1.7675142** | analytic/topology-checked numerical upper-bound candidate | strictly increasing |
| 4 | **approximately 2.0177317** | high-resolution numerical upper-bound candidate | non-monotone; short backtracking is essential in this basin |
| 4 | **at most 2.019158376766653** | rigorous computer-assisted upper bound | exact rational certificate; secondary result |
| 5 | **approximately 2.2070174** | high-resolution numerical upper-bound candidate | strictly increasing, although not constrained |
| 6 | **approximately 2.3165623** | high-resolution numerical upper-bound candidate | strictly increasing, although not constrained |

The three-ray study separately retains an interval-checked baseline at
`1.7675370`. The four-ray numerical value is the main four-ray conclusion; its
slightly larger certified value is kept separately because it proves, without
floating-point sampling or extrapolation, that a unit-ray cross can make a
literal full turn with swept area below `2.02`.

<table>
  <tr>
    <td align="center"><strong>3 unit rays</strong><br><img src="figures/n3.png" alt="Numerical sweep candidate for three unit rays" width="230"></td>
    <td align="center"><strong>4 unit rays</strong><br><img src="figures/n4-cross.png" alt="Numerical sweep candidate for four unit rays" width="230"></td>
    <td align="center"><strong>5 unit rays</strong><br><img src="figures/n5.png" alt="Numerical sweep candidate for five unit rays" width="230"></td>
    <td align="center"><strong>6 unit rays</strong><br><img src="figures/n6.png" alt="Numerical sweep candidate for six unit rays" width="230"></td>
  </tr>
</table>

The standalone [path player](../../regular-stars/rotation-player.html) uses path progress, not
angle, as its slider coordinate. Its default **One centre loop** mode maps the
whole slider to one closed centre loop and a `360°/n` lifted turn. Switching
that mode off maps the slider to `n` repetitions and a literal `360°` material
turn. The displayed angle has seven decimal places; wheel zoom, drag pan, and a
view-reset button make the four-ray reversals easier to inspect. Mode changes
remap the current phase without changing the pose, and wheel zoom is capped at
`1024×`.

## Three rays

The current numerical candidate has analytic fixed-topology area
`1.767514234295329`. Fresh 18,432- and 36,864-interval topology reconstructions
both had zero failed intersections and agreed in the last 15 decimal places.
Its common-format file is obtained by reflecting the stored half-sector into
one 30-degree orientation sector; four copies close the centre after a
`2π/3` orientation advance, and three repetitions give a literal full turn.
The separate interval-checked baseline and its exact scope remain documented
in the repository's main README and `docs/TECHNICAL.md`.

## Four rays: why the boundary is more complicated

The best four-ray path uses a fivefold-equivariant configuration loop. Within
one `18°` sector its lifted orientation retreats to about `-1.0044°`, advances
past the sector endpoint to about `19.0044°`, and returns to `18°`. Five copies
close the centre path after a physical quarter-turn; repeating that loop four
times gives a literal `360°` lifted rotation without enlarging the swept set.

Direct polygonal-union areas for the unit-ray normalization are:

| Subdivisions per interval | Area |
|---:|---:|
| 256 | 2.018029271037644 |
| 512 | 2.017872870706474 |
| 1,024 | 2.017799606651228 |
| 2,048 | 2.017764988414366 |

First-order extrapolation from the last two levels gives `2.0177303702`.
Eliminating the `1/q` and `1/q²` terms from the last three gives
`2.0177317127`, so the numerical result is reported as approximately
**2.0177317**.

The independent rigorous certificate starts from the original half-length
rational mother certificate and applies the exact similarity `x -> 2x`.
Integer and GMP-rational checks give

$$
A\le
\frac{201915837676665297256871}{100000000000000000000000}
=2.01915837676665297256871<2.02.
$$

This is a rigorous upper-bound construction, not a lower bound and not a proof
of global optimality.

## Five and six rays

Both candidates use the natural `(n+1)`-equivariant family. One closed centre
loop advances the lifted body orientation by `2π/n`; repeating the same loop
`n` times gives a literal full turn. Configuration continuity at the joins
follows from the regular star's `2π/n` rotational symmetry.

The finite-strip union is an outer approximation with an observed leading
`1/q` error. At the four finest levels:

| Rays | q = 64 | q = 128 | q = 256 | q = 512 | extrapolated |
|---:|---:|---:|---:|---:|---:|
| 5 | 2.2070500487 | 2.2070336311 | 2.2070254903 | 2.2070214373 | **2.2070173996** |
| 6 | 2.3165846406 | 2.3165734540 | 2.3165678817 | 2.3165651018 | **2.3165623281** |

For five rays, Richardson, Aitken, and a quadratic fit in `1/q` span only
`3.46e-8` after rescaling. For six rays, Richardson and Aitken differ by
`1.25e-8`. These agreements quantify discretization of each fixed candidate;
they do not bound the unknown global-search gap.

Reflection symmetry was relaxed in the final refinements. The remaining
asymmetry is tiny. Monotonicity was never imposed, yet all 64 orientation
increments are positive for both candidates.

## Spikes, backtracking, and parity

The computations do not support a simple odd/even theorem. The better
four-ray construction genuinely benefits from orientation backtracking and a
sharp, multiply switched boundary. In the tested equivariant families, the
five- and six-ray backtracking/spiky branches were worse: at the same `q = 32`
check, the best tested five-ray spiky branch was about `0.0248` area units
above the smooth unit-ray candidate, while the six-ray penalty was about
`0.003`. Thus the contrast is a basin- and contact-geometry observation, not a
proof that all even `n` should be spiky or that spikes are globally impossible
for `n = 5,6`.

## Algorithms

The numerical pipeline is:

1. Represent one equivariant sector by a piecewise-linear centre path and
   piecewise-linear lifted orientation timing.
2. Compare circular, smooth Y-like, and backtracking cross-like initial paths.
3. Use CMA-ES for basin discovery.
4. Use deterministic coordinate descent at increasing `m` and `q` inside the
   narrow final basin.
5. Relax reflection symmetry and keep an update only when it survives a finer
   independent area check.
6. Evaluate the final fixed candidate through `q = 512` and compare
   Richardson, Aitken, and inverse-resolution fits.

The four-ray strict verifier is separate from this floating-point pipeline. It
covers each continuous-time swept patch by exact rational outer cells, proves
that all cells lie inside an integer polygon, and computes the polygon area by
the integer shoelace formula.

## Reproduce

From the repository root:

```bash
python -m pip install -r regular-stars/requirements.txt
python regular-stars/scripts/validate_assets.py

# Rigorous unit-ray four-ray bound
python regular-stars/n4-cross/verify_unit_certificate.py \
  regular-stars/n4-cross/cross_strict_certificate_base_half_length.json \
  --result regular-stars/n4-cross/strict_verification.generated.json

# Fixed-candidate high-resolution evaluation (q=512 is resource intensive)
python regular-stars/scripts/evaluate_highres.py \
  --n 5 --input regular-stars/n5/candidate_unit_rays.json \
  --output regular-stars/n5/highres.generated.json \
  --q 64 128 256 512

# Figures and morphology diagnostics
python regular-stars/scripts/plot_candidate.py \
  regular-stars/n5/candidate_unit_rays.json regular-stars/figures/n5.generated.png
python regular-stars/scripts/spike_diagnostics.py --q 128

# Rebuild the standalone player (the output embeds all data and has no dependencies)
python regular-stars/scripts/build_rotation_player.py
node regular-stars/scripts/test_rotation_player.mjs

# Render the four 15-second 2880x2160 motion videos
python regular-stars/scripts/generate_rotation_videos.py
```

Search and refinement entry points are
[`scripts/search_equal_rays.py`](../../regular-stars/scripts/search_equal_rays.py),
[`scripts/coordinate_refine.py`](../../regular-stars/scripts/coordinate_refine.py), and
[`scripts/asymmetric_refine.py`](../../regular-stars/scripts/asymmetric_refine.py).

## Files and proof status

```text
regular-stars/
  rotation-player.html                   standalone path-progress player
  n3/
    candidate_unit_rays.json             best Y-triod motion in common format
    result.json                          numerical and baseline summary
  n4-cross/
    candidate_unit_rays.json             best numerical motion
    result.json                          normalized convergence summary
    cross_strict_certificate_base_half_length.json
    verify_unit_certificate.py           exact verification + exact scale-up
    strict_verification.json             committed exact verification record
  n5/, n6/
    candidate_unit_rays.json
    result.json
  scripts/
    search_equal_rays.py                 CMA-ES basin search
    coordinate_refine.py                 symmetric coordinate descent
    asymmetric_refine.py                 reflection-relaxed descent
    evaluate_highres.py                  convergence and extrapolation
    plot_candidate.py                    static figure generation
    export_y_candidate.py                Y half-sector format conversion
    build_rotation_player.py             standalone-player generator
    test_rotation_player.mjs             offline interaction regression test
    generate_rotation_videos.py          antialiased H.264 video renderer
    spike_diagnostics.py                 finite-scale morphology comparison
    validate_assets.py                   normalization and summary checks
  spike_diagnostics.json                 committed n = 4, 5, 6 comparison
```

Only the secondary four-ray bound is unconditionally certified by the exact
outer-cell certificate; the narrow three-ray baseline interval is conditional
on its stored visibility cycle. All four headline
numerical values are construction upper-bound candidates, with no claim of
global optimality.
