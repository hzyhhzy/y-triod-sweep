> Historical snapshot before the 2026-09-13 integration; these are not the latest headline results. See the repository README.

# Low-Area Full Rotations of Regular Unit-Ray Stars, n = 3, 4, 5, 6 · [中文](README.original.zh-CN.md)

This repository records computer-assisted constructions for regular planar stars
with three, four, five, or six rays. Every ray has length 1, all rays share one
endpoint, and that endpoint may translate while the star makes a literal full
turn. The goal is to minimize the area covered during the motion.

**More than 99% of this project was completed by GPT-5.6-Sol, with a total working time of approximately 24 hours.**

Path progress $p$ is deliberately kept separate from the lifted orientation
$\phi(p)$; in particular, $\phi$ is not required to be monotone. For $n$ rays,
the moving star and its swept set are

$$
X_{n,p}=\bigcup_{k=0}^{n-1}
\left\{C(p)+s e^{i(\phi(p)+2\pi k/n)}:0\le s\le1\right\},
\qquad S=\bigcup_{0\le p\le1}X_{n,p}.
$$

## Current constructions

All headline values use unit-length rays. They are construction areas, hence
upper-bound candidates; no row claims global optimality.

| Rays | Main reported area | Numerical/certification status | Lifted orientation in the stored candidate |
|---:|---:|---|---|
| 3 | **approximately 1.7675142** | high-resolution analytic/topology-checked numerical candidate; separate interval-checked baseline at `1.7675370` | strictly increasing |
| 4 | **approximately 2.0177317** | high-resolution numerical candidate; separate exact construction proves `< 2.02` | non-monotone, with short retreats and overshoots |
| 5 | **approximately 2.2070174** | high-resolution numerical candidate | strictly increasing, although not constrained |
| 6 | **approximately 2.3165623** | high-resolution numerical candidate | strictly increasing, although not constrained |

<table>
  <tr>
    <td align="center"><strong>3 unit rays</strong><br><img src="figures/n3.png" alt="Numerical sweep candidate for three unit rays" width="230"></td>
    <td align="center"><strong>4 unit rays</strong><br><img src="figures/n4-cross.png" alt="Numerical sweep candidate for four unit rays" width="230"></td>
    <td align="center"><strong>5 unit rays</strong><br><img src="figures/n5.png" alt="Numerical sweep candidate for five unit rays" width="230"></td>
    <td align="center"><strong>6 unit rays</strong><br><img src="figures/n6.png" alt="Numerical sweep candidate for six unit rays" width="230"></td>
  </tr>
</table>

The standalone [path player](../../regular-stars/rotation-player.html) shows the
actual centre motion and a tagged material ray for all four constructions. Its
slider is path progress rather than angle, so it faithfully represents the
four-ray backtracking. By default the slider traverses one closed centre loop,
which advances the lifted orientation by `360°/n`; turn off **One centre loop**
to display the `n` repeated loops of a literal `360°` material turn. Angles are
shown to seven decimal places; switching modes remaps the current phase so the
pose does not jump. The canvas supports wheel zoom up to `1024×`, drag pan, and
view reset. Download the single HTML file and open it locally.

## Why the four-ray shape looks different

The stored three-, five-, and six-ray candidates have strictly increasing
orientation schedules. Their macroscopic outlines are consequently relatively
simple piecewise-smooth lobes with isolated cusps. The best four-ray numerical
candidate instead couples a fivefold-equivariant centre loop to a non-monotone
schedule: in each `18°` fundamental sector the lifted angle retreats to about
`-1.0044°`, overshoots to about `19.0044°`, and returns to `18°`. Those reversals
reorder the visible tip and fold-envelope branches, producing narrow wedges,
sharp corners, and many short boundary switches. This is an observation about
the best candidates found here—not a theorem that even ray counts must be spiky.

## Three rays: numerical improvement and certified baseline

For the stored, interval-checked three-ray baseline visibility cycle, the
analytic Green area is

