# 等角射线的最小旋转扫掠面积 · [English](README.md)

把 $n$ 根长为 1 的线段等角地接在同一个端点，让整个图形在平面上连续转一周，最少要扫过多大面积？公共端点可以平移，标记臂可以停转或回转。重复扫过的地方只计一次。

**本项目>99%由gpt5.6sol完成，总耗时约24小时。**

[打开双语交互页](https://hzyhhzy.github.io/regular-star-sweeps/regular-star-sweeps.html) · [证明与证书](regular-stars/research/README.zh-CN.md) · [复现指南](regular-stars/README.zh-CN.md) · [结果数据](regular-stars/current-constructions.json)

## 三至八射线的上下界

记 $A_n$ 为所有连续运动中，提升角净增 $2\pi$ 时扫掠面积的下确界。下界允许任意连续中心路径，起终点可以不同。表中每个上界都对应一条中心闭合的具体运动。尚未确定各个 $n$ 的精确最小面积，也未证明下确界一定能取到。

| 射线数 | 下界 ≤ $A_n$ | $A_n$ < 严格上界 | 播放器中的运动 | 证书与参数 |
|---:|---:|---:|---|---|
| 3 | $2\pi/9$ | **1.7639916** | 有回转 | [b3](regular-stars/research/proofs/b3.json) |
| 4 | $6/5$ | **2.0084920** | 往复滑动和微小回转 | [wfold2](regular-stars/research/proofs/wfold2.json) · [递归规则](regular-stars/research/dyadic-proof.md) |
| 5 | 1.2657342 | **2.2053341** | 有回转 | [a5](regular-stars/research/proofs/a5.json) |
| 6 | 1.3213257 | **2.3144530** | 有回转 | [a6](regular-stars/research/proofs/a6.json) |
| 7 | 1.3144299 | **2.4237993** | 提升角严格递增 | [a7](regular-stars/research/proofs/a7.json) |
| 8 | 1.3624414 | **2.4960788** | 有回转 | [a8](regular-stars/research/proofs/a8.json) |

[![六组扫掠区域。橙色表示某个时刻的刚体，玫红色标出十字伸出蓝色外包的部分。](regular-stars/figures/current-overview.png)](https://hzyhhzy.github.io/regular-star-sweeps/regular-star-sweeps.html)

蓝色表示外包多边形。四射线图中，**玫红色是伸出蓝区的真实杆端抽样**，为了看清而加粗。橙色表示某一时刻的刚体，灰线表示中心轨迹，十字的灰线则表示滑动中线。各图分别缩放以适应画幅。

### 十字为什么特殊

十字沿一根杆往复滑动时，垂直的另一根杆扫出窄矩形。通过有限层递归安排微小转动，可以让伸出部分大量重叠。初始姿态下左右两端各伸出约 0.06993，但整个运动在蓝区外增加的面积不超过 $2.436\times10^{-8}$。

- [指定的有限运动](regular-stars/research/cross-existence.md)给出**面积 ≤ 2.00849199531390754066005**。换算到每根整杆长 1，面积 **< 0.502123**。
- [任意逼近证明](regular-stars/research/relax.md)给出 $A_4\le 2.00849197095833379836005$。右侧数值是蓝色公共多边形的面积。单靠这个多边形，连水平、竖直放置的十字都容纳不下。
- 另有一条[提升角严格递增的运动](regular-stars/research/proofs/mono0.json)，面积 **< 2.0465542**。允许回转时能否做到小于 2，仍然未知。

播放器默认展示一个中心环，标记臂净转 $360^\circ/n$。重复 $n$ 环恰好转满一周，扫过的集合相同。关闭「单次中心环」可跟踪标记臂转满 360°。十字的全局进度条会跳过大量往返，选择「左侧尖端」或「右侧尖端」可按顺序慢放相邻动作。

## 射线数趋于无穷时

对每个 $n\ge 3$，[一般上下界](regular-stars/research/asymptotics.md)给出

$$
\max\left\lbrace\frac{2\pi}{9},\,\pi-\frac{207}{n}\right\rbrace
\le A_n\le\pi\left(1-\frac{n}{(n+2)^2}\right).
$$

因此 $A_n\to\pi$，且差值 $\pi-A_n=\Theta(1/n)$。对齐初始中心后，趋近最优的扫掠区域也收敛到闭单位圆盘，Hausdorff 距离和对称差面积均趋于零。[反向圆周运动](regular-stars/research/circle-family.md)还能把构造上界改进到 $\pi-2\pi/n+O(n^{-2})$。一般运动的最优一阶系数仍未确定。

[下界证明](regular-stars/research/radial-bounds.md)研究整周运动中始终没有被扫到的点如何互相制约。[挂谷问题笔记](regular-stars/research/kakeya.md)说明如何从十字的外伸部分提取一段方向范围内的线段。这些构造和[尖刺研究](star-spike-structure/OPTIMAL_LIMIT.md)尚不能断言最优解一定有无限多根尖刺。

## 复现与扩展

在仓库根目录运行以下命令。证书计算使用 Python 3.11 或更高版本，轨迹采样使用 Node.js 20 或更高版本。

```sh
python regular-stars/research/verify_all.py
node regular-stars/research/sample.mjs 4 240 --full > cross.csv
```

验证程序只依赖 Python 标准库，用整数和有理数检查连续运动区间中的有限计算。几何论证见[纸面证明](regular-stars/research/README.zh-CN.md)。浮点搜索和画面采样均不参与面积认证。

[单文件网页](regular-stars/rotation-player.html)还保留了外接圆半径为 1 的**实心正三角形**（面积约 2.52749）和**实心正方形**（约 2.86634）。这两项是[数值估计](multi-shape-envelope-search/README.md)。搜索程序、图像与视频生成、历史资料入口见[复现指南](regular-stars/README.zh-CN.md)。

仓库最早研究的是[三射线解析计算](docs/TECHNICAL.zh-CN.md)。早期有条件成立的结果、[九月版本](https://github.com/hzyhhzy/y-triod-sweep/tree/23a2d6e39f0726a77c2d2a93e7021d6b1735dfcc)和[早期收敛证明](star-spike-structure/LARGE_N_LIMIT.md)均可查阅。

[MIT 许可证](LICENSE)
