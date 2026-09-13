# Spikes, finite analytic boundaries, and possible fractal limits

> Integrated into the repository on 2026-09-13. Statements below about leaving the repositories unchanged refer to the original local experimental stage. Current result index: [current-constructions.json](../regular-stars/current-constructions.json).

Research checkpoint: 2026-09-08. Unit arm length throughout. The problem is the **continuous motion of the intact rigid regular star**, with angle backtracking allowed. The original diagnostic study below did not alter the webpage or optimizer candidates. A later update now embeds the new five-ray branch in the local preview only; both GitHub checkouts remain unchanged.

Current theory index: [THEORY.md](THEORY.md). New direct proof that the optimal
swept-area infimum tends to pi as the number of equally spaced unit rays grows:
[LARGE_N_LIMIT.md](LARGE_N_LIMIT.md).

Follow-up focused on the **optimal limit**, including five-ray spike-biased searches,
an infinite-spike total-turning criterion and explicit infinite/fractal boundary
constructions: [OPTIMAL_LIMIT.md](OPTIMAL_LIMIT.md).

## 结论先行

不能把“当前较优方案有尖刺”推成“精确最优解必然是分形”。本轮得到三种不同层次的结论：

| 命题 | 本轮结论 | 依据 |
|---|---|---|
| 网页里当前固定运动的真实扫掠边界，藏着无限层级尖刺 | 可以排除 | 有限段解析运动的扫掠是紧的全局次解析集，边界具有有限解析分解 |
| 任意接近最小面积都必须使用真正的分形边界 | 不成立 | 有限段运动与任意连续运动的面积下确界相同 |
| 精确达到全局最小值的方案一定带尖刺／一定分形 | 未解决 | 尚无全局最优性、最小值达到性或边界必然性的证明 |

前两个解析结论并不是新发现的次解析几何定理，而是本次把标准定理和一个直接的逼近论证应用到本问题。数值尖角定位是诊断，不是经区间算术认证的完整边界拓扑。

## 1. 先把“尖刺”与“分形”说清楚

这里必须区分：

- 细长凸出：肉眼看起来像刺，顶端可能光滑。
- 有限夹角：两条边界弧以非零内角相接；角度可以极小。
- 普通尖点：例如参数曲线 `(x,y)=(t^2,t^3)`，即 `y^2=x^3`，内角为零，但只有两条解析分支。
- 无限层级尖刺：在趋于零的尺度上持续出现新的刺、分叉或振荡，不能用有限解析弧及有限奇异点描述。这才是本轮讨论的“分形尖刺”。

普通尖点的横向宽度可以满足 `w(x) ~ C x^(3/2)`，越放大越尖，却没有不断长出新分支。幂律、零内角、尖刺很多，任一项单独都不证明分形。反过来，维数为 1 也不能单独排除所有无限层级结构；下面使用的是更强的有限解析分解。

## 2. 固定候选没有隐藏无限分形：解析证明

**状态：PROVEN_ANALYTIC（应用标准次解析几何结果）。**

正则星形记为

$$
S_n=\bigcup_{k=0}^{n-1}\{r e^{2\pi i k/n}:0\le r\le1\}.
$$

当前保存的中心与提升角在每个运动区间上均为线性函数。第 `j` 个区间、第 `k` 根射线的真实连续扫掠是下列映射的像：

$$
F_{j,k}(t,r)=c_j+t d_j+r\exp(i(a_j+t b_j+2\pi k/n)),
\qquad (t,r)\in[0,1]^2.
$$

该映射在包含整个闭参数矩形的开邻域上实解析。角度范围有界，因此涉及的是受限解析函数，而不是在全实轴上振荡的正弦函数。其像是紧的全局次解析集。有限个区间、有限根射线的像取并，仍具有该性质；取拓扑边界也保留该性质。

