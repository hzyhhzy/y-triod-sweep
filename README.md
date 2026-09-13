# Low-Area Full Rotations of Regular Unit-Ray Stars, n = 3, 4, 5, 6 · [中文](README.zh-CN.md)

This repository records computer-assisted constructions for regular planar stars
with three, four, five, or six rays. Every ray has length 1, all rays share one
endpoint, and that endpoint may translate while the star makes a literal full
turn. The goal is to minimize the area covered during the motion.
The current player also includes filled equilateral triangles and squares
with circumradius 1; these are solid bodies, not just their radial spokes.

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
| 3 | **approximately 1.7673813** | fold-aware numerical candidate; historical conditional interval baseline at `1.7675370` | increasing |
| 4 | **approximately 2.0165604** | independently cross-checked numerical candidate; separate exact construction still proves `< 2.02` | non-monotone |
| 5 | **approximately 2.2053945** | independently cross-checked 32-interval spiky representative | non-monotone |
| 6 | **approximately 2.3156443** | independently cross-checked numerical candidate | non-monotone |

Updated on 2026-09-13 from the 2026-09-08 research checkpoint. Extra displayed
digits are identifiers for numerical estimates, not certified precision.
The four-ray target below 2 has **not** been reached. The five-ray headline
uses the independently checked representative rather than later approximately
`5e-8` local refinements. Source paths and hashes are in
[current-constructions.json](regular-stars/current-constructions.json).

<table>
  <tr>
    <td align="center"><strong>3 unit rays</strong><br><img src="regular-stars/figures/n3.png" alt="Numerical sweep candidate for three unit rays" width="230"></td>
    <td align="center"><strong>4 unit rays</strong><br><img src="regular-stars/figures/n4-cross.png" alt="Numerical sweep candidate for four unit rays" width="230"></td>
    <td align="center"><strong>5 unit rays</strong><br><img src="regular-stars/figures/n5.png" alt="Numerical sweep candidate for five unit rays" width="230"></td>
    <td align="center"><strong>6 unit rays</strong><br><img src="regular-stars/figures/n6.png" alt="Numerical sweep candidate for six unit rays" width="230"></td>
  </tr>
</table>

The standalone [path player](regular-stars/rotation-player.html) shows the
actual centre motion and a tagged material ray for all four ray counts, plus
the complete interiors of the two filled polygons. Its
slider is path progress rather than angle, so it faithfully represents the
four-, five-, and six-ray backtracking. It preserves the former public ray
motions and the earlier monotone local five-ray control for comparison.
By default the slider traverses one closed centre loop,
which advances the lifted orientation by `360°/n`; turn off **One centre loop**
to display the `n` repeated loops of a literal `360°` material turn. Angles are
shown to seven decimal places; switching modes remaps the current phase so the
pose does not jump. The canvas supports wheel zoom up to `1024×`, drag pan, and
view reset. Download the single HTML file and open it locally.

