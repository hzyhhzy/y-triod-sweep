# 扫掠结果复现指南 · [English](README.md)

[主要结果](../README.zh-CN.md) · [证明目录](research/README.zh-CN.md) · [打开交互页](https://hzyhhzy.github.io/regular-star-sweeps/regular-star-sweeps.html) · [单文件 HTML](rotation-player.html) · [数据索引](current-constructions.json)

三至八射线各保留一条当前展示路径，另有两种实心多边形。射线长 1，多边形外接圆半径为 1。数据索引用十进制字符串保存上下界，以保留末位数字。各项 SHA-256 对应所列源文件，统一采用 UTF-8 和 LF 换行。

## 复核面积

以下命令从仓库根目录运行。使用 Python 3.11 或更高版本并开启断言，前两条只依赖标准库。第一条检查六组上界、单调十字的对照结果、下界所需的有限计算，以及已发布数据是否一致。第二条重新生成播放器，并重跑六组上界检查。

```sh
python regular-stars/research/verify_all.py
python regular-stars/scripts/build_rotation_player.py --verify
```

[证明目录](research/README.zh-CN.md)列出各结果独立复核的方法。特别地，单独运行 `verify_wings.py` 只检查十字的辅助图形。验证**完整刚体的有限运动**还需要二分证明和 [verify_recipe.py](research/verify_recipe.py) 的外伸面积递推。

## 观察和导出轨迹

用现代浏览器直接打开 HTML。默认英文，支持中文切换。单环与整周互切时保持姿态，滚轮最多放大 1024 倍，可拖动平移。局部滑块和方向键用于查看相邻动作。「导出当前运动数据」包含运动参数和 JavaScript 模型，显示网格另存于网页中。完整整数外包在原始证书内。

用 Node.js 20 或更高版本运行 [CSV 导出程序](research/sample.mjs)，它与网页使用[同一套运动公式](research/rays-model.js)。每次输出起点和各段末点。

```sh
node regular-stars/research/sample.mjs 3 240 > triod.csv
node regular-stars/research/sample.mjs 4 1000 --full > cross.csv
node regular-stars/research/sample.mjs triangle 360 --full > triangle.csv
```

可选参数为 `3` 至 `8`、`triangle` 或 `square`。默认输出一环，加 `--full` 后标记臂转满 $2\pi$ 弧度。每行依次为路径进度、中心横纵坐标、提升角和第一根臂或第一个顶点的方向角。进度与角度分开计量。十字的全局滑块和 CSV 只选取漫长运动中的部分真实姿态，直接在相邻导出行间插值可能越出已证外包。要检查较浅的递归，可在 `regular-stars/research` 中运行

```sh
python recipe.py --levels 68 9 --part slide --index 0 1 2
python recipe.py --levels 68 9 --part stroke --digits 80 --index 0 1 2
```

第二条命令依赖 mpmath。九层递归使用二进制寻址，避免枚举所有节点。[播放说明](research/cross-existence.md)介绍了抽样方法和细刺平均厚度的上界。

## 配图、视频和回归测试

回到仓库根目录，安装可选数值和绘图库，并使用 Node.js 20 或更高版本。

```sh
python -m pip install -r research-requirements.txt
python regular-stars/research/check_rays.py
node regular-stars/scripts/test_rotation_player.mjs
python regular-stars/scripts/export_current_results.py
python regular-stars/scripts/test_current_snapshot.py
python regular-stars/scripts/validate_assets.py
python regular-stars/scripts/generate_rotation_videos.py --rays 4 --height 432 --preview-only
```

导出程序会生成[对照图](figures/current-overview.png)、六张单图与结果索引。控件测试使用模拟 DOM 和画布。旧版检查也会覆盖实心多边形的轨迹与显示余量。线宽、抽样细刺和取整轮廓只用于说明。

去掉 `--preview-only` 即可输出 MP4。默认每个射线数生成一个 2880×2160 视频，首尾各静止 2.5 秒，中间 10 秒走一环。`--mode full-turn` 改为一整周，`--font` 指定中文字体，`--ffmpeg` 指定编码器。成品保存在 Git 忽略的 `regular-stars/video-output`。十字的灰线和绿线表示滑动中线，画面抽样展示真实姿态。

## 可选的数值搜索

在 `regular-stars/research` 中用 CMake 3.20 或更高版本编译两套 C++20 动态库。核验已发布的上界无需编译。每次实验请使用新的输出文件名。

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --config Release
python search.py 8 build/test8 --asym --q 4 --it 30
python enclose.py build/test8_03.json build/outer8.json --verify
python optim_wings.py build/trial-cross.json --q 8 16 --it 30
python bound_wings.py seeds/wings/w0600.json build/wfold2.json --fold --q 110 --eps 3e-7 --verify
python verify_recipe.py build/wfold2.json
```

[search.py](research/search.py)用 [active.cpp](research/active.cpp) 计算可见边界对面积的贡献，联合调整中心和提升角，随后用独立的[折叠曲线计算](../multi-shape-envelope-search/geometry.py)作数值复核。[enclose.py](research/enclose.py)提出多边形供整数程序验证。新候选若不通过，可能需要更细的划分或更大余量。四射线的通用搜索从早期直接运动出发，现有滑动模型请用 [optim_wings.py](research/optim_wings.py)。最后两条命令从保留的节点重建十字外包并复核，不依赖刚才的试验搜索。局部优化重跑时可能得到不同节点。

## 历史资料

- [九月播放器](rotation-player-2026-09.html)和[九月数据索引](constructions-2026-09.json)保留早期射线对照和两种[实心多边形候选](../multi-shape-envelope-search/README.md)。
- [最早的播放器](legacy-rotation-player.html)、[三射线](n3/)、[四射线](n4-cross/)、[五射线](n5/)、[六射线](n6/)保存了旧轨迹和证书。旧脚本位于 [scripts](scripts/)。给播放器生成和控件测试命令加入 `--legacy` 即可选择原版。
- 另见[尖刺研究](../star-spike-structure/THEORY.md)、[历史模块说明](../docs/history/regular-stars.original.zh-CN.md)和[最初的解析计算](../docs/TECHNICAL.zh-CN.md)。
