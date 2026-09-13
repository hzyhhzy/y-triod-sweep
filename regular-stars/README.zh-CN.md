# 当前正则星形与实心多边形扫掠 · [English](README.md)

2026-09-13 同步 2026-09-08 的研究记录。每条射线长 1，实心多边形外接圆半径
为 1。研究完整刚体的连续整周运动，允许角度回转。当前数值主结论都不是
已认证的全局最小值。

## 当前候选

| 图形 | 数值面积 | 提升角 | 源运动 |
|---|---:|---|---|
| 三射线 | **1.7673813** | 递增 | [每扇区 96 段](../multi-shape-envelope-search/retained/rays3.json) |
| 四射线 | **2.0165604** | 有回转 | [每扇区 40 段](../n4-envelope-search/joint40_from20.json) |
| 五射线 | **2.2053945** | 有回转 | [32 段带刺代表方案](../star-spike-structure/five-ray-followups/from4_best32.json) |
| 六射线 | **2.3156443** | 有回转 | [每扇区 64 段](../multi-shape-envelope-search/retained/rays6.json) |
| 实心正三角形 | **2.52749** | 递增 | [每扇区 128 段](../multi-shape-envelope-search/retained/triangle.json) |
| 实心正方形 | **2.86634** | 递增 | [每扇区 64 段](../multi-shape-envelope-search/retained/square.json) |

这些是连续扫掠并集的估计，不是有限个静态姿态的并。显示七位小数不代表严格
认证到七位。两个实心多边形只有小幅数值改善，不是新证书；十字尚未达到小于 2。

<table><tr>
  <td align="center"><img src="figures/n3.png" alt="当前三射线扫掠" width="230"></td>
  <td align="center"><img src="figures/n4-cross.png" alt="当前四射线扫掠" width="230"></td>
  <td align="center"><img src="figures/n5.png" alt="当前五射线扫掠" width="230"></td>
  <td align="center"><img src="figures/n6.png" alt="当前六射线扫掠" width="230"></td>
</tr></table>

<table><tr>
  <td align="center"><img src="figures/triangle.png" alt="实心三角形扫掠" width="280"></td>
  <td align="center"><img src="figures/square.png" alt="实心正方形扫掠" width="280"></td>
</tr></table>

[current-constructions.json](current-constructions.json) 是当前结果索引，记录
源文件哈希、面积估计、运动参数、累计倒转角及原基线比较。源 JSON 保留原始
出处字段，后续验证状态应以对应报告为准。

## 播放器与精确运动定义

打开或下载 [rotation-player.html](rotation-player.html)，所有运动与轮廓数据
均内置。六个当前图形、四个公开旧版射线方案及原本地单调五射线对照，
总计 **11 个可选版本**。

滑块是路径进度，保留四、五、六射线的真实回转。默认走一遍闭合中心环，
净提升角增加 `360°/n`；关闭“单次中心环”后重复 n 遍，材料射线真正转满 360°。
提升角显示七位小数，切换模式保持姿态，支持最高 1024 倍滚轮缩放、拖动平移和复位。

对 n 根射线或 n 边形，令 s=n+1、omega=exp(-2 pi i/s)、Delta=2 pi/(ns)。
每份文件保存 m 个中心节点 z_0,...,z_(m-1) 与 m+1 个提升角比例 f_0,...,f_m，
其中 f_0=0、f_m=1，定义 z_m=omega z_0。相邻中心及提升角都线性插值。
第 k 扇区使用中心 omega^k c、提升角 k Delta+theta。各扇区连续相接；
s 个扇区使中心闭合，角度净增 2 pi/n；重复 n 遍得到完整 360°，不增加扫掠并集。

比例节点允许非单调。这里的对称、闭合与有限分段只是搜索族的选择，不是
原问题强制条件，也不构成全局最优性证明。轮廓有微小数值显示余量，以免细舌被
简化裁掉；显示填充面积略大于单独报告的面积估计。采样包含检查不是严格证书。

## 尖刺与理论结论

新五射线代表方案有 12 个数值复核的急尖角，开角约 0.2660616°；
比原本地单调对照 2.2054127500 小约 0.0000183。一个净转 72° 的中心周期
累计倒转约 10.8050557°。后续约 5e-8 的局部精修保留在日志，不作为主结果。

