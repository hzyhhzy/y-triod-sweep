# Many unit rays: the optimal swept area tends to pi

> [Sharper bounds and convergence in shape](../regular-stars/research/asymptotics.md) · [更新后的渐近阶与形状收敛证明](../regular-stars/research/asymptotics.md)

2026-09-08. 本文给出直接的解析证明，不依赖数值优化、边界采样、有限分段、
角度单调性、中心闭合或空间对称性。不声称此证明具有文献优先权。

## 1. 精确结论与问题定义

设 n≥3 根长度为 1 的线段等角分布、共享一个端点：

$$
S_n=\bigcup_{k=0}^{n-1}\{r e^{2\pi i k/n}:0\le r\le1\}.
$$

允许任意连续中心路径 c 和连续提升角 theta，时间区间为 [0,1]，要求
theta(1)-theta(0)=2 pi；中间可以停转、倒转、无限次切换，也不限制路程。
其实际扫掠为紧集

$$
W=\{c(t)+r e^{i(\theta(t)+2\pi k/n)}:
0\le t,r\le1,\ 0\le k<n\}.
$$

以二维 Lebesgue 测度记面积，定义

$$
A_n=\inf_{(c,\theta)}|W|.
$$

这里用下确界，不预设某个最优运动存在。

**定理：**

$$
\boxed{\lim_{n\to\infty}A_n=\pi.}
$$

更具体地，对每个 0&lt;delta&lt;1/2 都有

$$
\boxed{\pi-2\pi\delta-\frac{16\pi^2}{n\delta}\ \le A_n\le\pi.}
\tag{1}
$$

下界若为负数，可替换为 0。取 delta=sqrt(8 pi/n)，对 n&gt;32 pi 得到

$$
0\le\pi-A_n\le \frac{8\sqrt{2}\,\pi^{3/2}}{\sqrt n}.
\tag{2}
$$

常数没有优化；这只是一个统一的收敛速度上界，不声称真实误差为
Theta(n^(-1/2))，更不是适合比较 n=3、4、5、6 候选的精细下界。

同一个结论也适用于额外要求提升角单调的子问题：下界对所有连续运动成立，
而固定中心的单调旋转给出上界 pi。

## 2. 为什么“射线变密，所以面积趋于圆盘面积”还不是证明

每个静止的有限 S_n 都只有零面积，但它与单位圆盘的 Hausdorff 距离趋于 0。
因此 Hausdorff 稠密性本身不保证面积收敛。也不能把“扫掠包含某一姿态的
整个凸包”当作前提；下面的证明完全不作这个假设。

真正有效的是下面的事实：**在一段连续运动中，一个点如果始终没有碰到射线，
它的相对方向就不能跨越相邻射线之间的角间隙。**

## 3. 先取运动的一个“小幅首次离开”片段

平移、旋转坐标，使 c(0)=0、theta(0)=0。固定 0&lt;delta&lt;1/2。
由于提升角最终为 2 pi，存在第一个时刻 tau，使

$$
\max\{|c(\tau)|,\ |\theta(\tau)|\}=\delta.
$$

在整个 [0,tau] 上均有 |c(t)|&lt;=delta、|theta(t)|&lt;=delta。
记终点平移和提升角为 d=c(tau)、a=theta(tau)，则

$$
\max\{|d|,|a|\}=\delta.
\tag{3}
$$

只研究环形测试区域

$$
\Omega_\delta=\{p:\delta<|p|<1-\delta\}.
$$

对其中任意 p，在这个时间片段内都有

$$
0<|p-c(t)|<1.
$$

所以 p 始终位于臂长覆盖半径之内，并且绝不会与公共中心重合。
这里排除小内圆是为了避免相对方向无定义，不是说实际扫掠一定有这个孔。

## 4. 未覆盖点的相对方向只能留在同一个角间隙

令 h=2 pi/n。对 p 不在 W 中，定义连续相对提升角

$$
\beta_p(t)=\arg p+\operatorname{Arg}(1-c(t)/p)-\theta(t).
$$

其中第二项使用主值。因为 |c(t)/p|&lt;1，复数 1-c(t)/p 的实部始终为正，
该主值在整个片段上连续，不会跳过 2 pi 分支切口。

因为 p 始终在距离中心小于 1 的位置，若 beta_p(t) 等于 h 的整数倍，
p 就在某根实际射线上。故未覆盖点必须满足

