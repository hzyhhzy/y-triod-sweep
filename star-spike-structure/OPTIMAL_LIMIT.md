# Infinite spikes at an area-minimizing limit

> Integrated into the repository on 2026-09-13. Statements below about leaving the repositories unchanged refer to the original local experimental stage. Current result index: [current-constructions.json](../regular-stars/current-constructions.json).

Research checkpoint: 2026-09-08. Unit-length intact regular stars, continuous
rigid motion through a net 360 degrees, with angular backtracking allowed.
The exact global optimizer is **not identified** here. All computations are
local research files. A follow-up embeds the independently cross-checked
five-ray representative and its earlier local control in the local preview;
both GitHub repositories remain unchanged.

Consolidated theory index: [THEORY.md](THEORY.md). For the new large-n
area-limit theorem, see [LARGE_N_LIMIT.md](LARGE_N_LIMIT.md).

## 研究对象与状态

本记录研究的是最优运动／最优极限，不再以“当前固定 PL 运动有有限解析分解”
代替回答。原问题没有要求单调角度、有限速度、有限路程、中心闭合或空间对称。

严格区分以下命题：

1. **精确全局最优是否达到、是否有无限尖刺：未解决。**
2. **完整多射线的合法连续扫掠能否有无限急尖刺：可以，下面给出构造。**
3. **无限急尖刺是否必然使边界的 Hausdorff 维数大于 1：不必然，下面有反例。**
4. **任意接近最优面积能否分别具有有限解析边界、无限尖刺但维数 1、真正的高维分形边界：三类都可以。**
5. **五射线的最优解一定无尖刺：没有证明。新的数值实验找到了稍低于原最好面积的带刺方案。**

这里“急尖刺”指外边界某点的局部内角严格小于 pi，而不是任何细长凸出。
更精确地，可要求在任意略大于该内角的圆锥中，包含该点足够小邻域内的全部扫掠。
“分形”没有唯一通用定义：本记录分别讨论无限层级、缩放重复、以及 Hausdorff
维数大于 1，不把三者混用。

## 1. 一个直接相关的必要条件：无限急尖刺需要无限累计转向

**状态：解析引理；下面的论证是本研究对多射线的直接推导。**

设运动为 `(c(t), theta(t))`，各物质端点的轨迹为

$$
E_k(t)=c(t)+e^{i(\theta(t)+2\pi k/n)},\qquad k=0,\ldots,n-1.
$$

