# 证明、证书与运动定义 · [English](README.md)

[总表](../../README.zh-CN.md) · [程序运行指南](../README.zh-CN.md) · [双语播放器](https://hzyhhzy.github.io/regular-star-sweeps/regular-star-sweeps.html)

在本目录运行 `python verify_all.py`，只需 Python 3.11 以上版本的标准库。它复核主表所需的有限计算、单调十字对照和网页数据对应关系。解析部分请对照下列证明阅读。程序没有将纸面论证形式化。

## 问题定义

平面用复数表示。时刻 $t$ 的第 $j$ 根臂由下式给出。

$$
c(t)+r\exp(i(\theta(t)+2\pi j/n)),\quad
0\le r\le1,\quad 0\le j<n,\quad j\in\mathbb Z.
$$

中心 $c$ 和实值提升角 $\theta$ 在 $[0,1]$ 上连续，且 $\theta(1)-\theta(0)=2\pi$。
记所有时刻图形的并集为 $W$，所有允许运动的面积下确界为 $A_n$。
下界不要求路径可求长、中心闭合或角度单调。上界构造额外满足中心在净转 $2\pi/n$ 后闭合。
静态包含问题可以对各角度独立挑选姿态，缺少这里要求的连续路径。

## 下界与渐近行为

| 证明 | 核心步骤 |
|---|---|
| [公共圆盘交集](core-bound.md) | 始终在射程内的漏点必须留在同一个材料扇区，且位于中心轨迹凸包内部。通过直径控制漏点面积。 |
| [三射线的局部阻挡](lower-triod.md) | 跟踪三个方向相隔 120° 的漏点，研究第一点触及单位圆时圆心的位置。三条径向覆盖长度的平方和至少为 $2/3$，极坐标积分给出 $2\pi/9$。 |
| [直线截面与对角象限](sections.md) | 十字对角象限内的两个漏点至少相距 1。任一运动中心的单位圆盘中，至少有面积 1 被扫过。 |
| [十字下界](cross-lower.md) | 以中心轨迹直径 $18/25$ 为分界。大直径时取两个互不重叠的半平面，利用保面积平移配对。[分数区间计算](cross-lower.py)覆盖所有方向，给出 $6/5$。 |
| [五至八射线与一般下界](radial-bounds.md) | 将角区间配对，对每个区间内的全部偏移积分。[验证器](verify_radial.py)只需检查[配对表](proofs/radial-match.json)及相应不等式，无需证明配对最优。 |
| [渐近阶和形状收敛](asymptotics.md) | 在中心首次达到给定位移时约束漏点方向。沿两个直径端点积分得 $A_n\ge\pi-207/n$。反向圆周运动给出同阶的另一侧界。 |
| [反向圆周运动的精确积分](circle-family.md) | 在 $c(\theta)=(b/n)e^{-in\theta}$ 族中，一阶系数最优的固定参数恰为 $b_*=\sqrt{1+\pi^2/4}$。[数值积分程序](circle.py)可对照二阶展开。 |

$$
C_n(b_*)=\pi-\frac{2\pi}{n}+
             \frac{3\pi+\pi^3/12}{n^2}+o(n^{-2}).
$$

这里 $C_n$ 指这一运动族的面积。右式给出 $A_n$ 的上界，尚未证明一般运动的最佳一阶系数。

## 具体路径的上界

[三](proofs/b3.json)、[五](proofs/a5.json)、[六](proofs/a6.json)、[七](proofs/a7.json)、[八](proofs/a8.json)射线的节点为整数 `[x,y,f]`。设 $T=10^{15}$，中心为 $(x+iy)/T$，提升角为 $2\pi f/(Tn(n+1))$。
将首中心顺时针旋转 $2\pi/(n+1)$，配以角度 $2\pi/(n(n+1))$ 作为末节点。
相邻节点间对中心和角度线性插值。每个后继扇区把中心路径再顺时针旋转相同角度，提升角再增加相同的正增量。共 $n+1$ 个扇区为一环。

[整数外包的误差推导](proof-method.md)包括曲线偏离弦段、三角函数和网格取整的误差。
[验证器](verify.py)检查多边形简单性、起点在内部、每个膨胀后的运动单元与边界严格分离，再用鞋带公式精确计算外包面积。全部连续时刻都在覆盖范围内。外包与真实扫掠集之间仍可能有面积差。

### 十字的四个问题

1. **为何能滑动？** [双色投影引理](relax.md)把另一根杆扫过的矩形和滑动杆的公共短段作为辅助图形，再以任意小的额外面积还原完整十字。[外包证明](wcert.md)与[整数验证器](verify_wings.py)对应[58 个节点和 12,703 个顶点](proofs/wfold2.json)。
2. **有限次能做到吗？** [二分递归](dyadic-proof.md)在每个小单元中交替使用两侧的微转与沿杆滑动。[验证程序](verify_recipe.py)检查额外净空和两端外伸的总面积。`PREVIEW` 的九项深度给出**面积不超过 2.00849199531390754066005** 的有限运动。转动段计数有 483,581 位十进制数字，[存在性与播放说明](cross-existence.md)解释如何随机定位。
3. **蓝区外有什么？** [有理数裁剪](verify_strip.py)证明可放置水平横杆的高度带内，蓝区跨度不足 1.953。[与挂谷集的关系](kakeya.md)进一步从外伸部分构造面积小于 0.004811、包含每个方向单位线段的紧集。
4. **有更直接的对照吗？** [禁止回转](proofs/mono0.json)的每个滑动宽度都为零，角度严格递增。[逐节点列出的运动](finite-proof.md)可用 [body3](proofs/body3.json) 和[精确并集程序](verify_finite.py)得到小于 2.011276 的独立上界。[自由弧分析](free-arcs.md)只在暴露边界结构稳定时成立。

### 拆分复核

以下命令在本目录运行。最后一项是另一条路径的独立计算，耗时较长，不属于 `verify_all.py` 的主表校验。

```sh
python verify.py proofs/b3.json proofs/a5.json proofs/a6.json proofs/a7.json proofs/a8.json
python verify_recipe.py
python verify_strip.py
python verify_wings.py proofs/mono0.json
python cross-lower.py
python verify_radial.py
python verify_finite.py proofs/body3.json -j 4
```

`proofs/*-display.json` 中两个实心多边形轮廓只供绘图。对应的原始轨迹沿用数值搜索版本。
[网页数据与公式测试](check_rays.py)和[控件测试](test_ui.mjs)单独检查可视化。