$$
\beta_p(t)\notin h\mathbb Z.
$$

连续函数不能从实数轴上一个角间隙跳入另一个角间隙。因此

$$
|F_{d,a}(p)|<h,\qquad
F_{d,a}(p):=\operatorname{Arg}(1-d/p)-a.
\tag{4}
$$

这里不需要 beta 单调，更不需要 theta 单调。

## 5. 把方向限制变成一个二次多项式的窄带

写 p=x+iy，定义

$$
P_{d,a}(p)
=\operatorname{Im}\!\left(e^{-ia}(p-d)\overline p\right)
=A(x^2+y^2)+b_x x+b_y y,
\tag{5}
$$

其中

$$
A=-\sin a,\qquad
(b_x,b_y)=
\bigl(-\operatorname{Im}(e^{-ia}d),
       \operatorname{Re}(e^{-ia}d)\bigr),\qquad |b|=|d|.
$$

由 (4)，以及 |p|&lt;1、|p-d|&lt;1，

$$
|P_{d,a}(p)|
=|p|\,|p-d|\,|\sin F_{d,a}(p)|<h.
\tag{6}
$$

于是

$$
\Omega_\delta\setminus W
\subset\{p:|p|<1,\ |P_{d,a}(p)|\le h\}.
\tag{7}
$$

这一步只控制未覆盖点；没有假设整个窄带都未覆盖。

### 窄带面积引理

在 (3) 的条件下，右侧集合面积至多 8 pi h/delta。

**情形 I：|A|&gt;=delta/4。**

完成平方：

$$
P=A\left|p+\frac b{2A}\right|^2-\frac{|b|^2}{4A}.
$$

这里把复数 p 视为二维实向量。整个平面内 |P|&lt;=h 的集合是圆环或圆盘，
对应的半径平方区间长度至多 2h/|A|。因此其面积至多

$$
\frac{2\pi h}{|A|}\le\frac{8\pi h}{\delta}.
$$

再与单位圆盘相交只会缩小面积。

**情形 II：|A|&lt;delta/4。**

如果 |a|=delta，则 |sin a|=sin delta&gt;delta/4，与本情形矛盾。
结合 (3)，必有 |d|=|b|=delta。

旋转坐标使线性部分为 delta y，于是

$$
P=A(x^2+y^2)+\delta y,\qquad
\frac{\partial P}{\partial y}=\delta+2Ay>\delta/2
\quad (|y|\le1).
$$

固定 x，在单位圆盘的竖直截线上，P 严格递增，所以 |P|&lt;=h 的截线长度
至多 4h/delta。x 的总范围长度至多 2，由 Fubini 定理，面积至多

$$
\frac{8h}{\delta}\le\frac{8\pi h}{\delta}.
$$

两种情形都得到同一个统一上界。特别地，平移与旋转不能同时让这个多项式
退化为零，因为终点姿态必须满足 (3)。

## 6. 得到面积下界和极限

测试环面积为

$$
|\Omega_\delta|
=\pi\bigl((1-\delta)^2-\delta^2\bigr)
=\pi(1-2\delta).
$$

用 (7) 和窄带引理，即得对任意允许运动

$$
|W|\ge\pi(1-2\delta)-\frac{8\pi h}{\delta}
=\pi-2\pi\delta-\frac{16\pi^2}{n\delta}.
$$

取下确界，得到 (1) 的下界。上界来自固定中心转满一圈，其扫掠正好是单位圆盘。

固定 delta，让 n 趋于无穷，再令 delta 趋于零：

$$
\pi\ge\limsup A_n\ge\liminf A_n\ge\pi.
$$

证明完成。整个论证没有预设最优解存在，也没有对各个 n 的最优路径做紧性假设。

## 7. 对“区域趋于圆盘”的进一步结论

证明实际上给出了初始单位圆盘 D_0 中的未覆盖面积界：

$$
|D_0\setminus W|
\le \eta_n(\delta),\qquad
\eta_n(\delta)=2\pi\delta+\frac{16\pi^2}{n\delta}.
\tag{8}
$$

而且同一界对以路径上任意中心 c(t) 为圆心的单位圆盘 D_t 都成立。
理由是 theta(0) 与 theta(1) 相差 2 pi，对任意 theta(t)，至少与其中一个
端点相差不小于 pi。从该 t 沿原路径正向或反向走到那个端点，
仍可取上述首次离开片段。证明只要求提升角变化的绝对值最终大于 delta。
子片段的扫掠包含在原 W 中，因此得到同一未覆盖面积界。

