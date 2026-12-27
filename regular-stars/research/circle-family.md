# 反向圆周运动的精确积分与最佳一阶系数

固定 $b\ge0$，设 $\theta$ 从 0 连续增到 $2\pi$，
中心为 $c(\theta)=(b/n)e^{-in\theta}$。其面积记为 $C_n(b)$。
以下结论只要求 $n>2b$，因而适用于任意固定 b 的渐近分析。

**定理**　这一运动族满足

$$
\max_{b\ge0}\lim_{n\to\infty} n(\pi-C_n(b))=2\pi .
$$

等号唯一发生在 $b_*=\sqrt{1+\pi^2/4}$。特别地，全问题有
$\liminf_{n\to\infty}n(\pi-A_n)\ge2\pi$。
没有在这里假设任意运动也受同一个一阶常数限制。

## 1. 圆周截面

记 $B=b/n$。各臂扫过完全相同的集合，且半径 $1-B$ 的原点圆盘
被完全覆盖，见[公共交集引理](core-bound.md)的闭合周期推论。
在外层 $1-B<\rho<1+B$，写
$\rho=\rho(t)=\sqrt{1+2B\cos t+B^2}$，其中 $0<t<\pi$。
对单臂取相位 $x=(n+1)\theta\bmod 2\pi\in[-\pi,\pi]$。
中心在半径 $\rho$ 的圆内，臂与该圆相交当且仅当端点模长不小于 $\rho$，
也就是 $|x|\le t$。交点唯一，其极角为

$$
\phi=\theta-\arcsin((B/\rho)\sin x).
$$

故在一个旋转对称扇区的放大角坐标中，像是奇连续函数
$v_n(x,t)=x-(n+1)\arcsin((B/\rho(t))\sin x)$
在 $[-t,t]$ 上的值域。其余扇区是该像的等间隔旋转副本。
圆周上被覆盖的总角长因此恰为 $2M_n(t)$，其中

$$
M_n(t)=\min\{\pi,\max_{0\le x\le t}|v_n(x,t)|\}.
$$

用 $\rho\,d\rho=-B\sin t\,dt$ 积分，得到对连续扫掠的精确公式

$$
C_n(b)=\pi(1-B)^2+2B\int_0^\pi M_n(t)\sin t\,dt.
$$

即使某些方向出现多次重合，也只计一次。$b=0$ 时直接有 $C_n(0)=\pi$。

## 2. 一阶最优性

固定 b 时 $v_n(x,t)=x-b\sin x+O_b(1/n)$ 一致成立，故

$$
n(\pi-C_n(b))\longrightarrow 2bG(b),\qquad
 G(b)=\pi-\int_0^\pi \min\{\pi,M(b,t)\}\sin t\,dt,
 \quad M(b,t)=\max_{0\le x\le t}|x-b\sin x|.
$$

当 $M(b,t)$ 对所有 t 均不超过 $\pi$ 时，可去掉截断。
因为 M 关于 b 是一族仿射函数的上确界，所以此时 G 落在去截断后得到的凹函数上。
若某处 $M>\pi$，必有 $b\sin x-x>\pi$，且可选 $0<x\le\pi/2$，
因为把 $x>\pi/2$ 换成 $\pi-x$ 只会增加这个量。
此时整个后半区间 $t\ge\pi/2$ 的截断值都是 $\pi$，从而 $G(b)\le0$。

令 $a=\arctan(\pi/2)$，于是 $b_*\cos a=1,\ b_*\sin a=\pi/2$。
在 $b_*$ 处，函数 $x-b_*\sin x$ 先减后增，在 $a$ 取最小，
到 $\pi-a$ 时回到该最小值的相反数。因此

$$
M(b_*,t)=
 \begin{cases}
  b_*\sin t-t,&0\le t\le a,\\
  \pi/2-a,&a\le t\le\pi-a,\\
  t-b_*\sin t,&\pi-a\le t\le\pi.
 \end{cases}
$$

首尾积分配对得到 $G(b_*)=2\sin a$。
对任意 b，以这三段当时取得最大值的同一自变量和同一正负号作下界，
得到 $M(b,t)\ge M(b_*,t)+(b-b_*)m(t)$，其中 m 在三段分别为
$\sin t,\sin a,-\sin t$。由
$\int_0^\pi m(t)\sin t\,dt=2\sin a\cos a$，
未截断情形下

$$
2bG(b)\le4b\sin a\,(2-b/b_*)
        =2\pi\,[1-(b/b_*-1)^2].
$$

截断起作用时 $G\le0$ 已单独处理，故定理成立。

## 3. 此显式运动的二阶展开

在 $b=b_*$ 处，一致地

$$
v_n(x,t)=x-b\sin x-\frac{b}{n}(1-b\cos t)\sin x+O(n^{-2}).
$$

对几乎处处的 t，极大值的自变量和取绝对值的符号都是唯一的，且 $M<\pi$。
在紧区间上，若连续函数具有唯一最大点，则最大值的一阶变化等于扰动函数
在该点的值。这可通过取最大点的收敛子列，分别用新旧最大点作上下界得到。
由于截断和最大值运算对一致范数都是 1-Lipschitz，
$n(M_n(t)-M(b,t))$ 一致有界，故可用支配收敛定理逐项积分。
由

$$
\int_0^\pi m(t)(1-b\cos t)\sin t\,dt
 =2\sin a\cos a-\frac{2b}3\sin^3a
$$

得到

$$
C_n(b_*)=\pi-\frac{2\pi}{n}
              +\frac{3\pi+\pi^3/12}{n^2}+o(n^{-2}).
$$

于是对所有运动的面积下确界有
$A_n\le\pi-2\pi/n+(3\pi+\pi^3/12)/n^2+o(n^{-2})$。
