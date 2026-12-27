# Proofs and motion data · [中文](README.zh-CN.md)

[Results table](../../README.md) · [Run the software](../README.md) · [Interactive motions](https://hzyhhzy.github.io/regular-star-sweeps/regular-star-sweeps.html)

This is a reading guide to the Chinese proofs. From this directory, run `python verify_all.py` with Python 3.11+ and the standard library. It replays the finite calculations behind the headline bounds and checks the correspondence with the published HTML and [result index](../current-constructions.json). The analytic steps require mathematical review. The code does not formalize those steps.

## The problem

Write $W$ for the union of all positions of a rigid star, and $A_n$ for the infimum of its planar area. At time $t$ the arms are the segments

$$
c(t)+r\exp(i(\theta(t)+2\pi j/n)),\quad
0\le r\le1,\quad 0\le j<n,\quad j\in\mathbb Z.
$$

Both $c$ and the real-valued lift $\theta$ are continuous on $[0,1]$, with $\theta(1)-\theta(0)=2\pi$. There is no restriction on speed, rectifiability, backtracking or endpoint displacement. Our constructions close the centre path after a gain of $2\pi/n$. A static choice of one pose for each angle need not admit a continuous traversal.

## Lower bounds and the disk limit

| Note | Argument and conclusion |
|---|---|
| [Common disk intersection](core-bound.md) | A missed point that remains within reach of every centre must stay between the same two material arms. All such points lie inside the convex hull of the centre path. Bounding their diameter bounds their area. |
| [Three rays](lower-triod.md) | Follow three missed points spaced by 120° until the first reaches the unit circle. The other two confine the new centre to a circular segment. This forces the sum of squared initial covered radii to be at least $2/3$. Polar integration gives $2\pi/9$. |
| [Line sections](sections.md) | For a cross, points missed in opposite quadrants have separation at least 1. Each unit disk centred on the path contains at least one unit of swept area. |
| [Cross lower bound](cross-lower.md) | Split at centre-path diameter $18/25$. The large-diameter case uses disjoint half-planes and area-preserving translations. [Rational interval check](cross-lower.py) covers every axis direction and gives a combined bound of $6/5$. |
| [Radial matchings](radial-bounds.md) | For five through eight rays, pair angular bins and integrate over all offsets. The [checker](verify_radial.py) uses [permutations](proofs/radial-match.json) as witnesses. It needs no optimality guarantee from the numerical assignment algorithm. |
| [Asymptotic order and shape](asymptotics.md) | At the first time a centre has moved a prescribed distance, missed directions satisfy a sine inequality. Integrating at the two ends of a diameter gives $A_n\ge\pi-207/n$. A centre rotating in the opposite direction gives a deficit of order $1/n$. |
| [Circular paths](circle-family.md) | For $c(\theta)=(b/n)e^{-in\theta}$, the unique best **fixed** parameter to first order is $b_*=\sqrt{1+\pi^2/4}$. [Numerical quadrature](circle.py) illustrates the expansion below. |

$$
C_n(b_*)=\pi-\frac{2\pi}{n}+
             \frac{3\pi+\pi^3/12}{n^2}+o(n^{-2}).
$$

Here $C_n$ denotes area in this family. The formula supplies an upper bound for $A_n$. No matching first-order lower bound for unrestricted motion is known in this project.

## Upper bounds for specific paths

For [3](proofs/b3.json), [5](proofs/a5.json), [6](proofs/a6.json), [7](proofs/a7.json) and [8](proofs/a8.json) rays, each row `[x,y,f]` is an integer triple in units of $1/T$, with $T=10^{15}$. The centre is $(x+iy)/T$ and the orientation is $2\pi f/(Tn(n+1))$. Append the first centre rotated clockwise by $2\pi/(n+1)$ at orientation $2\pi/(n(n+1))$. Interpolate centre and angle linearly. Repeat this pattern with the same rotation of the centre and the same positive increment of the lifted angle for each sector. There are $n+1$ sectors per loop.

The [integer enclosure argument](proof-method.md) bounds the deviation from chords between poses, including trigonometric and rounding errors. The [checker](verify.py) verifies simplicity, an interior seed and separation of every enlarged cell from the polygon boundary. It computes the polygon area exactly with the shoelace formula. This certifies coverage of the entire time interval. The difference between the cover and the sweep can be positive.

### The cross

1. **Relaxation.** Replace a slide by the rectangle swept by the transverse bar and the common part of the sliding bar. The [two-colour projection argument](relax.md) realizes any such path with arbitrarily small extra area. The [cover proof](wcert.md) checks [58 knots and a 12,703-vertex polygon](proofs/wfold2.json) using [verify_wings.py](verify_wings.py).
2. **One fully specified motion.** [Binary projection trees](dyadic-proof.md) replace the motion within each small cell by turns at either end and slides along the supporting line. [verify_recipe.py](verify_recipe.py) checks the cover with extra clearance, then bounds the cost of the exposed tips by a rational recurrence. The nine depths in `PREVIEW` give a finite path of area at most **2.00849199531390754066005**. Its count of turning slots has 483,581 decimal digits. [Existence and playback](cross-existence.md) explains how to address this path without expanding the tree.
3. **Why the tips matter.** [verify_strip.py](verify_strip.py) clips the common polygon to the possible height of a horizontal bar. The available width is less than 1.953. The [Kakeya connection](kakeya.md) uses protrusions in a whole interval of directions to build a compact set of area below 0.004811 containing a unit segment in every direction.
4. **Comparisons.** The [strictly increasing path](proofs/mono0.json) has zero slide widths and strictly increasing knot angles. A [directly listed path](finite-proof.md) gives a separate bound below 2.011276 using [body3](proofs/body3.json) and [exact unions](verify_finite.py). The [free-arc calculation](free-arcs.md) assumes that the relevant boundary pieces remain exposed under variation. It gives a local condition only.

### Independent checks

Run in this directory. Only the last command is expensive. It checks an alternative construction and is outside `verify_all.py`.

```sh
python verify.py proofs/b3.json proofs/a5.json proofs/a6.json proofs/a7.json proofs/a8.json
python verify_recipe.py
python verify_strip.py
python verify_wings.py proofs/mono0.json
python cross-lower.py
python verify_radial.py
python verify_finite.py proofs/body3.json -j 4
```

The two solid outlines in `proofs/*-display.json` are rendering assets. Their source paths use the original numerical conventions. The [player checks](check_rays.py) and [control tests](test_ui.mjs) exercise the renderer separately from certification.
