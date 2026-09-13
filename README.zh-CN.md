# 正则单位射线星形的低面积整周旋转：n = 3, 4, 5, 6 · [English](README.md)

本仓库记录正则三、四、五、六射线星形的计算机辅助低面积构造。每条射线
长度均为 1，并共享一个端点；星形真正转过一整圈时，公共端点可以同时
平移，目标是尽量减小整个运动扫过的面积。
当前播放器也加入外接圆半径为 1 的实心正三角形和正方形，研究的是完整内部，
不是只有径向线段或多边形边框。

**本项目>99%由gpt5.6sol完成，总耗时约24小时。**

这里刻意把路径进度 $p$ 与提升姿态角 $\phi(p)$ 分开；特别是并不要求
$\phi$ 单调。对 $n$ 条射线，运动星形与扫掠集写成

$$
X_{n,p}=\bigcup_{k=0}^{n-1}
\left\{C(p)+s e^{i(\phi(p)+2\pi k/n)}:0\le s\le1\right\},
\qquad S=\bigcup_{0\le p\le1}X_{n,p}.
$$

## 当前构造

所有主结果均按单位射线归一化。这些数值是构造面积，因而是上界候选；
表中任何一行都不声称全局最优。

| 射线数 | 主报告面积 | 数值／认证状态 | 保存候选的提升姿态角 |
|---:|---:|---|---|
| 3 | **约 1.7673813** | 折叠包络数值候选；历史条件性区间基准为 `1.7675370` | 递增 |
| 4 | **约 2.0165604** | 经独立算法复核的数值候选；另有精确构造仍严格证明 `< 2.02` | 非单调 |
| 5 | **约 2.2053945** | 经独立算法复核的 32 段带刺代表方案 | 非单调 |
| 6 | **约 2.3156443** | 经独立算法复核的数值候选 | 非单调 |

2026-09-13 同步 2026-09-08 的研究记录。额外显示的小数位用于标识数值结果，
不是严格认证的精度。四射线尚未达到面积小于 2 的目标；五射线采用独立复核过
的代表候选，不把后续约 `5e-8` 的局部精修当作主要突破。源文件路径、数值和
哈希见 [current-constructions.json](regular-stars/current-constructions.json)。

<table>
  <tr>
    <td align="center"><strong>3 条单位射线</strong><br><img src="regular-stars/figures/n3.png" alt="三条单位射线的数值扫掠候选" width="230"></td>
    <td align="center"><strong>4 条单位射线</strong><br><img src="regular-stars/figures/n4-cross.png" alt="四条单位射线的数值扫掠候选" width="230"></td>
    <td align="center"><strong>5 条单位射线</strong><br><img src="regular-stars/figures/n5.png" alt="五条单位射线的数值扫掠候选" width="230"></td>
    <td align="center"><strong>6 条单位射线</strong><br><img src="regular-stars/figures/n6.png" alt="六条单位射线的数值扫掠候选" width="230"></td>
  </tr>
</table>

单文件[路径播放器](regular-stars/rotation-player.html)展示四种射线和两个实心
多边形的真实运动；保留公开旧版射线方案和原本地五射线无急尖角对照，合计
11 个可选版本。滑块是路径进度而不是角度，可忠实表现四、五、六射线的回转。
默认开启“单次中心环”：整条滑杆只走一遍闭合中心
路径，提升角增加 `360°/n`；关闭后则显示同一中心环重复 `n` 遍、材料射线
真正转满 `360°` 的过程。角度显示到小数点后七位，画布支持滚轮缩放、拖动
平移和视图复位；切换模式时会自动换算当前进度，图形姿态不会跳变。最大
放大倍率为 `1024×`。请下载该 HTML 后在本地浏览器打开。