有限解析胞腔分解、补集定理与 Puiseux 局部表示，分别可见 Guillaume Valette 的 [On subanalytic geometry](https://guillaume-valette.u.matinf.uj.edu.pl/images/articles/subanalytic.pdf)，Theorem 1.2.3、Theorem 1.8.8 与 Proposition 1.8.4。由这些标准结果，平面中的这类边界可以分为有限条解析弧和有限个零维胞腔；局部奇异分支可以重新参数化为收敛的解析弧。它没有无限振荡、无限独立尖点积聚或反复生成的新层级。

因此，**即使不把边界离散成多边形，而精确研究这些运动的全部连续姿态，也不会出现隐藏的无限分形**。这不是“画图用了有限多边形”的同义反复。

该论证也适用于有限段多项式、固定有限 Fourier 展开、以及在各闭区间邻域上解析的运动。它不适用于仅在开区间解析、在端点有无限振荡的函数，例如包含 `sin(1/t)` 的某些连续拼接。

关键限制：解析弧的数量依赖具体运动的复杂度，没有给所有不断加密、重新优化的候选一个统一上限。因此，此结论**不排除候选序列的极限是分形**。

## 3. 本轮尖角定位：有限夹角，与运动节点吻合

**状态：NUMERICAL_DIAGNOSTICS。**

本节表格保留的是首次诊断时的旧本地候选，尤其五射线仍是原 64 段无急尖角方案。
后来发现的 12 尖角五射线及其网页更新，见 [理论汇总](THEORY.md) 与
[最优极限研究](OPTIMAL_LIMIT.md)，不要把下表的 0 当作新方案的尖角数。

使用当前网页对应的未加显示余量的源运动，分别计算 `q=64,128,256` 的折叠感知扫掠边界。只检测外轮廓，阈值为凸尖角内角小于 30 度，过滤任一相邻边长不超过 `1e-9` 的顶点，防止极短网格边主导统计。`q` 是每个原运动区间上的边界细分数，不是新增运动自由度。

| 射线数 | 每扇区运动节点 | q=64 / 128 / 256 检出的尖角数 | 对应运动节点端点数 | 可稳定定位尖角的最小内角约值 |
|---|---:|---|---:|---:|
| 3 | 96 | 16 / 16 / 16 | 16 | 0.1776212 度 |
| 4 | 40 | 25 / 25 / 25 | 25 | 0.0308697 度 |
| 5 | 64 | 0 / 0 / 0 | 0 | 未检出小于 30 度的尖角 |
| 6 | 64 | 14 / 14 / 14 | 14 | 16.3423223 度 |

尖角坐标距离某个运动分段节点的射线端点小于 `1e-8`；代表性的最近距离约 `5e-13`。三档加密没有增加该阈值下的尖角数。这个有限尺度统计不保证已找出所有更短、更小的特征，排除无限分形依赖上一节解析证明，而不是靠计数外推。

### 3.1 为什么节点会产生这样的尖角

在一个节点对应的射线端点，设射线单位方向为 `u`，前后两段的端点速度为

$$
V_-=d_-+i b_-u,\qquad V_+=d_++i b_+u.
$$

这里 `d` 是各段中心增量，`b` 是提升角增量；各段采用相同进度时长。局部可以进入扫掠集合的三个一阶方向是：

$$
-u,\qquad -V_-,\qquad V_+.
$$

第一项沿当前射线向内，第二项沿先前的端点轨迹，第三项沿后续轨迹。当三者都挤在一个很窄的角域内，两个相邻扫掠片产生一个窄楔形；若其他姿态没有把它遮盖，它就暴露为外边界尖角。

本轮代表性的 3、6 射线尖角由“射线向内方向”和一侧端点轨迹方向夹出；4 射线尖角由前、后端点轨迹方向夹出。可以直接从保存的节点和角度增量求切线，而不必在放大图中量角。

[tangent_check.py](tangent_check.py) 用 80 位十进制工作精度重新计算上述方向，结果存于 [tangents.json](tangents.json)。三方向最小包含角与独立选择的两边界方向角吻合。**高精度计算方向，并不等于已认证全局边界分支的选择**；本次没有做区间拓扑证书。

这些代表性尖角的开口非零。若两侧确为检测到的正则边界弧，沿角平分线距顶点 `x` 处的局部宽度满足

$$
\frac{w(x)}{x}\longrightarrow 2\tan(\alpha/2),\qquad x\to0^+.
$$

对上述十字尖角，该极限约为 **0.000538778**。这说明它可以非常细，但局部是一条有限夹角的楔形，而不是因分辨率不足藏着无限支刺。此式是局部渐近式，不能随意用在远离尖端的位置。

“节点造成”不等于“渲染画错”：这些节点定义的分段运动本身就是有效连续运动，其扫掠确实可以带这种角。它也不证明最优运动一定需要这些节点；改变运动类别或平滑节点可能改变角与面积。

### 3.2 折叠包络不自动等于外边界

对一根射线 `F(t,r)=c(t)+r u(t)`，`u=e^(i theta)`，Jacobian 为

$$
\det(F_t,F_r)=\det(c',u)-r\theta'.
$$

在 `theta'` 非零时，候选折叠曲线满足 `r=det(c',u)/theta'`，并须落在 `[0,1]`。临界值可能被同一根射线的其他姿态、或其他射线覆盖，不能直接算作外轮廓。甚至一个一般的内部 Whitney 尖点可以位于扫掠集合内部。

对于本轮所有固定 PL 候选，程序在开运动区间内没有找到满足 `0<r<1` 的上述普通内部包络尖点候选；检出的外部急尖角位于运动节点。程序是数值诊断，不能把“没有枚举到某类候选”升级为全局最优边界定理。

## 4. 极细数值裂缝会制造假的“周长增长”

固定精度布尔并集使用 `1e-12` 网格。有时产生几乎零宽、但很长的内部裂缝。三档精度下：

| 射线数 | q=64 的含内孔总边长 | q=128 | q=256 | 对应真实外轮廓数值长度附近 |
|---|---:|---:|---:|---:|
| 3 | 9.755268 | 9.755268 | 10.060063 | 9.454592 |
| 4 | 14.827681 | 12.944985 | 15.580759 | 12.944985 |
| 5 | 10.238466 | 10.422272 | 10.422272 | 9.962756 |
| 6 | 10.882280 | 11.168742 | 10.662719 | 10.277267 |

所有这类内孔的总面积最大约 `1.43e-12`。将数值集合仅外扩 `1e-10` 后，这些内孔全部消失，总边长回到稳定的外轮廓值附近。该操作只用于诊断，**没有用修改后的几何替换面积候选或网页**。外轮廓自身三档长度差最大约 `2.2e-7`。

另一个控制实验：把每个运动区间等分插入一个中点，同时等分角度增量。这在数学上保持同一连续运动，不能产生新尖刺。分割前 `q=256` 与分割后 `q=128` 的并集对称差面积都小于 `2.4e-12`，但含伪内孔的总边长仍可改变。因此，粗略盒计数或含内孔周长不宜用于推断这里的分形维数。

## 5. 非分形方案可任意逼近下确界：直接证明

**状态：PROVEN_ANALYTIC。**

设 `a_n` 为全部允许回转的连续刚体运动中，提升角净变化 `2 pi` 时扫掠面积的下确界；此处不强制中心闭合、不强制空间对称，也不设速度上限。设 `a_n^PL` 是只允许有限段线性中心与线性提升角时的下确界，则

$$
\boxed{a_n^{\rm PL}=a_n.}
$$

证明：

1. 由于 PL 运动是连续运动的子类，`a_n <= a_n^PL`。
2. 给定任意 `epsilon>0`，按下确界定义选取一个连续运动 `(c,theta)`，其扫掠 `W` 的面积小于 `a_n+epsilon/2`。
3. `S_n` 与时间区间都紧，故 `W` 紧。令 `W_delta={x: dist(x,W)<=delta}`。由测度从上连续性，`|W_delta| -> |W|`。因此可取 `delta>0` 使 `|W_delta|<|W|+epsilon/2`。
4. 对 `c(t)`、提升角 `theta(t)` 用同一有限分割做线性插值，保留两端精确数值。连续函数在紧区间上一致连续，因此可使

$$
\|\widetilde c-c\|_\infty+\|\widetilde\theta-\theta\|_\infty<\delta.
$$

5. 对每个时刻、每个体内点 `x`，因 `|x|<=1`，

$$
|\widetilde c+e^{i\widetilde\theta}x-c-e^{i\theta}x|
\le |\widetilde c-c|+|\widetilde\theta-\theta|<\delta.
$$

所以新扫掠 `W_tilde` 包含于 `W_delta`，面积小于 `a_n+epsilon`。角度两端未变，仍净转满 `2 pi`；中途回转不影响论证。

由 `epsilon` 任意，得到反向不等式，证明完成。

注意：证明只使用面积的一侧控制 `limsup |W_tilde| <= |W|`，没有错误地假设面积在任意 Hausdorff／一致路径逼近下双侧连续。若原运动中心闭合，端点插值会保持闭合；若另外讨论单调角度子问题，单调函数的线性插值也保持单调。

结合第 2 节，任意给定正的面积容差，都有一个**没有无限分形层级**的连续扫掠方案达到该容差。

这**不证明**：

- 存在一个达到下确界的运动；
- 某个非分形运动恰好达到下确界；
- 所需节点数在 `epsilon -> 0` 时有统一上界；
- 当前 `(n+1)` 重对称搜索空间已经包含全局最优；
- 未来增加自由度时不会出现越来越多的有限尖刺。

有限分段方案的极限仍可能分形。用“非分形方案稠密”来否定这种可能，是另一种逻辑错误。

## 6. 如果讨论的是包含运动的区域，可进一步光滑化

**状态：PROVEN_ANALYTIC；仅指包含区域，不是说原扫掠边界已变光滑。**

对任何紧扫掠 `W` 和任意面积容差，先取足够小的开邻域 `U`，使其面积仅比 `W` 大一个任意小量。选取紧支撑在 `U` 中、在 `W` 的邻域等于 1 的光滑函数 `phi`。取其位于 `(0,1)` 的一个正则值 `tau`，则

$$
D=\{x:\phi(x)>\tau\}
$$

包含 `W`、包含在 `U` 中，并有光滑紧边界。于是相同运动可以在面积任意接近 `|W|`、没有数学尖点的区域中完成。若要求闭区域，可取其闭包，面积不变。

这只在本题没有附加凸性、固定孔数等区域限制时成立。它不保证抹去肉眼可见的所有细长凸出，也不说明原运动实际扫过的集合没有尖角，更不证明精确最优区域光滑。

## 7. 文献与“必然性”的边界

本轮定向检索没有找到完整刚性正则多射线的“精确最优边界必然有无限分形尖刺”定理。

- [Csörnyei–Héra–Laczkovich, Closed sets with the Kakeya property](https://arxiv.org/pdf/1802.00286)：讨论哪些闭集能在任意小面积中完成规定的非平凡运动；其连通情形的限制是直线或圆上的特定集合。该分类不是最优扫掠边界的正则性定理。注意 arXiv 版本的相关分类在 Theorem 1.1；不要照搬不同版本／讨论页的定理编号。
- [Chang–Csörnyei, The Kakeya needle problem and the existence of Besicovitch and Nikodym sets for rectifiable sets](https://arxiv.org/html/1609.01649v3)：其推广含逐时刻删除零一维测度子集等许可，不能作为完整刚性多射线的递归分形构造。
- [MathOverflow 的 crossed-needles 问题](https://mathoverflow.net/questions/425304/kakeya-crossed-needles-problem)直接讨论十字；当前回复不提供最优边界必须分形的证明。

对单根针有利的近乎平行滑动，对于多射线会同时使其他方向的臂横向扫动。例如单位臂十字纯平移的两个完整杆，按重数计算的瞬时面积率是 `2|v_x|+2|v_y|`。这解释了普通单针递归不能不加修改地移植；但它**不是新增并集面积的下界**，因为这些条带可能已经被其他姿态覆盖。

是否产生外部尖角取决于端点轨迹、射线方向、回转及覆盖关系。3 与 5 同为奇数却呈现不同的当前有限候选结构，不能仅凭奇偶性作必然判断。

## 8. 真正检验“优化极限分形”还缺什么

需要增加的是**运动自由度**，而不仅是边界采样精度：

1. 先精确细分原路径作为嵌套基线，再释放新增节点，并允许非单调角度。
2. 在不同初值、不同节点分布、不同空间对称假设下比较，避免把某种离散模板误认为必然几何。
3. 追踪新出现的尖刺是否在独立连续扫掠评价器下仍稳定，以及它们带来的实际面积下降。
4. 研究刺的空间尺度、振幅、数量、角度行程和面积收益是否形成持续的层级规律；任何有限层级仍不能证明无限极限。
5. 要证明“必然”，还须证明某类有限复杂度的方案无法达到最优，并处理最小值是否达到。要证伪精确最优分形，最好构造并证明一个非分形全局最优解。

本轮没有重新优化路径，也没有宣称完成以上极限研究。当前可靠解释是：网页中可识别的尖角是有限运动节点产生的普通尖角；极细数值裂缝不是分形证据；精确全局最优极限的边界仍待研究。

## Reproduce

From the workspace root, with NumPy, SciPy, Shapely, mpmath and threadpoolctl:

```powershell
python star-spike-structure/diagnose.py
python star-spike-structure/tangent_check.py
python star-spike-structure/test_structure.py
```

- [diagnostics.json](diagnostics.json): three-resolution geometry, sharp endpoints, tiny-hole checks, exact-motion subdivision control.
- [tangents.json](tangents.json): high-precision local tangent formulas and finite-angle wedge coefficients.
- [diagnose.py](diagnose.py), [tangent_check.py](tangent_check.py): reproducible computations. They only write this research directory.
