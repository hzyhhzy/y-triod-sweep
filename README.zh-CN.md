# 单位 Y 形三叉的低面积整周旋转 · [English](README.md)

本仓库记录一个计算机辅助构造：三根长度为 1、夹角均为 $120^\circ$ 的线段共用一个端点；三叉转过一整圈时，公共端点可以同时平移，目标是尽量减小扫过区域的面积。

**本项目>99%由gpt5.6sol完成，总耗时约3小时。**

对公共端点轨迹 $C(\theta)$，运动三叉及其扫掠集写成

$$
Y_\theta=\bigcup_{k=0}^{2}
\lbrace C(\theta)+s e^{i(\theta+2\pi k/3)} \mid 0\le s\le1\rbrace,
\qquad
S_C=\bigcup_{0\le\theta\le2\pi}Y_\theta.
$$

对仓库中保存的可见边界循环，当前构造的解析 Green 面积为

$$
A \approx 1.76753704120413847422.
$$

它比促成本次计算的 $1.7678$ 基准小约 $2.63\times10^{-4}$。这是一个**候选构造上界**，不是全局最小值证明；精确的验证范围见下文。

![当前扫掠区域的解析边界](figures/analytic-boundary.png)

## 主要结果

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

## 为什么最终边界不是多边形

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

## 复算方法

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
  boundary_cycle_n18432.json            主解析边界循环
docs/
  TECHNICAL.md                           英文技术说明
  TECHNICAL.zh-CN.md                     中文技术说明
figures/
  analytic-boundary.png
results/
  interval_certificate.json             已提交的区间证书
  summary.json                           精简机器可读结果
  topology_crosscheck.json               独立探测摘要
scripts/
  replay_green.py                        高精度闭式重放
  verify_interval.py                     Krawczyk 与区间 Green 验证器
regular-stars/                            单位射线 n = 4, 5, 6 后续研究
.github/workflows/verify.yml             GitHub Actions 自动复算
SHA256SUMS                                发布文件校验和
```

## 严格性范围与限制

以下部分已经通过区间方法验证：

- 已保存边界循环中的全部 712 个非平凡交点；
- 闭式 Green 积分；
- 上述数值区间及七位小数舍入。

目前还剩一个全局条件：2,188 条弧的可见性和循环次序来自几何拓扑探测，尚未完全替换为全局区间 arrangement／预像数传播／无内洞证书。18,432 与 36,864 两档独立探测在合并 $P=H$ 重合区的任意细分并剔除两个明显的高残差误标后，得到相同的核心循环；两次解析 Green 面积只相差 $4.86\times10^{-11}$。

因此，当前窄区间在“已保存可见边界循环正确”的条件下是严格的，并且得到了很强的数值交叉验证；但本仓库暂不声称已经完成完全无条件的计算机辅助证明，也不声称找到了全局最优值。

## 数据约定

`data/candidate_m96.json` 中的十进制控制点被视为精确输入。定义在 $[0,\pi/12]$ 上的 97 个点通过对称性扩展为一条包含 2,304 段的闭合中心轨迹。

## 四、五、六射线的后续研究

后续的 [`regular-stars/`](regular-stars/README.zh-CN.md) 模块与本 Y 形三叉
采用相同归一化：每条射线长度均为 1。当前数值构造上界分别约为：四射线
`2.0177317`、五射线 `2.2070174`、六射线 `2.3165623`。其中四射线还附有
精确有理证书，严格证明次要上界 `A <= 2.019158376766653 < 2.02`。

## 许可证

本仓库采用 [MIT License](LICENSE)。
