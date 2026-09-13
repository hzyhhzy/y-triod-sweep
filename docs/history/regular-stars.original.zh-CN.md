> Historical snapshot before the 2026-09-13 integration; these are not the latest headline results. See the repository README.

# 正则单位射线星形的低面积旋转：三、四、五、六射线 · [English](regular-stars.original.md)

本模块把三、四、五、六射线正则星形放进同一格式。**每条射线的长度统一
为 1**。历史上的 `n = 4,5,6` 搜索使用长度 `0.5`；这里提交的相应中心
轨迹已精确放大 2 倍，面积精确乘 4，主结果表不会混用两种归一化。

对路径进度 `p`，运动图形写成

$$
X_{n,p}=\bigcup_{k=0}^{n-1}
\left\{c(p)+s e^{i(\phi(p)+2\pi k/n)}:0\le s\le1\right\}.
$$

## 当前结果

| 射线数 | 当前最好面积 | 严格性 | 姿态角行为 |
|---:|---:|---|---|
| 3 | **约 1.7675142** | 解析／拓扑复核数值上界候选 | 严格递增 |
| 4 | **约 2.0177317** | 高分辨率数值上界候选 | 非单调；该盆地中短暂回转是关键 |
| 4 | **至多 2.019158376766653** | 严格的计算机辅助上界 | 精确有理证书；次要结论 |
| 5 | **约 2.2070174** | 高分辨率数值上界候选 | 优化时未强制，但结果严格递增 |
| 6 | **约 2.3165623** | 高分辨率数值上界候选 | 优化时未强制，但结果严格递增 |

三射线另行保留 `1.7675370` 的区间检验基准。四射线以较小的
**2.0177317 数值结果为主结论**；较大的严格证书单独保留，因为它无需
浮点采样或外推，严格证明单位射线十字可以真正转一整圈，且扫掠面积小于
`2.02`。

<table>
  <tr>
    <td align="center"><strong>3 条单位射线</strong><br><img src="figures/n3.png" alt="三条单位射线的数值扫掠候选" width="230"></td>
    <td align="center"><strong>4 条单位射线</strong><br><img src="figures/n4-cross.png" alt="四条单位射线的数值扫掠候选" width="230"></td>
    <td align="center"><strong>5 条单位射线</strong><br><img src="figures/n5.png" alt="五条单位射线的数值扫掠候选" width="230"></td>
    <td align="center"><strong>6 条单位射线</strong><br><img src="figures/n6.png" alt="六条单位射线的数值扫掠候选" width="230"></td>
  </tr>
</table>

单文件[路径播放器](../../regular-stars/rotation-player.html)以路径进度而不是角度作为滑块坐标。
默认开启“单次中心环”，整条滑杆对应一个闭合中心环和 `360°/n` 的提升角；
关闭该开关后，滑杆才对应中心环重复 `n` 遍、材料射线真正转满 `360°`。
角度显示到小数点后七位；还可用滚轮缩放、拖动平移和“视图复位”观察
四射线的回转细节。切换模式时会自动换算进度、保持当前姿态不变；滚轮
最大可放大到 `1024×`。

## 三射线

当前数值候选的固定拓扑解析面积为 `1.767514234295329`。重新进行的
18,432 与 36,864 区间拓扑重建都没有失败交点，所得面积在小数点后
15 位一致。公共格式文件把保存的半扇区反射成一个 30 度姿态扇区；四个
复制段在姿态前进 `2π/3` 后闭合中心，再重复三次即得到真正整周旋转。
独立的区间检验基准及其严格性范围仍见主 README 与
`docs/TECHNICAL.zh-CN.md`。

## 四射线：为什么边界更复杂

最佳四射线路径使用五重等变配置闭环。在一个 `18°` 基本扇区内，提升
姿态角先退到约 `-1.0044°`，随后越过终点到约 `19.0044°`，再返回
`18°`。五个复制段在物理四分之一转后闭合中心；把该闭环重复四次，材料
姿态角真正增加 `360°`，且扫掠集合不增大。

单位射线归一化下的直接多边形并集面积为：

| 每段细分数 | 面积 |
|---:|---:|
| 256 | 2.018029271037644 |
| 512 | 2.017872870706474 |
| 1,024 | 2.017799606651228 |
| 2,048 | 2.017764988414366 |

最后两档的一阶外推为 `2.0177303702`；用最后三档同时消去 `1/q` 与
`1/q²` 项得到 `2.0177317127`，因此主数值报告为约 **2.0177317**。

独立严格证书从原始半长度有理母证书出发，施加精确相似变换
`x -> 2x`。整数与 GMP 有理数验证得到

$$
A\le
\frac{201915837676665297256871}{100000000000000000000000}
=2.01915837676665297256871<2.02.
$$

这是严格的构造上界，不是下界，也不是全局最优性证明。

## 五射线与六射线

两个候选都使用自然的 `(n+1)` 重等变族。一个闭合中心环使提升姿态角
增加 `2π/n`；把同一个环重复 `n` 次就得到真正的整周旋转。正则星形在
`2π/n` 旋转下不变，因此拼接处配置连续。

有限条带并集是外近似，观测到主误差为 `1/q`。最细四档为：