以所有内接折线的绝对转角和的上确界定义曲线总曲率 `TC(E_k)`。
它衡量累计转向，而不是带符号净转角，也不是路程。这个定义可见
[Milnor, On the Total Curvature of Knots, Sections 1–2](https://people.reed.edu/~ormsbyk/milnor-total-curvature.pdf)。
这里只使用定义，并不使用任何打结定理。

若有 `N` 个不同的外部尖端，内角都不超过 `alpha_0 < pi`，则

$$
N\le 2n+\frac{\sum_{k=0}^{n-1}\operatorname{TC}(E_k)}{\pi-\alpha_0}.
$$

证明要点：

1. 扫掠是紧集，每个尖端都由某个时刻的星形实现。若尖端位于射线的相对内部，
   当前姿态本身就在它两边包含一条直线，无法落入开口小于 pi 的局部锥。
   公共中心对 `n>=3` 同样不可能。因此必须由某根射线的外端点实现。
2. 除了时间起终点至多 `2n` 个特殊端点外，端点轨迹要进入并离开这个尖端。
   进入和离开时，从尖端向外看的两个弦方向都在开口 `alpha_0+eta` 的锥内。
   按运动方向计，它们在该尖端至少转向 `pi-alpha_0-eta`。
3. 对任意有限组不同尖端，为各自选取互不冲突的时间小邻域，把这些三点组纳入
   相应端点轨迹的内接折线。总曲率至少是这些必要转角的和。令 `eta -> 0`。
   若端点在某处停留一段时间，忽略该常值段，取停留前后的弦，论证不变。

所以，**无限多根始终明显尖锐的刺，例如无限多个内角不超过 30 度的尖端，
会迫使至少一根物质端点轨迹的总曲率无穷大。**

限制很重要：

- 本题没有给总曲率设上限，因此这不是不可能性证明。
- 无限路程不是必要条件；很短的尖刺也可能各自消耗接近 pi 的转向。
- 若无限个角越来越平，内角趋于 pi，转角缺额可求和，结论不同。
- 总曲率很大／无穷大也不反推外部尖刺很多：端点的摆动可能被其他姿态覆盖。
- 不能从几档有限数值的转向增长，直接断言其极限无穷。

这是比“运动数据有限所以不是分形”更针对最优极限的判据：要排除无限急尖刺，
一个可能的证明路线是对真正最优运动建立端点总曲率的先验界；目前没有这样的界。

## 2. 五射线没有几何上的禁刺定理：任意连续图像都可成为真实边界

**状态：显式解析构造，只证明可行，不宣称小面积最优。**

这一构造对每个有限 `n>=3` 都成立，与奇偶无关。固定星形方向，使第 0 根射线
沿正 x 轴。设 `g=1-max(0, cos(2*pi/n))>0`，取 `0<epsilon<g/10`。
给定任意连续函数 `f:[0,H] -> [-epsilon,epsilon]`，令中心平移为

$$
c(y)=(-1+f(y),y),\qquad \theta(y)=0,\qquad 0\le y\le H.
$$

第 0 根射线在每个高度 `y` 扫过水平区间

$$
[-1+f(y),\ f(y)]\times\{y\}.
$$

其他射线的所有点的 x 坐标不超过 `-g+epsilon`。故在 x 接近 0 的窄条带中，
它们不可能遮住第 0 根射线的端点轨迹。真实外边界就是图像

$$
\Gamma_f=\{(f(y),y):0<y<H\}.
$$

随后在高度 `H` 保持方向不变，把中心向左移到 `(-3,H)`，再原地旋转 360 度。
最后这段扫掠只到 `x=-2`，不会覆盖上述边界；水平连接也不会改变 `0<y<H`
内的这条边界。全过程连续，五根射线始终完整刚性连接，提升角净变 `2*pi`。

因此，五射线可以带尖刺，不是运动学或奇偶性禁止。真正需要研究的是这些结构
能否帮助达到最小面积，而不是能否存在。

### 2.1 无限尖刺，但不是大于 1 维的分形

在 `H=1` 上取互不相交的三角帽，中心、半宽、高度分别为

$$
y_j=2^{-j},\qquad w_j=2^{-2j^2},\qquad h_j=\epsilon 2^{-j^2},\qquad j\ge2.
$$

令

$$
f(y)=\sum_{j=2}^{\infty}h_j\left(1-\frac{|y-y_j|}{w_j}\right)_+.
$$

各帽支撑不交，且高度趋于零，因此 `f` 连续。每个帽尖的内角为
`2 arctan(w_j/h_j)`，趋于 0。于是有无限根越来越尖的真实外部尖刺。

与此同时，`Var(f)=2 sum h_j < infinity`，该边界图像是可求长曲线，Hausdorff
维数为 1。更直接地，图像是可数条线段及一个聚点的并。相邻高度比和宽度比
趋于零，并无固定的几何缩放比。它不是“不断复制同一种固定比例小刺”的结构。

整个构造的运动时间可以分成可数个解析区间加一个聚点时刻。扫掠的边界包含于
这些解析片的边界及聚点姿态的并，所以整个扫掠边界也不会因此变成大于 1 维。
这不否认某些作者会把具有无限细节的 1 维集合也称为分形；它反驳的是
“无限尖刺必然导致非整数边界维数／固定比例自相似”的推理。

### 2.2 真正大于 1 维的分形边界也可行

在同一构造里换成归一化 Weierstrass 函数

$$
f(y)=\frac{\epsilon}{4}\sum_{j=0}^{\infty}(3/4)^j\cos(2\pi 2^j y),
\qquad 0\le y\le1.
$$

它连续且绝对值不超过 epsilon。根据
[Shen, Hausdorff dimension of the graphs of the classical Weierstrass functions](https://arxiv.org/abs/1505.03986)，
这条被真实扫掠暴露出来的边界图像的 Hausdorff 维数为

$$
2+\frac{\log(3/4)}{\log2}=\log_2 3\approx1.5849625.
$$

这是高维分形边界的例子，不把 Weierstrass 图像的每个局部极值叫作有确定内角的
普通尖刺。若同时想要无限普通尖刺及高维分形片，可在两个分离的参数子区间上
分别放入上述三角帽和 Weierstrass 图像，再连续连接。

该分形运动允许无限路程；原问题只有连续性，没有有限速度／路程约束。
如果另加这些约束，需要重新研究，不能照用本构造。

## 3. 三类边界可以同样任意逼近最优面积

**状态：解析逼近结论；不是精确最优边界的判定。**

记面积下确界为 `A_*`。先前的有限分段逼近论证说明，对任意 `eta>0`，存在
有限解析运动，使扫掠面积小于 `A_*+eta/2`。下面在该运动中插入一个很小的
固定角度平移闭环，制造真正被扫过的边界，不是给包含区域随意粘贴零面积装饰。

设原紧扫掠为 `W`，选其凸包的支撑线及该线上的一个实现姿态。支撑点 `p`
可选为某根射线的外端点：在该姿态，至少有一根臂向支撑外法向有正投影。
记该臂方向为 `u`，外法向为 `v`，则 `u dot v>0`。其余臂与 `p` 的距离为正。

在以 `u` 为横轴的局部坐标中，把上述任意连续图像按足够小的比例平移到支撑线
外侧、`p` 附近，并让该端点沿图像运动。可以具体选择：

1. 从 `p` 沿 `u` 的垂直方向到起始高度，再沿 `u` 向外到图像起点；
2. 沿形如 `p + d v + epsilon f(t)u + Ht u_perp` 的图像前进；
3. 在终点高度沿 `u` 向内退回，再沿垂直方向回到 `p`。

令 `epsilon,H` 相对 `d` 足够小，再把整个闭环缩小。目标图像及其一个小邻域
都在原支撑线外侧，原 `W` 不能遮盖它；其他射线也因正距离而不能进入这个小
邻域。连接段均在图像后方或起终高度，不遮盖内部图像。因此新边界包含所选的
无限尖刺或分形片。循环结束姿态不变，可以继续完成原来的运动。

若全部平移的幅度小于 `delta`，新扫掠 `W_new` 满足

$$
W\subset W_{\rm new}\subset W_\delta.
$$

紧集邻域满足 `|W_delta| -> |W|`。取足够小的 delta，新增面积小于 `eta/2`。
因此，以下三类运动的面积下确界相同，都是 `A_*`：

- 有限解析分解的边界；
- 无限多个急尖端、但边界维数仍为 1；
- 边界含 Hausdorff 维数 `log_2 3` 的分形片。

这解释了为什么“面积已经非常接近最好值”本身不能判断最优边界是哪一类。
构造插入的是增加面积的微小绕行，**没有证明它有助于优化，更没有证明任何
一类在精确最小值处达到下确界**。本问题没有要求绕行或装饰必须不可删去；
若要研究最优的必要结构，必须证明某种无限变化不可被去掉而不增加最小面积。

## 4. 文献里真正相关的无限切换机制

最优控制确有有限时间内无限切换的例子。可参见
[Caponigro–Ghezzi–Piccoli–Trélat, Regularization of chattering phenomena via bounded variation control](https://arxiv.org/abs/1303.5796)，
以及 [Zhu–Trélat–Cerf, Planar tilting maneuver of a spacecraft](https://www.ljll.fr/~trelat/fichiers/ZhuTrelatCerf_DCDS-B2016.pdf)
的 Section 1.3 和几何分析。后者回顾的 Fuller 例子有按几何级数积聚的切换。

这是有用的机制类比，但不是本题定理：

- 多射线目标是扫掠的**并集**面积，具有整个历史的覆盖记忆；不能直接写成普通
  三维姿态状态上的局部运行代价并套用相同的最优控制判据。
- 无限切换产生的端点轨迹可以被其他姿态覆盖，没有新的外部尖刺。
- 即使一列几何缩放的曲线段积聚到一个点，曲线仍可能是可数条光滑弧加一点，
  Hausdorff 维数仍为 1。时间上的自相似不等于平面边界的非整数维数。

本轮定向查找没有找到本题完整正则星形精确最优边界的有限尖端或无限尖端定理。

## 5. 数值实验的设计

数值对象都是**真实连续运动的近似扫掠并集**，不是静态姿态采样的并。
复用折叠感知评价器 `multi-shape-envelope-search/geometry.py`。

### 5.1 递归局部释放新自由度

`limit_search.py` 对 3、4、6 射线的代表性尖端及 5 射线一个控制节点，依次在
原运动区间宽度 `1,1/2,1/4,1/8` 的局部范围中插入新节点，释放中心和提升角。
每级改变三个节点共 9 个实参数，不强制反射或角度单调。全局 `(n+1)` 重空间
等变仍被保留，其他路径部分固定。

优化时缓存不变的扫掠，使用 q=24；每个试验结果重新用 q=64,128,256 评价。
面积收益小于 `5e-11` 或小于最后两档收益差的 8 倍时不接受。
这是数值容差启发式，不是严格误差区间。这里的微小面积变化用于诊断机制，
不是把末位精修宣传成新的主要面积结果。

新增节点可产生新的局部转向，但固定区域内的一次局部优化不代表全局自由搜索。
若某级没有改进，后续只是更小范围的试探，不是已构造出递归优化链。

### 5.2 五射线的反偏置试验

- `five_ray_search.py` 把 3、4、6 射线的中心／角度运动模板改造成合法的五射线
  六重空间等变运动，并在中心和角度上联合优化。不是复制别的射线数的边界。
- 另从五射线自身加入较大的角度倒转作为初值。所有后续角度均可非单调。
- `spike_seed_search.py` 在已有五射线路径的两处人为植入外露急尖刺，随后释放
  周围三个中心／角度节点，观察尖刺是否消失和面积变化。
- 对较好的光滑／带刺分支都进行精确运动细分，再释放新增节点做比较。

每个 run 有明确的次数／时间预算。SLSQP 的成功标志仅表示它自己的数值终止
条件成立，不证明局部最优，更不证明全局最优。

### 5.3 假尖角过滤

极细的数值并集裂缝有时会伪造角度计数。`audit_limit_results.py` 将每个候选角
与真实运动节点的射线端点匹配，并计算三个源方向 `-u,-V_-,V_+` 的最小包含锥。
只有锥角也小于 30 度、与轮廓测角相差不超过 0.03 度、端点距离小于 `1e-8`，
才计入交叉核对后的尖角数。这仍是数值拓扑诊断，不是完整精确证书。

例如十字第 4 级没有接受任何运动改变，原始多边形计数却从 25 变成 36；
源切线过滤后仍是 25，不能把那 11 个数值角当作新生的高阶尖刺。

## 6. 本轮数值结果与解释

共完成 **33 个有界优化阶段、25,012 次有记录的目标函数评价**，其中包括
23 级局部细分试验、6 个不同初值／植刺试验及 4 个后续自由度提升试验。
评价次数不含边界复核和独立算法检查。这个规模仍不是穷尽搜索。
机器摘要与输入哈希见 [optimal_limit_summary.json](optimal_limit_summary.json)。

### 6.1 五射线：带刺且比旧方案更小的候选确实出现了

以下均为单位臂长度的数值扫掠面积，不是已证明的全局最小值。
“无急尖刺”在数值列中严格指未检出内角小于 30 度的外部角，不等同于
整个边界处处光滑。

| 五射线方案 | 数值面积约 | 核对后的急尖角数 | 一次中心周期的累计回转角 |
|---|---:|---:|---:|
| 网页原保留方案 | 2.2054127500 | 0 | 0 度 |
| 本轮无急尖刺对照，32 段 | 2.2054068718 | 0 | 0 度 |
| 从十字模板出发的新带刺方案，32 段 | **2.2053944732** | **12** | **10.8050557 度** |
| 从六射线模板出发的另一带刺方案，32 段 | 2.2054191422 | 12 | 1.0748500 度 |
| 植入局部尖刺后再优化，65 段 | 2.2054100810 | 6 | 0.0487545 度 |

重点候选为 [from4_best32.json](five-ray-followups/from4_best32.json)。它的一次中心
周期仍净前进 72 度，重复五次得到 360 度。新方案的 12 个急尖角内角约
**0.2660616 度**，在 q=64,128,256,512 下均被检出并通过源切线核对。

相对网页原五射线方案，面积下降约 `0.0000182768`；相对本轮重新优化的无急
尖刺对照，下降约 `0.0000123986`。下降很小，不是万分位规模的重大面积突破；
其研究意义是出现了**更低面积的带刺分支**，不能再由旧图片推断五射线最优无刺。
也不能把面积收益全部归因于尖刺：中心、角度及覆盖关系同时变了。

独立算法检查不使用折叠包络，而对时间小格两端的每根射线取四点凸包，并加上
端点圆弧偏离弦的 `max(delta_angle/q)^2/8` 外扩余量：

| 每原运动区间细分 q | 折叠包络面积 | 独立浮点外包面积 |
|---:|---:|---:|
| 64 | 2.205394520450 | — |
| 128 | 2.205394484457 | — |
| 256 | 2.205394475468 | 2.205457133135 |
| 512 | 2.205394473220 | 2.205425505566 |
| 1024 | — | 2.205409877666 |
| 2048 | — | **2.205402139197** |

最后这个较宽松的独立外包，面积也低于原方案和本轮无急尖刺对照的高精度面积
估计，支持改善不是折叠评价器的小误差。**GEOS 是浮点运算，故不是严格区间
证书。** 这里没有把数值上稳定的小数位升级成形式认证。

原始交叉检查见 [verification.json](five-ray-followups/verification.json) 与
[extra_direct_check.json](five-ray-followups/extra_direct_check.json)。

不同初值的结果也很有辨别力：

- 三射线模板改造的初值有 24 个急尖角，优化后这些角消失；
- 十字模板改造的带刺初值，优化后仍可保留尖角；
- 六射线模板的五射线初值没有小于 30 度的角，优化后反而产生 12 个；
- 两处手工植入的 6 根刺，经过局部优化后仍各保留 6 根；仅其中较好的一组
  又经全局变形后低于旧保留值。

因此，五射线有刺／无刺**确实受到搜索初值和运动分支影响**，而不是几何上
不允许刺。尚未证明带刺类胜过所有无刺类，更未证明五射线全局最优必须带刺。

### 6.2 当前多尺度试验没有形成持续增刺链

对原有四个候选，四级局部释放后的核对角数为：

| 对象 | 初始 | 第 1 级 | 第 2 级 | 第 3 级 | 第 4 级 |
|---|---:|---:|---:|---:|---:|
| 3 射线代表尖端 | 16 | 16 | 16 | 16 | 16 |
| 4 射线代表尖端 | 25 | 25 | 25 | 25 | 25 |
| 原无急尖刺的 5 射线控制节点 | 0 | 0 | 0 | 0 | 0 |
| 6 射线代表尖端 | 14 | 21 | 14 | 14 | 14 |

四个试验都未在新插入的节点上留下新的独立急尖刺。六射线有一次原节点的角
跨过统计阈值，随后消失；不能把它说成稳定的新一代尖刺。

3、4、6 射线的首级面积收益分别约 `3.4e-8, 7.6e-9, 9.0e-7`；后续很快降到
更小量或未被接受。5 射线控制节点也只得到普通局部小改进。这不是证明
继续增加全局自由度不能改进，只是这一具体递归局部试探没有显示自我重复的
增刺机制。

另对新发现的带刺五射线也做同样的局部递归试验；结果写在
`limit-results/n5_new_spiky/summary.json`，四级角数均为 12。另一个跟随尖端位置
而不是固定原参数位置的三阶段试验，也始终为 12 个急尖角，见
`limit-results/n5_follow_spiky/summary.json`。必须区分**尖端改由一个新节点实现**
与**新增一根独立尖刺**：若原来的 6 个对称尖端移动到新节点，但总数仍为 12，
不能称为长出了 6 根高阶刺。更微小的局部面积下降没有替代上面独立复核的代表
候选作为主要结果。

### 6.3 对原问题的最终状态

这轮排除了“由旧五射线图形可判断最优无刺”这种推断，也给出了无限急尖刺的
转向必要条件，以及无限尖刺不必具有高维分形的合法扫掠反例。

但是，**是否存在精确全局最优运动、它是否有无限个不可删去的尖端、这些尖端
是否组织成分形层级，仍未解决。** 本轮没有稳定的数值递归增刺链，更没有全局
下界或最优性证明。不能把“没有在这次局部搜索中发现”改写成“不存在”。

## Reproduce

```powershell
python star-spike-structure/limit_search.py --n 3 --calls 1000 --seconds 100
python star-spike-structure/limit_search.py --n 4 --calls 1000 --seconds 100
python star-spike-structure/limit_search.py --n 5 --calls 800 --seconds 80
python star-spike-structure/limit_search.py --n 6 --calls 1000 --seconds 100
python star-spike-structure/five_ray_search.py --source 3
python star-spike-structure/five_ray_search.py --source 4
python star-spike-structure/five_ray_search.py --source 6
python star-spike-structure/five_ray_search.py --source 5 --reverse 0.35
python star-spike-structure/spike_seed_search.py --joint 8
python star-spike-structure/spike_seed_search.py --joint 24
python star-spike-structure/prepare_followups.py
# Apply this continuation to each of from3 / from4 / from6:
python multi-shape-envelope-search/optimize.py star-spike-structure/five-ray-followups/from4_seed32.json star-spike-structure/five-ray-followups/from4_best32.json --full-knots --q 8 --calls 2500 --seconds 220
python multi-shape-envelope-search/optimize.py star-spike-structure/five-ray-results/joint24_h0.025/best.json star-spike-structure/five-ray-followups/planted_best65.json --modes 4 --asymmetric --q 8 --calls 1800 --seconds 180
python star-spike-structure/limit_search.py --n 5 --candidate star-spike-structure/five-ray-followups/from4_best32.json --joint 6 --tag new_spiky --levels 4 --calls 800 --seconds 75
python star-spike-structure/limit_search.py --n 5 --candidate star-spike-structure/five-ray-followups/from4_best32.json --joint 6 --tag follow_spiky --follow-tip --levels 3 --calls 600 --seconds 45
python star-spike-structure/verify_five_ray.py
python star-spike-structure/extra_direct_check.py
python star-spike-structure/audit_limit_results.py
python star-spike-structure/summarize_limit.py
python star-spike-structure/test_limit_research.py
```

Raw numerical results: `limit-results/`, `five-ray-results/`, `five-ray-followups/`.
Do not interpret any extra printed decimal places as certified digits.
Six new regression/construction sanity tests passed; these tests do not certify
global optimality, infinite-limit behaviour, or GEOS arithmetic.