另有[在线展示页](https://hzyhhzy.github.io/regular-star-sweeps/regular-star-sweeps.html)；
在线内容只有在单独的 github.io 仓库提交并推送后才会更新。

## 实心多边形

| 实心图形 | 外接圆半径 | 数值扫掠面积 |
|---|---:|---:|
| 正三角形 | 1 | **约 2.52749** |
| 正方形 | 1 | **约 2.86634** |

<table><tr>
  <td align="center"><img src="regular-stars/figures/triangle.png" alt="实心正三角形扫掠" width="280"></td>
  <td align="center"><img src="regular-stars/figures/square.png" alt="实心正方形扫掠" width="280"></td>
</tr></table>

两者都是小幅数值改善，不是新的严格证书。基线、完整内部的连续扫掠、
独立算法检查及误差限制见[联合优化记录](multi-shape-envelope-search/README.md)。

## 尖刺、回转与奇偶性

十字仍有特别细的边界长舌及频繁的可见分支切换，但不能再将它与三个
“没有尖刺”的案例对立起来：当前三、四、五、六射线都检出了与源切线吻合的
外部急尖角。三射线角度仍单调，也说明角度单调本身并不禁止边界产生尖角。

新五射线方案有 12 个数值复核的急尖角，开角约 `0.2660616°`；
比原本地对照 `2.2054127500` 小约 `0.0000183`。
一个中心环净转 `72°`，累计倒转约 `10.8050557°`。
新六射线方案一个中心环净转 `60°`，累计倒转约 `0.9329676°`。
这些结果不证明简单的奇偶规律，也不证明全局最优必须带刺。

## 无限尖刺与射线数趋于无穷

[理论汇总](star-spike-structure/THEORY.md)和
[最优极限研究](star-spike-structure/OPTIMAL_LIMIT.md)严格区分：

- 有限分段解析运动，其真实边界有有限解析分解；
- 合法运动产生无限急尖刺，但边界维数仍为 1；
- 合法运动产生维数大于 1 的分形边界片。

三类运动都能任意逼近面积下确界。但固定射线数的精确最优是否达到，
达到时是否必须有无限尖刺，仍未解决，有限数值实验不能代替这种证明。

对于等角分布、每臂长 1 的射线，可以给出不依赖数值优化的解析证明：
即使允许任意连续平移与角度回转，其整周扫掠面积下确界也趋于 pi。

$$
\pi-2\pi\delta-\frac{16\pi^2}{n\delta}\le A_n\le\pi,
\qquad 0<\delta<\frac12,
\qquad \lim_{n\to\infty}A_n=\pi.
$$

证明还得到近最优的实际扫掠集合对齐初始中心后趋于单位圆盘。
它没有错误地把“射线在 Hausdorff 意义下变密”当作面积连续性。
见[完整证明](star-spike-structure/LARGE_N_LIMIT.md)。

## 历史三射线解析计算与认证基准

下文保留的是历史候选较强的解析计算及认证信息。当前更小的数值候选为
`multi-shape-envelope-search/retained/rays3.json`；旧区间证书**不能**
用于认证这个新候选。

对仓库中经过区间检验的三射线基准可见边界循环，解析 Green 面积为

$$
A \approx 1.76753704120413847422.
$$

它比促成本次计算的 $1.7678$ 基准小约 $2.63\times10^{-4}$。这是一个**候选构造上界**，不是全局最小值证明；精确的验证范围见下文。

### 历史三射线解析候选（尚未区间认证）

完成基准证书后，我们进行了更大的局部搜索，同时把中心轨迹和旋转
时间表作为变量。当时保存的最佳探索性候选为
[`data/candidate_m96_joint_center5_r1em5.json`](data/candidate_m96_joint_center5_r1em5.json)，
其固定拓扑解析 Green 面积为

$$
\boxed{A_{\mathrm{exp}}\approx1.767514234295329}.
$$

相对于认证基准的中心值，降低了

$$
1.76753704120413847422-1.7675142342953292
\approx \boxed{0.000022806908809}.
$$

![认证基准与探索性新边界对比](figures/exploratory-boundary-comparison.png)

我们分别用 18,432 和 36,864 个拓扑探针区间独立重建了它的可见边界。
两次均无失败交点，所得面积分别为 `1.7675142342953296` 与
`1.7675142342953292`；后者有 2,487 条源弧，最大交点残差为
$1.62\times10^{-15}$。这是很强的数值拓扑复核，但尚未为新循环生成
区间证书。

搜索交替执行：

1. 在当前可见拓扑上，对初等 $P/H/R$ Green 积分关于 192 个中心轨迹坐标求导；
2. 关于半扇区内部的 95 个旋转时刻求导；
3. 走一个很小的信赖域步，并仅在独立多边形扫掠及全新解析拓扑提取均通过后接受。

最佳时间表仍严格单调：半扇区最小增量为 $0.0050380791$，不存在倒转
区间。宏观轮廓仍是相同的四尖点形状；新增复杂性主要是尖端附近许多
短小的尖端曲线 $P$、折叠包络 $H$ 与径向接缝之间的切换，而不是十字架
方案那种大尺度分叉或“须状”结构。

大幅非单调测试的结果为负：代价最小的人为倒转脉冲也使面积增加约
$0.029$；一个 23 变量的中心/时间联合 CMA-ES 搜索进行了 651 次完整并集
计算，仍未超过单调种子。这**不能证明**所有复杂或倒转运动都更差，但
在这一搜索族内没有任何迹象支持一次降低 $0.01$。

机器可读摘要见
[`results/exploratory_best_summary.json`](results/exploratory_best_summary.json)。

### 经过区间检验的三射线基准

对仓库中保存的边界循环，712 个非平凡曲线交点均用二维 Krawczyk 区间隔离；随后用向外舍入的 Green 积分得到

$$
1.76753704047941664324
< A <
1.76753704192886030520.
$$

区间宽度仅为 $1.4495\times10^{-9}$，因此小数点后七位确定为

$$
\boxed{A=1.7675370}.
$$

| 项目 | 数值 |
|---|---:|
| 完整中心折线路径的线段数 | 2,304 |
| 解析边界母弧数 | 2,188 |
| 非平凡横截交点数 | 712 |
| 根区间半径 | $2\times10^{-13}$ |
| 最大 Krawczyk 收缩率 | $8.12\times10^{-9}$ |
| 条件面积区间宽度 | $1.45\times10^{-9}$ |

### 为什么三射线的解析边界不是多边形

在中心轨迹的一段折线上写成

$$
C(t)=C(a)+v(t-a),\qquad u(t)=e^{it},
$$

单根线段的扫掠映射为

$$
F(t,s)=C(t)+s u(t),\qquad 0\le s\le1.
$$

其 Jacobian 为

$$
\det(F_t,F_s)=\det(v,u(t))-s.
$$

所以真实扫掠边界只能来自三类有限的解析曲线：

- 端点曲线 $P(t)=C(t)+u(t)$；
- 折叠包络
  $$
  H(t)=C(t)+\operatorname{clamp}(\det(v,u(t)),0,1)u(t);
  $$
- 中心折线路径速度在折点跳变时产生的径向接缝 $R$。

JSON 与源代码用 `E` 标记包络 $H$。把保存的十进制控制点视为精确数时，234 个由容差标成“连续包络”的折点中有 208 个带有极短但非零的径向接缝；验证器已逐一计入。

面积直接沿这些 $P/H/R$ 曲线使用 Green 公式

$$
A=\frac12\oint (x\,dy-y\,dx)
$$

计算。$P$ 与 $H$ 在每个分支上都有初等原函数，因此最终验证不需要多边形并集、角度数值求积或十万级采样点。

详细推导见[技术说明](docs/TECHNICAL.zh-CN.md)。

### 复算三射线结果

建议使用 Python 3.10 或更新版本。

```bash
python -m venv .venv
python -m pip install -r requirements.txt
python scripts/replay_green.py
python scripts/verify_interval.py
```

`replay_green.py` 用高精度闭式公式重放已保存的解析弧表；`verify_interval.py` 进一步精化并验证全部 712 个交点根，以向外舍入的闭式 Green 积分生成
`results/interval_certificate.generated.json`。

预期面积输出：

```text
1.7675370412041384742198365633666626...
```

预期严格区间：

```text
[1.76753704047941664324, 1.76753704192886030520]
```

## 目录结构

```text
data/
  candidate_m96.json                    中心轨迹控制点
  candidate_m96_joint_center5_r1em5.json 历史解析中心/时间候选
  boundary_cycle_n18432.json            主解析边界循环
docs/
  TECHNICAL.md                           英文技术说明
  TECHNICAL.zh-CN.md                     中文技术说明
figures/
  analytic-boundary.png
  exploratory-boundary-comparison.png   基准与探索性边界对比
results/
  exploratory_best_summary.json         探索性结果及验证范围
  interval_certificate.json             已提交的区间证书
  summary.json                           精简机器可读结果
  topology_crosscheck.json               独立探测摘要
scripts/
  replay_green.py                        高精度闭式重放
  verify_interval.py                     Krawczyk 与区间 Green 验证器
regular-stars/                            单位射线 n = 3, 4, 5, 6 研究
  rotation-player.html                   当前六图形单文件播放器
  legacy-rotation-player.html            原公开四射线数播放器
  current-constructions.json             当前候选路径、数值及哈希
  figures/n3.png ... n6.png              同风格四联扫掠图
  n3/ ... n6/                             历史统一格式候选与结果
multi-shape-envelope-search/              当前联合优化与独立评估器
n4-envelope-search/                       改进十字与折叠包络搜索
star-spike-structure/                     尖刺研究、理论证明及测试
docs/history/                            旧 README、图片及已有修复的快照
.github/workflows/verify.yml             GitHub Actions 自动复算
SHA256SUMS                                发布文件校验和
```

## 三射线严格性范围与限制

以下部分已经通过区间方法验证：

- 已保存边界循环中的全部 712 个非平凡交点；
- 闭式 Green 积分；
- 上述数值区间及七位小数舍入。

目前还剩一个全局条件：2,188 条弧的可见性和循环次序来自几何拓扑探测，尚未完全替换为全局区间 arrangement／预像数传播／无内洞证书。18,432 与 36,864 两档独立探测在合并 $P=H$ 重合区的任意细分并剔除两个明显的高残差误标后，得到相同的核心循环；两次解析 Green 面积只相差 $4.86\times10^{-11}$。

因此，当前窄区间在“已保存可见边界循环正确”的条件下是严格的，并且得到了很强的数值交叉验证；但本仓库暂不声称已经完成完全无条件的计算机辅助证明，也不声称找到了全局最优值。

## 三射线数据约定

`data/candidate_m96.json` 中的十进制控制点被视为精确输入。定义在 $[0,\pi/12]$ 上的 97 个点通过对称性扩展为一条包含 2,304 段的闭合中心轨迹。

## 正则星形数据与代码

[`regular-stars/`](regular-stars/README.zh-CN.md) 模块提供当前轨迹索引、
匹配图片、播放器、可移植验证入口和视频生成器。原 `n3/` 至 `n6/` 数据
保留为历史基线，四射线精确证书 `A <= 2.019158376766653 < 2.02` 不变。

复算当前数值及理论检查，请安装 `research-requirements.txt` 并按模块 README
运行。原根目录 `requirements.txt` 和解析验证工作流仍用于历史三射线证书。

## 许可证

本仓库采用 [MIT License](LICENSE)。