The hosted version is [available here](https://hzyhhzy.github.io/regular-star-sweeps/regular-star-sweeps.html);
it changes only after the separate website checkout is committed and pushed.

## Filled polygons

| Filled body | Circumradius | Numerical swept area |
|---|---:|---:|
| Equilateral triangle | 1 | **approximately 2.52749** |
| Square | 1 | **approximately 2.86634** |

<table><tr>
  <td align="center"><img src="regular-stars/figures/triangle.png" alt="Filled triangle sweep" width="280"></td>
  <td align="center"><img src="regular-stars/figures/square.png" alt="Filled square sweep" width="280"></td>
</tr></table>

The small polygon improvements are numerical, not new certificates.
See the [joint-search report](multi-shape-envelope-search/README.md) for baselines,
continuous-interior coverage, independent checks, and accuracy limitations.

## Spikes, backtracking, and parity

The cross still has particularly thin boundary tongues and frequent visibility
switches, but it is no longer correct to contrast it with three supposedly
spike-free cases. Current source-tangent diagnostics detect acute exposed
corners in **all four** retained ray counts. Increasing orientation alone does
not prevent corners: the three-ray motion remains monotone.

The new five-ray representative has 12 numerically checked acute tips with
opening approximately `0.2660616°`. Its area is about `0.0000183` below the
earlier local five-ray control (`2.2054127500`), and its centre cycle has about
`10.8050557°` cumulative backward travel while advancing by a net `72°`.
The six-ray candidate also backtracks, by about `0.9329676°` per net `60°` cycle.
There is no demonstrated odd/even rule or global theorem requiring spikes.

## Infinite spikes and the large-number-of-rays limit

The [theory summary](star-spike-structure/THEORY.md) and
[optimal-limit study](star-spike-structure/OPTIMAL_LIMIT.md) distinguish:

- finite piecewise-analytic motions, whose true boundaries have finite analytic decompositions;
- admissible motions with infinitely many sharp tips but boundary dimension 1;
- admissible motions with a higher-dimensional fractal boundary patch.

All three classes can approach the area infimum arbitrarily closely. Whether
an exact minimizer exists for a fixed ray count, and whether it must have
infinitely many tips, remains unresolved. Finite numerical experiments do not
settle that question.

For equally spaced unit rays, however, we give a direct analytic proof that
the full-turn area infimum tends to the unit-disk area, even allowing arbitrary
continuous translation and angular backtracking:

$$
\pi-2\pi\delta-\frac{16\pi^2}{n\delta}\le A_n\le\pi,
\qquad 0<\delta<\frac12,
\qquad \lim_{n\to\infty}A_n=\pi.
$$

The proof also gives disk convergence of near-optimal actual swept sets after
aligning their initial centres. It does not rely on Hausdorff density implying
area convergence. See the [complete proof, with English summary](star-spike-structure/LARGE_N_LIMIT.md).

## Earlier three-ray analytic calculation and certified baseline

The historical calculations below are retained for their stronger analytic
evaluation and certificate information. The current, smaller numerical
candidate is `multi-shape-envelope-search/retained/rays3.json`; the historical
interval certificate does **not** certify that new candidate.

For the stored, interval-checked three-ray baseline visibility cycle, the
analytic Green area is

$$
A \approx 1.76753704120413847422.
$$

This is below the $1.7678$ benchmark that motivated the computation by about $2.63\times10^{-4}$. It is a **candidate upper-bound construction**, not a proof of the global minimum; the precise certification scope is stated below.

### Historical three-ray analytic candidate (not interval-certified)

After the certified seed was prepared, a larger local search was run in which both the
centre path and the orientation timing were variables. The best checked exploratory
candidate at that stage was
[`data/candidate_m96_joint_center5_r1em5.json`](data/candidate_m96_joint_center5_r1em5.json),
with analytic fixed-topology Green area

$$
\boxed{A_{\mathrm{exp}}\approx1.767514234295329}.
$$

Relative to the certified seed centre value, this is an improvement of

$$
1.76753704120413847422-1.7675142342953292
\approx \boxed{0.000022806908809}.
$$

![Certified seed and exploratory boundary comparison](figures/exploratory-boundary-comparison.png)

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
[`results/exploratory_best_summary.json`](results/exploratory_best_summary.json).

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

See [Technical method](docs/TECHNICAL.md) for the derivation.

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
  candidate_m96_joint_center5_r1em5.json historical analytic centre/timing candidate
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
  rotation-player.html                   current six-shape standalone player
  legacy-rotation-player.html            former public four-ray-count player
  current-constructions.json             current candidate paths, areas and hashes
  figures/n3.png ... n6.png              matching four-panel sweep figures
  n3/ ... n6/                             historical normalized candidates and results
multi-shape-envelope-search/              current joint search and portable evaluator
n4-envelope-search/                       improved cross and fold-aware search
star-spike-structure/                     spike searches, theory proofs and tests
docs/history/                            previous README text, figures and builder fixes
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

The [`regular-stars/`](regular-stars/README.md) module links the current trajectories
and matching figures, the standalone player, portable checks and video renderer.
The old `n3/` through `n6/` data remain as historical baselines, including the
unchanged exact secondary cross certificate `A <= 2.019158376766653 < 2.02`.

For the current numerical and theory tests, install `research-requirements.txt`
and follow the module's reproduction commands. The original root
`requirements.txt` and analytic-verification workflow remain dedicated to the
historical three-ray certificate.

## License

This repository is released under the [MIT License](LICENSE).