$$
A \approx 1.76753704120413847422.
$$

This is below the $1.7678$ benchmark that motivated the computation by about $2.63\times10^{-4}$. It is a **candidate upper-bound construction**, not a proof of the global minimum; the precise certification scope is stated below.

### Current three-ray numerical candidate (not interval-certified)

After the certified seed was prepared, a larger local search was run in which both the
centre path and the orientation timing were variables. The best checked exploratory
candidate currently stored is
[`data/candidate_m96_joint_center5_r1em5.json`](../../data/candidate_m96_joint_center5_r1em5.json),
with analytic fixed-topology Green area

$$
\boxed{A_{\mathrm{exp}}\approx1.767514234295329}.
$$

Relative to the certified seed centre value, this is an improvement of

$$
1.76753704120413847422-1.7675142342953292
\approx \boxed{0.000022806908809}.
$$

![Certified seed and exploratory boundary comparison](../../figures/exploratory-boundary-comparison.png)

This candidate was checked by independently rebuilding its visible boundary at
18,432 and 36,864 oracle intervals. Both runs had zero failed intersections and
gave respectively `1.7675142342953296` and `1.7675142342953292`; the latter cycle
contains 2,487 source arcs and has maximum intersection residual
$1.62\times10^{-15}$. These are strong numerical topology checks, but no interval
certificate has yet been generated for this new cycle.

The search alternated the following operations:

1. Differentiate the elementary $P/H/R$ Green integral on the current visible
   topology with respect to 192 centre-path coordinates.
2. Differentiate it with respect to 95 interior half-sector orientation times.
3. Take a small trust-region step, then discard or accept it only after a fresh
   polygonal sweep and a fresh analytic topology extraction.

The best timing remains strictly monotone: its smallest half-sector increment is
$0.0050380791$, with no backtracking interval. Its outline is still the same
four-cusped shape at macroscopic scale. The added complexity consists of many
short switches among tip curves $P$, fold envelopes $H$, and radial seams near
the cusps—not cross-like large forks or whiskers.

Large non-monotone tests were negative. The least damaging deliberately inserted
backtracking pulse increased the area by about $0.029$, and a 23-variable joint
CMA-ES search made 651 fresh union evaluations without beating its monotone seed.
This does **not** prove that every complex or backtracking motion is inferior, but
it gives no support for a reduction as large as $0.01$ from this search family.

Machine-readable diagnostics are in
[`results/exploratory_best_summary.json`](../../results/exploratory_best_summary.json).

### Interval-checked three-ray baseline

For the boundary cycle stored in this repository, 712 nontrivial curve intersections are isolated with two-dimensional Krawczyk boxes and the Green integral is evaluated with outward-rounded interval arithmetic:

$$
1.76753704047941664324
< A <
1.76753704192886030520.
$$

The interval width is $1.4495\times10^{-9}$, so it determines

$$
\boxed{A=1.7675370}
$$

to seven digits after the decimal point.

| Quantity | Value |
|---|---:|
| Full piecewise-linear centre-path segments | 2,304 |
| Analytic boundary source arcs | 2,188 |
| Nontrivial transverse intersections | 712 |
| Root-box radius | $2\times10^{-13}$ |
| Maximum Krawczyk contraction | $8.12\times10^{-9}$ |
| Conditional interval width | $1.45\times10^{-9}$ |

### Why the three-ray analytic boundary is not a polygon

On one linear centre-path segment, write

$$
C(t)=C(a)+v(t-a),\qquad u(t)=e^{it},
$$

and parameterize one arm by

$$
F(t,s)=C(t)+s u(t),\qquad 0\le s\le1.
$$

Its Jacobian is

$$
\det(F_t,F_s)=\det(v,u(t))-s.
$$

Therefore the sweep boundary can only come from three finite families:

- the tip curve $P(t)=C(t)+u(t)$;
- the fold envelope
  $$
  H(t)=C(t)+\operatorname{clamp}(\det(v,u(t)),0,1)u(t);
  $$
