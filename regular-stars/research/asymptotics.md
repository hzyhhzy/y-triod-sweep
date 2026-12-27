# 单位臂长等角星形旋转问题的渐近阶

这里的 $A_n$ 指所有连续完整旋转的扫掠面积的**下确界**。允许提升角回转，
不要求中心路径闭合，也不要求轨迹可求长。始末提升角相差 $2\pi$。
记 $h=2\pi/n$，$n\ge3$。下面的论证给出

$$
\frac{\pi n}{(n+2)^2}\ \le\ \pi-A_n
  \ \le\ \frac{16\pi^2}{\sqrt3}\,h+\pi\sin^2(h/2).
$$

因此 $\pi-A_n=\Theta(1/n)$。下文第 3 节进一步给出简洁的统一界

$$
\max\{2\pi/9,\ \pi-207/n\}\ \le A_n\le
 \pi\left(1-\frac{n}{(n+2)^2}\right) \quad(n\ge3).
$$

小 n 的更强下界见[三到八射线定量界](radial-bounds.md)。
下面也证明任何扫掠面积不超过 $\pi$ 的运动，其中心轨迹的直径均为 $O(1/n)$
（当 $n$ 足够大）。所有常数与轨迹无关。

## 1. 任意连续运动的下界

沿用 [公共圆盘交集引理](core-bound.md) 的记号。中心轨迹直径为 $D$，
取相距 $D$ 的两个中心，令 $d=\min(D,1)$。以其中任意一个为原点，
考虑单位圆盘。若 $D<1$，半径 $1-D$ 的内圆盘属于全部单位圆盘的交集。
上述引理给出这个内圆盘内漏点的总面积至多 $\pi\sin^2(h/2)$。
两个内圆盘中的漏点并在一起仍满足同一上界。

考虑外环中半径 $r=1-\rho$ 的圆周，其中 $0<\rho<d$。
从所选原点对应时刻朝另一端时刻行进（可按时间反向），
到中心第一次离原点 $\rho$ 为止。该过程中整个圆周与运动中心的距离都不超过 1。
设最后的中心为 $\rho e^{i\gamma}$，提升角变化为 $a$。

若 $p=r e^{i\phi}$ 未被扫过，则 $p$ 相对于运动中心的方向在随动坐标下
始终位于同一开扇区。因此初末两个相对方向的差在模 $2\pi$ 下有绝对值
小于 $h$ 的代表元。取正弦并使用 $|p-\rho e^{i\gamma}|\le1$，有

$$
\left|\operatorname{Im}\big(e^{-ia}(p-\rho e^{i\gamma})e^{-i\phi}\big)\right|
 =|\rho\sin(\phi+a-\gamma)-r\sin a|\le h .
$$

这里 $a,\gamma$ 可依赖于 $\rho$，但不依赖于 $\phi$。对任意实数 $b$
和正数 $\eta$，集合 $\{x\in[0,2\pi]:|\sin x-b|\le\eta\}$
的长度至多 $2\pi\min(1,\sqrt{\eta})$。事实上，当 $\eta<1$ 时，
反正弦密度在两端最大，长度为 $2\eta$ 的取值区间贴住端点时原像最长。
此时长度为 $2\arccos(1-2\eta)=4\arcsin\sqrt{\eta}\le2\pi\sqrt{\eta}$。
也可对区间左端点求导以验证最大值。

所以一个外环中的漏点面积至多

$$
\int_0^d (1-\rho)2\pi\min(1,\sqrt{h/\rho})\,d\rho
  \le 4\pi\sqrt{hd}.
$$

两端的两个单位圆盘之并的面积为
$\pi+\int_0^{\min(D,2)}\sqrt{4-x^2}\,dx\ge\pi+\sqrt3\,d$。
扣除漏点就有

$$
|W|\ge\pi+\sqrt3\,d-8\pi\sqrt{hd}-\pi\sin^2(h/2).
$$

对 $\sqrt d$ 配方，即得到开头的下界。若 $|W|\le\pi$，同一二次不等式
给出 $d=O(h)$，因而充分大的 $n$ 有 $D=d=O(h)$。不需要最优解存在。

## 2. 一族可精确计算的运动

用复数表示平面，取 $a=n/(n+2)$，中心为
$c(\theta)=(a/n)e^{-in\theta}$，角度 $\theta$ 从 0 增至 $2\pi$。
由于中心以 $2\pi/n$ 为周期，各臂在整个运动中的像完全相同。
令 $F(r,\theta)=r e^{i\theta}+c(\theta)$。

对于 $a<r\le1$，有