| 射线数 | q = 64 | q = 128 | q = 256 | q = 512 | 外推值 |
|---:|---:|---:|---:|---:|---:|
| 5 | 2.2070500487 | 2.2070336311 | 2.2070254903 | 2.2070214373 | **2.2070173996** |
| 6 | 2.3165846406 | 2.3165734540 | 2.3165678817 | 2.3165651018 | **2.3165623281** |

五射线的 Richardson、Aitken 与 `1/q` 二次拟合在放大后跨度仅
`3.46e-8`；六射线的 Richardson 与 Aitken 相差 `1.25e-8`。这种一致性
只衡量固定候选的离散误差，不能限制未知的全局搜索 gap。

最终精修放开了镜面对称，剩余不对称性很小。姿态单调性从未作为约束，
但五、六射线候选的 64 个角度增量全部为正。

## 毛刺、回转与奇偶性

计算不支持一个简单的奇偶定理。较好的四射线构造确实受益于姿态回转和
多次切换的尖锐边界；但在已测试的等变族中，五、六射线的回转／毛刺分支
反而更差。在同一 `q = 32` 检查下，最佳五射线毛刺分支比平滑单位射线
候选高约 `0.0248`，六射线的惩罚约为 `0.003`。因此这是局部盆地与接触
几何的观测，不是“偶数必有毛刺”的定理，也不能全局排除五、六射线的
其他复杂运动。

## 算法

数值流程为：

1. 用分段线性的中心轨迹和提升姿态时间表表示一个等变基本扇区；
2. 比较圆形、平滑 Y 型和回转十字型初值；
3. 用 CMA-ES 寻找不同吸引盆；
4. 随 `m`、`q` 增大，用确定性坐标下降精修狭窄盆地；
5. 放开镜面对称，仅保留能通过更细独立面积检查的改进；
6. 对最终固定候选计算到 `q = 512`，比较 Richardson、Aitken 与逆分辨率拟合。

四射线严格验证器独立于上述浮点流程：它用精确有理外包单元覆盖每段
连续时间扫掠，证明全部单元位于一个整点多边形内，再用整数鞋带公式
计算面积。

## 复现

在仓库根目录运行：

```bash
python -m pip install -r regular-stars/requirements.txt
python regular-stars/scripts/validate_assets.py

# 四射线单位射线严格上界
python regular-stars/n4-cross/verify_unit_certificate.py \
  regular-stars/n4-cross/cross_strict_certificate_base_half_length.json \
  --result regular-stars/n4-cross/strict_verification.generated.json

# 固定候选高分辨率复算（q=512 资源消耗较大）
python regular-stars/scripts/evaluate_highres.py \
  --n 5 --input regular-stars/n5/candidate_unit_rays.json \
  --output regular-stars/n5/highres.generated.json \
  --q 64 128 256 512

# 绘图与形态诊断
python regular-stars/scripts/plot_candidate.py \
  regular-stars/n5/candidate_unit_rays.json regular-stars/figures/n5.generated.png
python regular-stars/scripts/spike_diagnostics.py --q 128

# 重建单文件播放器（输出已内嵌全部数据，无外部依赖）
python regular-stars/scripts/build_rotation_player.py
node regular-stars/scripts/test_rotation_player.mjs

# 渲染四段 15 秒、2880x2160 的运动视频
python regular-stars/scripts/generate_rotation_videos.py
```

搜索与精修入口为
[`scripts/search_equal_rays.py`](../../regular-stars/scripts/search_equal_rays.py)、
[`scripts/coordinate_refine.py`](../../regular-stars/scripts/coordinate_refine.py) 和
[`scripts/asymmetric_refine.py`](../../regular-stars/scripts/asymmetric_refine.py)。

## 文件与严格性

```text
regular-stars/
  rotation-player.html                   单文件路径进度播放器
  n3/
    candidate_unit_rays.json             公共格式的最佳 Y 形三叉轨迹
    result.json                          数值结果与基准摘要
  n4-cross/
    candidate_unit_rays.json             最佳数值轨迹
    result.json                          单位射线收敛摘要
    cross_strict_certificate_base_half_length.json
    verify_unit_certificate.py           精确验证及精确放大
    strict_verification.json             已提交的精确验证记录
  n5/, n6/
    candidate_unit_rays.json
    result.json
  scripts/
    search_equal_rays.py                 CMA-ES 盆地搜索
    coordinate_refine.py                 对称坐标下降
    asymmetric_refine.py                 放开镜面对称的精修
    evaluate_highres.py                  收敛与外推
    plot_candidate.py                    静态绘图
    export_y_candidate.py                Y 半扇区格式转换
    build_rotation_player.py             单文件播放器生成器
    test_rotation_player.mjs             离线交互回归测试
    generate_rotation_videos.py          抗锯齿 H.264 视频渲染器
    spike_diagnostics.py                 有限尺度形态对比
    validate_assets.py                   归一化与摘要一致性检查
  spike_diagnostics.json                 已提交的 n = 4, 5, 6 对比
```

只有四射线的次要上界由精确外包单元证书无条件认证；三射线的窄基准区间
以已保存可见边界循环正确为条件。四个主数值均是构造上界候选，不声称
全局最优。