- radial seam segments $R$ where the velocity $v$ jumps at a centre-path knot.

The JSON files and source code use `E` as the label for the envelope $H$.
When the stored decimal control points are interpreted exactly, 208 of the
234 tolerance-labelled continuous-envelope knots have extremely short but
nonzero radial seams; the verifier includes all of them.

The area is evaluated directly on these $P/H/R$ curves using Green's theorem,

$$
A=\frac12\oint (x\,dy-y\,dx).
$$

Both $P$ and $H$ have elementary antiderivatives on each branch. The final verifier uses no polygon union, angular quadrature, or hundred-thousand-point sampling.

See [Technical method](../TECHNICAL.md) for the derivation.

### Reproduce the three-ray calculation

Python 3.10 or newer is recommended.

```bash
python -m venv .venv
python -m pip install -r requirements.txt
python scripts/replay_green.py
python scripts/verify_interval.py
```

`replay_green.py` evaluates the stored analytic arc list at high precision. `verify_interval.py` additionally refines and certifies all 712 intersection roots, evaluates the closed-form Green integral with outward rounding, and writes
`results/interval_certificate.generated.json`.

Expected area output:

```text
1.7675370412041384742198365633666626...
```

Expected certified enclosure:

```text
[1.76753704047941664324, 1.76753704192886030520]
```

## Repository layout

```text
data/
  candidate_m96.json                    centre-path control points
  candidate_m96_joint_center5_r1em5.json best exploratory centre/timing candidate
  boundary_cycle_n18432.json            primary analytic boundary cycle
docs/
  TECHNICAL.md                           detailed method and proof status
  TECHNICAL.zh-CN.md                     Chinese technical notes
figures/
  analytic-boundary.png
  exploratory-boundary-comparison.png   seed versus exploratory boundary
results/
  exploratory_best_summary.json         exploratory result and validation scope
  interval_certificate.json             committed interval certificate
  summary.json                           concise machine-readable result
  topology_crosscheck.json               independent probe summary
scripts/
  replay_green.py                        high-precision closed-form replay
  verify_interval.py                     Krawczyk + interval Green verifier
regular-stars/                            unit-ray n = 3, 4, 5, 6 study
  rotation-player.html                   standalone one-loop/full-turn path player
  figures/n3.png ... n6.png              matching four-panel sweep figures
  n3/ ... n6/                             normalized candidates and results
.github/workflows/verify.yml             GitHub Actions replay
SHA256SUMS                                release-file checksums
```

## Three-ray proof status and limitations

The following parts are interval-certified:

- all 712 nontrivial intersections in the stored boundary cycle;
- the closed-form Green evaluation;
- the stated numerical enclosure and seven-decimal rounding.

One global condition remains: the visibility and cyclic order of the 2,188 arcs were extracted by a geometric topology oracle and have not yet been replaced by a complete interval arrangement/preimage-count/no-hole certificate. Independent 18,432- and 36,864-interval topology probes recover the same core cycle after quotienting arbitrary $P=H$ overlap subdivisions and rejecting two obvious high-residual labels. Their analytic Green values differ by only $4.86\times10^{-11}$.

Accordingly, the narrow interval is rigorous **conditional on the stored visibility cycle** and is very strongly cross-checked, but this repository does not yet claim a fully unconditional computer-assisted proof. It also makes no claim of global optimality.

## Three-ray data convention

The decimal control points in `data/candidate_m96.json` are treated as exact input data. Symmetry extends the 97 points on $[0,\pi/12]$ to a 2,304-segment closed centre path.

## Regular-star data and code

The [`regular-stars/`](regular-stars.original.md) module places all four ray counts
in one unit-ray format. It contains the normalized candidates, result JSON,
matching renderings, common search/refinement/evaluation code, the standalone
player, and the exact secondary four-ray certificate
`A <= 2.019158376766653 < 2.02`.

## License

This repository is released under the [MIT License](../../LICENSE).