$$
\operatorname{Im}(\overline F F_\theta)
 =r^2-a^2/n-(1-1/n)ar\cos((n+1)\theta)
 \ge (r-a)(r+a/n)>0 .
$$

且 $r>a/n$，故 $F(r,\cdot)$ 绕原点一周，是极角严格递增的简单闭曲线。
雅可比行列式为
$\operatorname{Im}(\overline {F_r}F_\theta)=r-a\cos((n+1)\theta)>0$。
于是沿固定极角，径向距离随 $r$ 严格增加，因为其偏导等于该雅可比行列式
除以 $|F|\,\partial_\theta\arg F$。这些曲线都在端点曲线内。
其余 $0\le r\le a$ 的点满足 $|F|\le a+a/n=1-a/n$，也在端点曲线内。

反向包含也成立。半径 $1-a/n$ 的圆盘由闭合周期的公共圆盘交集引理保证覆盖。
每个极角上，从 $r\downarrow a$ 的极限到 $r=1$ 的整个径向区间，
由上述连续的嵌套极坐标曲线扫过。因此扫掠集等于端点曲线及其内部。
格林公式给出面积

$$
|W|=\frac12\int_0^{2\pi}\operatorname{Im}
       \big(\overline{F(1,\theta)}F_\theta(1,\theta)\big)\,d\theta
 =\pi(1-a^2/n)=\pi\left(1-\frac{n}{(n+2)^2}\right).
$$

这个显式族用于给出渐近阶，固定小 $n$ 时仍可以用更好的构造。

还可以选择 $c(\theta)=(b/n)e^{-in\theta}$，其中 $b=\sqrt{1+\pi^2/4}$，
从而得到 $A_n\le\pi-2\pi/n+O(n^{-2})$，见[反向圆周运动](circle-family.md)。
这并没有给出一般最优运动的一阶常数。

## 3. 改进显式常数

在第 1 节的角长估计中保留反正弦，省去 $1-\rho$ 权重只会放大上界。
令 $c=\pi/3+\sqrt3/2$。两个单位圆盘相并时，在 $0\le d\le1$ 内，
面积比 $\pi$ 至少多 $cd$，因为
$\int_0^d\sqrt{4-x^2}\,dx$ 为凹函数，且在 1 处取值 c。于是

$$
|W|\ge\pi-\pi\sin^2(h/2)-G(d),\qquad
 G(d)=8\int_0^d\arcsin\min(1,\sqrt{h/\rho})\,d\rho-cd .
$$

把 d 放宽到所有非负数。导数 $8\arcsin\min(1,\sqrt{h/d})-c$
在 $d_*=h/\sin^2(c/8)$ 处由正变负。对 $d\ge h$，分部积分给出

$$
G(d)=8d\arcsin\sqrt{h/d}+8\sqrt{h(d-h)}-cd,\qquad
 G(d_*)=8h\cot(c/8).
$$

所以 $\pi-A_n\le16\pi\cot(c/8)/n+\pi^3/n^2$。
对 $n\ge66$，右边小于 $207/n$。例如用
$x=(3.14159/3+1.732/2)/8<c/8$ 及
$\cot(c/8)<(1-x^2/2+x^4/24)/(x-x^3/6)$，以 $\pi<22/7$
代入即可。对 $n\le65$ 有 $\pi<207/n$，用面积非负。
另由[扇区间的漏点距离](radial-bounds.md)得到所有 $n\ge3$ 的统一下界 $2\pi/9$。

## 4. 形状也收敛到单位圆盘

设一列运动满足 $|W_n|-A_n\to0$，中心轨迹直径为 $D_n$。
第 1 节的估计
$\sqrt3\,d_n\le |W_n|-\pi+8\pi\sqrt{hd_n}+\pi\sin^2(h/2)$，
其中 $0\le d_n=\min(1,D_n)\le1$，推出 $D_n\to0$。
若 $|W_n|\le\pi$，还得到 $D_n=O(1/n)$。

令起始中心为原点并简写 $D=D_n<1/2$。扫掠集显然包含原点且落在
半径 $1+D$ 的闭圆盘内。半径 $1-D$ 的闭圆盘则在所有单位圆盘的交集内。
该交集中所有漏点都在中心轨迹的凸包内部，故模长严格小于 D。
因此

$$
\{x:D\le |x|\le1-D\}\ \subseteq\ W_n\ \subseteq\ \{x:|x|\le1+D\}.
$$

与闭单位圆盘的 Hausdorff 距离至多为 D，对称差面积至多为
$4\pi D+\pi D^2$。两者均趋于零。结论约束的是扫掠集合本身，
并不排除中心附近的小孔和边界上的密集细刺，也不控制周长。
