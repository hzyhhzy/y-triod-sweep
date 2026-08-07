# Technical method · [中文](TECHNICAL.zh-CN.md)

## 1. Reduction to one moving arm

Let $C(\phi)\in\mathbb C$ be the common endpoint and let the three unit arms have directions

$$
e^{i\phi},\quad e^{i(\phi+2\pi/3)},\quad e^{i(\phi+4\pi/3)}.
$$

After reparameterizing the three arms, the complete triod sweep can be written as the image of one arm:

$$
S=\lbrace C(t)+s e^{it}\mid 0\le t\le2\pi,\ 0\le s\le1\rbrace.
$$

The stored candidate specifies $C$ on $[0,\pi/12]$ by 97 control points and linear interpolation. Reflection and rotational symmetry extend it to 2,304 linear pieces over $[0,2\pi]$.

## 2. Critical-value description of the boundary

On one centre-path piece,

$$
C(t)=C(a)+v(t-a),\qquad F(t,s)=C(t)+s u(t),\qquad u(t)=e^{it}.
$$

The Jacobian determinant is

$$
J(t,s)=\det(F_t,F_s)=q(t)-s,
\qquad q(t)=\det(v,u(t)).
$$

The boundary of the image can therefore only use images of the parameter-domain boundary, fold critical values, and knot seams. This gives three source types:

1. Tip curve:
   $$
   P(t)=C(t)+u(t).
   $$

2. Clamped fold envelope:
   $$
   H(t)=C(t)+\operatorname{clamp}(q(t),0,1)u(t).
   $$
   On the genuine fold branch $0<q<1$,
   $$
   H'(t)=2\langle v,u(t)\rangle u(t).
   $$

3. Radial seam $R$: at a knot of $C$, the one-sided velocities can give different clamped values of $q$. The corresponding one-sided $H$ points are joined by a straight segment parallel to $u(t)$.

The data files and scripts use the source label `E` for $H$.

Thus the exact boundary is a finite curvilinear polygon made from $P/H/R$, rather than the many-sided polygon used during early numerical exploration.

## 3. Visibility-cycle discovery

A moderate 18,432-interval ordered-cell union is used once as a topology oracle. Each exposed oracle edge is assigned to its nearest exact $P/H/R$ source. Consecutive labels are grouped, and every switch is refined analytically.

The primary cycle contains 2,188 source arcs with the following switch types:

| Switch type | Count |
|---|---:|
| Transverse analytic root | 712 |
| Continuous $P$ knot | 882 |
| Explicit $R$-knot connection | 312 |
| $H$ knot (208 nonzero exact-decimal seams) | 234 |
| Arbitrary switch on a $P=H$ overlap | 44 |
| Numerically zero adjacent seam | 4 |

The 36,864-interval cross-check contains extra arbitrary subdivisions on $P=H$ overlap loci and two clearly invalid $R$ labels with residual about $0.0943$. After quotienting those artifacts, it recovers the same core cycle. The two analytic Green values differ by $4.86\times10^{-11}$.

The topology oracle is a discovery mechanism only. The committed interval verifier consumes the finite source cycle and does not construct a polygon union.

## 4. Closed-form Green integration

The oriented area is

$$
A=\frac12\oint_{\partial S}\det(z,z')\,dt.
$$

For the tip,

$$
P'=v+i u,
$$

so the Green integrand is a finite combination of constants, $t\sin t$, $t\cos t$, $\sin t$, and $\cos t$.

On the interior envelope branch,

$$
H'=2\langle v,u\rangle u,
$$

and hence

$$
\frac12\det(H,H')
=\langle v,u\rangle\det(C,u),
$$

again an elementary trigonometric expression. At $q=0$ and $q=1$, the verifier splits the interval and uses the appropriate $C$, $H$, or $P$ primitive. A straight seam contributes half the cross product of its endpoints.

No angular quadrature is needed.

## 5. Root and arithmetic certification

Each of the 712 transverse switches solves two real equations

$$
\operatorname{Re}(A(x)-B(y))=0,
\qquad
\operatorname{Im}(A(x)-B(y))=0,
$$

where $A$ and $B$ are two analytic source curves. The verifier:

1. polishes the stored root at 90 decimal digits;
2. selects the fixed clamp branch on the root box;
3. applies a two-dimensional interval Krawczyk operator to a box of radius $2\times10^{-13}$;
4. requires the Krawczyk image to lie strictly inside the original box;
5. evaluates the Green primitives with `mpmath.iv` outward rounding;
6. reconstructs non-root knot parameters exactly, inserts every exact-decimal
   radial connector, and adds a conservative arithmetic allowance.

The published enclosure includes an additional $10^{-12}$ area allowance on
top of the outward-rounded Green calculation and the root-box endpoint bound.

All 712 boxes pass. The resulting enclosure is

$$
[1.76753704047941664323720217908329978246,
  1.767537041928860305202470947650025463674].
$$

## 6. What is and is not proved

Strictly checked, conditional on the stored source cycle:

- existence and uniqueness of every transverse switch in its root box;
- the closed-form Green sum and outward-rounded area interval;
- the seven-decimal rounding $1.7675370$.

Strongly cross-checked but not yet fully interval-formalized:

- global visibility of every selected source arc;
- completeness and cyclic order of the source list;
- absence of an omitted inner boundary.

A fully unconditional computer-assisted proof still needs an interval arrangement or equivalent preimage-count propagation over every critical-value branch. The construction is also only an upper bound on the unknown global minimum.

## 7. Reproducibility and exact-data convention

The decimal numbers in `data/candidate_m96.json` are treated as exact inputs, not uncertain approximations to another hidden path. Running

```bash
python scripts/verify_interval.py
```

reconstructs the symmetric path, certifies the roots, and writes a generated certificate under `results/`.
