# Reproducing the sweeps · [中文](README.zh-CN.md)

[Main results](../README.md) · [Proof guide](research/README.md) · [Open the player](https://hzyhhzy.github.io/regular-star-sweeps/regular-star-sweeps.html) · [Downloadable HTML](rotation-player.html) · [Data index](current-constructions.json)

The default dataset contains one motion per ray count from three through eight, plus two filled polygons. A ray has length 1. A polygon has circumradius 1. The index stores bounds as decimal strings so that the final digits survive parsing. Its SHA-256 hashes refer to the named source files in UTF-8 with LF line endings.

## Run the checks

Start at the repository root. Use Python 3.11+ with assertions enabled. The first two commands use only the standard library. The first checks all six upper bounds, the monotone cross comparison, the finite parts of the lower bounds and the packaged results. The second regenerates the player and rechecks the upper bounds.

```sh
python regular-stars/research/verify_all.py
python regular-stars/scripts/build_rotation_player.py --verify
```

The [proof directory](research/README.md) lists standalone commands for each individual result. In particular, `verify_wings.py` alone checks the auxiliary cross shape. The finite **rigid** motion requires the additional argument and cost calculation in [verify_recipe.py](research/verify_recipe.py).

## Inspect or export poses

Open the HTML directly in a current browser. Use English or 中文, switch the loop range without losing the pose, zoom to 1024× and drag to pan. The local slider and arrow keys step through nearby intervals. **Save motion data** includes the parameters and the JavaScript motion model. It excludes the display mesh. The original certificates include the full integer polygons.

With Node.js 20+ the [CSV sampler](research/sample.mjs) uses the [same model](research/rays-model.js). Each command emits an initial point and one row per interval, including the endpoint.

```sh
node regular-stars/research/sample.mjs 3 240 > triod.csv
node regular-stars/research/sample.mjs 4 1000 --full > cross.csv
node regular-stars/research/sample.mjs triangle 360 --full > triangle.csv
```

Use `3` through `8`, `triangle` or `square`. The default interval is one closed centre loop. With `--full` a marked arm gains $2\pi$ radians. Columns give progress, centre coordinates, lifted angle and direction of the first arm or vertex. Progress is independent of angle. For the cross the global slider and CSV select poses from a much longer motion. Straight interpolation between exported rows can leave the certified sweep. To inspect individual strokes of a smaller recursive example, run the following from `regular-stars/research`.

```sh
python recipe.py --levels 68 9 --part slide --index 0 1 2
python recipe.py --levels 68 9 --part stroke --digits 80 --index 0 1 2
```

The second command uses mpmath. The nine-depth player uses bit addressing to avoid enumerating the entire tree. [Playback details](research/cross-existence.md) describe the sampling and the average thickness bound.

## Figures, video and regression tests

Back at the repository root, install the optional numerical and graphics packages and use Node.js 20+.

```sh
python -m pip install -r research-requirements.txt
python regular-stars/research/check_rays.py
node regular-stars/scripts/test_rotation_player.mjs
python regular-stars/scripts/export_current_results.py
python regular-stars/scripts/test_current_snapshot.py
python regular-stars/scripts/validate_assets.py
python regular-stars/scripts/generate_rotation_videos.py --rays 4 --height 432 --preview-only
```

The exporter writes the [overview](figures/current-overview.png), six individual figures and the index. The offline controls test uses a simulated DOM and canvas. The archived checks also test the original filled-polygon trajectories and display guards. Line widths, sampled hairs and rounded meshes are illustrative.

For MP4 output, omit `--preview-only`. The default is one 2880×2160 video per ray count, with 2.5 seconds still, 10 seconds for one loop and 2.5 seconds still. Use `--mode full-turn` for a full revolution, `--font` for a Chinese-capable font and `--ffmpeg` to select an encoder. Output goes to the ignored `regular-stars/video-output` directory. For the cross the grey and green curves follow the macro midline. Video frames use sampled poses.

## Optional numerical search

From `regular-stars/research`, build the two C++20 libraries with CMake 3.20+. The published bounds can be checked without a compiler. Use a fresh prefix for each experiment.

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --config Release
python search.py 8 build/test8 --asym --q 4 --it 30
python enclose.py build/test8_03.json build/outer8.json --verify
python optim_wings.py build/trial-cross.json --q 8 16 --it 30
python bound_wings.py seeds/wings/w0600.json build/wfold2.json --fold --q 110 --eps 3e-7 --verify
python verify_recipe.py build/wfold2.json
```

[search.py](research/search.py) varies the centre and lifted angle using visible boundary contributions from [active.cpp](research/active.cpp). The numerical estimate is checked against the independent [fold calculation](../multi-shape-envelope-search/geometry.py). [enclose.py](research/enclose.py) proposes a polygon for exact verification. A new proposal may need finer subdivision or a larger buffer. For four rays the generic search starts at the older direct motion. Use [optim_wings.py](research/optim_wings.py) for the current sliding model. The last two commands reproduce the retained cross input independently of the trial optimization. Re-running a local optimizer need not return the same nodes.

## Archive

- [September player](rotation-player-2026-09.html) and [September index](constructions-2026-09.json) retain the earlier ray comparisons and both [filled polygon candidates](../multi-shape-envelope-search/README.md).
- [Original player](legacy-rotation-player.html), [three rays](n3/), [four rays](n4-cross/), [five rays](n5/) and [six rays](n6/) preserve older paths and certificates. The older scripts live in [scripts](scripts/). Use `--legacy` with the player builder or control test for the original player.
- [Spike analysis](../star-spike-structure/THEORY.md), [historical module notes](../docs/history/regular-stars.original.md) and [original analytic calculation](../docs/TECHNICAL.md) document the earlier methods.