十字仍有特别细的边界长舌及频繁分支切换，但三、五、六射线也检出了急尖角。
六射线一个净转 60° 的中心周期累计倒转约 0.9329676°。尚无简单奇偶定理。

完整文档：[理论汇总](../star-spike-structure/THEORY.md)、
[最优极限研究](../star-spike-structure/OPTIMAL_LIMIT.md)、
[大 n 完整证明](../star-spike-structure/LARGE_N_LIMIT.md)，包括：

- 固定有限解析运动的真实边界具有有限解析分解；
- 有限 PL 运动和任意连续运动具有相同面积下确界；
- 无限尖刺但维数 1、以及真正高维分形边界片的合法构造；
- 无限个统一尖锐的角所需的端点总曲率必要条件；
- 固定 n 精确最优的存在性及无限尖刺必然性仍未解决；
- 对等角单位射线，A_n 严格趋于 pi，不要求单调角度或有限运动复杂度。

## 算法与独立检查

[联合优化](../multi-shape-envelope-search/README.md)同时释放中心坐标和独立
角度节点。评价器在解析折叠事件处切分扫掠参数矩形，近似各片的端点／折叠边界
后取并。实心多边形计入初始完整内部及所有边的连续扫掠，不是只看顶点。

[独立端点凸包检查](../multi-shape-envelope-search/validate.py)不使用折叠方程：
对每根射线或整个实心多边形的相邻姿态取凸包，再加旋转插值余量。
两种方法都使用浮点 GEOS，一致性不能升级为严格区间证书。
[十字报告](../n4-envelope-search/README.md)也保留了早期直接并集和参数三角剖分检查。

## 从干净克隆复算

在仓库根目录运行：

```bash
python -m pip install -r research-requirements.txt
python multi-shape-envelope-search/test_geometry.py
python n4-envelope-search/test_envelope.py
python star-spike-structure/test_structure.py
python star-spike-structure/test_limit_research.py
python star-spike-structure/test_large_n.py
python regular-stars/scripts/validate_assets.py
python regular-stars/scripts/test_current_snapshot.py
node regular-stars/scripts/test_rotation_player.mjs

# 重建当前网页数据、配图和结果索引
python regular-stars/scripts/build_rotation_player.py
python regular-stars/scripts/export_current_results.py

# 独立复核十字，另写生成结果而不覆盖历史报告
python multi-shape-envelope-search/validate.py n4-envelope-search/joint40_from20.json --q 32 64 128 --output results/cross_recheck.generated.json
```

理论测试只检查代数和例子；严格大 n 定理由文档中的解析论证建立，不是有限
测试“证出”的。网页测试是 DOM/canvas 程序回归，不冒充浏览器截图检查。

视频程序读取最新四种射线数据，忽略新增实心图形，仍按原设定生成单周期、
15 秒、2880×2160 视频：

```bash
python regular-stars/scripts/generate_rotation_videos.py
```

部分历史种子导入／早期预览脚本保留原工作区或外部压缩包路径，以上可移植
复算不依赖它们；所需候选和搜索种子已随仓库保存。没有重新分发第三方压缩包
及其源码项目。

## 历史数据与证书

原 `n3/`、`n4-cross/`、`n5/`、`n6/` 中的候选及 result.json 原样保留，
它们是**历史基线**，不是当前结果索引。原网页保存在
[legacy-rotation-player.html](legacy-rotation-player.html)，旧完整说明和旧图
见[历史模块 README](../docs/history/regular-stars.original.zh-CN.md)。

四射线次要精确证书不变：

$$
A\le2.01915837676665297256871<2.02.
$$

它认证的是自己的构造，不是新的 2.0165604 数值运动。历史三射线 1.7675370
的窄区间仍以已保存可见循环正确为条件，详见主 README。

```bash
python regular-stars/n4-cross/verify_unit_certificate.py regular-stars/n4-cross/cross_strict_certificate_base_half_length.json --result results/cross_strict.generated.json

# 显式历史模式，不会覆盖当前网页
python regular-stars/scripts/build_rotation_player.py --legacy
node regular-stars/scripts/test_rotation_player.mjs --legacy
```

所有构建与复算命令都不会自动 commit、push 或部署网站。