现在选任意一列近最优运动，满足

$$
|W_n|\le A_n+\varepsilon_n,\qquad\varepsilon_n\to0.
$$

取 delta=sqrt(8 pi/n)，简记 eta_n=8 sqrt(2) pi^(3/2)/sqrt(n)。
由于 A_n&lt;=pi，

$$
|W_n\mathbin{\triangle}D_0|
=|W_n|-\pi+2|D_0\setminus W_n|
\le\varepsilon_n+2\eta_n\to0.
$$

因此，**将初始中心对齐后，近最优扫掠在面积／对称差意义下趋于单位圆盘。**

还可以进一步证明 Hausdorff 收敛。对路径上每个中心，

$$
|D_0\cup D_t|\le |W_n|+2\eta_n
\le\pi+\varepsilon_n+2\eta_n.
$$

两个单位圆盘的圆心只要相距一个固定正数，其并面积就比 pi 大一个固定正数。
形式上，圆心距 s 在 [0,2] 时并面积为

$$
U(s)=2\pi-2\arccos(s/2)+\frac{s}{2}\sqrt{4-s^2},
$$

U(0)=pi，且 U'(s)=sqrt(4-s^2)&gt;0；s&gt;=2 时并面积为 2 pi。
所以中心路径的最大离初始点距离 D_n=sup_t|c_n(t)-c_n(0)| 必趋于 0。

所有扫掠点都在初始圆盘的 D_n 邻域里；反过来，初始的 S_n 已在 W_n 中，
圆盘内任意点距 S_n 至多 sin(pi/n)。故

$$
d_H(W_n,D_0)\le\max\{D_n,\sin(\pi/n)\}\to0.
$$

这不意味着每个有限 n 的边界都是圆、光滑或没有尖刺；尖刺仍可在趋零尺度上存在。
这里的形状收敛对象是实际扫掠集合 W_n，不是任意附加远处零面积装饰的包含区域，
也没有断言它的拓扑边界必须在 Hausdorff 意义下趋于圆周。

## 8. 限制、推广与不能误读之处

- 上述“趋于 pi”指面积下确界或近最优运动。任意乱走的可行运动可能扫出远大于
  pi 的面积，当然不必趋于 pi。
- 关键不只是射线数量，而是方向变密。若不等角分布，但最大相邻方向间隙
  h_n 趋于 0，同样的证明给出
  |W|&gt;=pi-2 pi delta-8 pi h_n/delta，仍然趋于 pi。
- 每臂长为 R 时整体缩放，面积极限为 pi R^2。
- 证明用于完整刚性星形的连续运动；不允许删掉射线的部分点。
  若只要求每个角度独立放一个姿态、中心可以不连续跳跃，本证明不适用。
- 不需要假设 A_n 随 n 逐项单调。n 整除 m 时 S_n 包含于 S_m，故 A_n&lt;=A_m；
  相邻整数的单调性不是本证明的前提或结论。
- 这个大 n 定理不解决任何固定 n 的精确最优值，也不解决固定 n 最优解是否
  存在、是否有无限尖刺或分形边界。

## English summary

For equally spaced, intact, unit-length rays sharing one endpoint, let A_n be
the infimum of the area swept during any continuous rigid motion whose lifted
orientation changes by 2 pi. Then A_n tends to pi, even allowing backtracking
and arbitrary continuous centre paths.

The proof stops the motion at its first displacement of size delta in
translation/orientation. A missed point in an annulus must keep its relative
direction inside one angular gap. This confines missed points to a sublevel
band of an isotropic quadratic polynomial. An elementary annulus/slicing
bound gives (1), uniformly over all motions. No numerical geometry or global
optimizer existence is used. Near-minimizing swept sets, after aligning their
initial centres, converge to the unit disk both in symmetric-difference area
and in Hausdorff distance.

Algebraic and numerical sanity checks are in [test_large_n.py](test_large_n.py).
They help catch implementation/sign errors; the proof above, not the tests,
establishes the theorem. A machine-formalized proof is not claimed.

Run from the workspace root:

    python star-spike-structure/test_large_n.py

The five checks cover exact symbolic polynomial identities, the optimized
bound and disk-union derivative, both band-estimate cases, and actual
ray-point intersection witnesses for oscillatory, nonmonotone test paths.
