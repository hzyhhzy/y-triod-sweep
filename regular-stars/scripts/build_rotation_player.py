"""Build the standalone n=3,4,5,6 path-progress rotation player."""

from __future__ import annotations

import argparse
import json
import math
import runpy
import sys
from pathlib import Path

import numpy as np

from search_equal_rays import shapely, swept_geometry


MODULE = Path(__file__).resolve().parents[1]
CANDIDATES = {
    3: MODULE / "n3" / "candidate_unit_rays.json",
    4: MODULE / "n4-cross" / "candidate_unit_rays.json",
    5: MODULE / "n5" / "candidate_unit_rays.json",
    6: MODULE / "n6" / "candidate_unit_rays.json",
}
REPORTED_AREAS = {
    3: "1.7675142",
    4: "2.0177317",
    5: "2.2070174",
    6: "2.3165623",
}


def rounded_ring(coordinates, digits: int = 7) -> list[list[float]]:
    return [[round(float(x), digits), round(float(y), digits)] for x, y in coordinates]


def ring_area(coordinates) -> float:
    points = np.asarray(coordinates, dtype=float)
    return 0.5 * abs(float(np.dot(points[:, 0], np.roll(points[:, 1], -1)) - np.dot(points[:, 1], np.roll(points[:, 0], -1))))


def polygon_payload(geometry) -> list[dict[str, list]]:
    if geometry.geom_type == "Polygon":
        polygons = [geometry]
    elif geometry.geom_type == "MultiPolygon":
        polygons = list(geometry.geoms)
    else:
        polygons = [part for part in geometry.geoms if part.geom_type == "Polygon"]
    return [
        {
            "outer": rounded_ring(polygon.exterior.coords),
            # Finite strip unions can contain zero-area, three-point rings from
            # coordinate snapping.  They are numerical topology artefacts, not
            # visible holes, and are omitted just as in plot_candidate.py.
            "holes": [rounded_ring(ring.coords) for ring in polygon.interiors if ring_area(ring.coords) > 1e-9],
        }
        for polygon in polygons
    ]


def conservative_display_outline(geometry, tolerance: float, interpolation_guard: float):
    """Return a compact outline that still contains the sampled sweep.

    ``simplify(..., preserve_topology=True)`` preserves polygon topology, not
    set containment.  In particular, it used to shave a thin tongue off the
    four-ray sweep at its initial left-facing arm.  Buffering the simplified
    outline by the same Hausdorff tolerance keeps the payload small while
    making it an outer display envelope.
    """
    outline = (
        geometry.simplify(tolerance, preserve_topology=True)
        if tolerance > 0
        else geometry
    )
    # The guard also covers the circular-arc/chord error between q samples and
    # the final seven-decimal coordinate serialization.
    rounding_guard = 2e-7
    outline = outline.buffer(
        max(0.0, tolerance) + interpolation_guard + rounding_guard,
        quad_segs=2,
        join_style="mitre",
    )
    if not outline.covers(geometry):
        missing = geometry.difference(outline)
        raise ValueError(
            "display-outline simplification lost part of the sampled sweep "
            f"(missing area {missing.area:.17g})"
        )
    return outline


def payload_as_geometry(payload: list[dict[str, list]]):
    """Rebuild a payload after decimal rounding for a containment check."""
    polygons = [shapely.Polygon(item["outer"], item["holes"]) for item in payload]
    return shapely.union_all(polygons)


def build_dataset(n: int, q: int, simplify: float) -> dict:
    raw = json.loads(CANDIDATES[n].read_text(encoding="utf-8"))
    if int(raw["n_arms"]) != n or float(raw["arm_length"]) != 1.0:
        raise ValueError(f"n={n} candidate is not in the unit-ray normalization")
    base = np.asarray([complex(*point) for point in raw["sector_knots_re_im"]])
    fractions = np.asarray(raw["sector_orientation_fractions"], dtype=float)
    if len(fractions) != len(base) + 1:
        raise ValueError(f"n={n} candidate has incompatible path and timing arrays")
    symmetry = int(raw.get("symmetry_order", n + 1))
    maximum_substep_angle = (
        float(np.max(np.abs(np.diff(fractions))))
        * 2.0
        * math.pi
        / (n * symmetry * q)
    )
    # Linear interpolation of a C^2 unit-circle arc has error at most
    # max|u''|/8 = delta_angle^2/8.  This makes the display envelope cover the
    # continuous pose interpolation, not just the q sample poses.
    interpolation_guard = maximum_substep_angle**2 / 8.0
    sampled_sweep = swept_geometry(base, fractions, n, q, arm_length=1.0)
    # The four-ray outline has only about five thousand q=32 vertices and its
    # very thin boundary tongues are the feature users zoom in to inspect.
    # Keep those vertices; the smooth n=3,5,6 outlines are much larger and use
    # the compact conservative simplification above.
    display_simplify = 0.0 if n == 4 else simplify
    geometry = conservative_display_outline(
        sampled_sweep,
        display_simplify,
        interpolation_guard,
    )
    polygons = polygon_payload(geometry)
    rounded_geometry = payload_as_geometry(polygons)
    if not rounded_geometry.covers(sampled_sweep):
        missing = sampled_sweep.difference(rounded_geometry)
        raise ValueError(
            "rounded display payload lost part of the sampled sweep "
            f"for n={n} (missing area {missing.area:.17g})"
        )
    min_x, min_y, max_x, max_y = map(float, rounded_geometry.bounds)
    return {
        "n": n,
        "symmetry": symmetry,
        "area": REPORTED_AREAS[n],
        "outlineQ": q,
        "backtracking": bool(np.any(np.diff(fractions) < 0)),
        "base": [[round(float(z.real), 12), round(float(z.imag), 12)] for z in base],
        "fractions": [round(float(value), 14) for value in fractions],
        "polygons": polygons,
        "bounds": [min_x, min_y, max_x, max_y],
    }


HTML_TEMPLATE = r'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Regular unit-ray star path player</title>
  <style>
    :root {
      color-scheme: light dark;
      --page: #f7f9fc;
      --panel: #ffffff;
      --text: #182230;
      --muted: #5d6b7b;
      --border: #d7dee8;
      --sweep: #c8e1ff;
      --sweep-stroke: #247bd1;
      --ray: #0b63ce;
      --tagged: #e36a16;
      --trail: #46596f;
      --button: #eef3f9;
      --button-active: #1468c8;
      --button-active-text: #ffffff;
    }
    @media (prefers-color-scheme: dark) {
      :root {
        --page: #10151c;
        --panel: #171e27;
        --text: #edf3fb;
        --muted: #a9b6c6;
        --border: #354151;
        --sweep: #173d68;
        --sweep-stroke: #63aaf5;
        --ray: #78b7ff;
        --tagged: #ff9a52;
        --trail: #a4b1c1;
        --button: #222c38;
        --button-active: #78b7ff;
        --button-active-text: #0d1722;
      }
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      background: var(--page);
      color: var(--text);
      font: 16px/1.45 system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    }
    main { width: min(980px, 100%); margin: 0 auto; padding: 24px 16px 32px; }
    h1 { margin: 0 0 6px; font-size: clamp(1.35rem, 3vw, 2rem); font-weight: 650; }
    .repo-link { margin: 0 0 6px; }
    .repo-link a { color: var(--button-active); }
    .intro { margin: 0 0 18px; color: var(--muted); }
    .toolbar { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; margin-bottom: 8px; }
    .star-choice { display: flex; flex-wrap: wrap; gap: 6px; }
    button {
      border: 1px solid var(--border);
      border-radius: 7px;
      background: var(--button);
      color: var(--text);
      padding: 7px 12px;
      font: inherit;
      cursor: pointer;
    }
    button[aria-pressed="true"] { background: var(--button-active); color: var(--button-active-text); border-color: var(--button-active); }
    button:focus-visible, input:focus-visible { outline: 3px solid color-mix(in srgb, var(--button-active) 45%, transparent); outline-offset: 2px; }
    .mode-toggle {
      display: inline-flex;
      align-items: center;
      gap: 7px;
      min-height: 30px;
      padding: 3px 8px;
      border: 1px solid var(--border);
      border-radius: 7px;
      background: var(--button);
      font-size: .9rem;
      cursor: pointer;
    }
    .mode-toggle input { width: 1.05rem; height: 1.05rem; margin: 0; accent-color: var(--button-active); }
    .mode-help, .view-help { margin: 0; color: var(--muted); font-size: .9rem; }
    .mode-help { margin-top: 6px; }
    .player {
      background: var(--panel);
      border: 1px solid var(--border);
      border-radius: 12px;
      overflow: hidden;
    }
    .canvas-wrap { width: 100%; aspect-ratio: 16 / 10; min-height: 300px; }
    canvas { display: block; width: 100%; height: 100%; cursor: grab; touch-action: none; }
    canvas.dragging { cursor: grabbing; }
    .controls { border-top: 1px solid var(--border); padding: 14px 16px 16px; }
    .range-label { display: flex; justify-content: space-between; align-items: baseline; gap: 16px; margin-bottom: 5px; }
    .range-heading { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; }
    .range-label strong { font-weight: 650; }
    .range-label output { color: var(--muted); font-variant-numeric: tabular-nums; }
    input[type="range"] { width: 100%; accent-color: var(--button-active); }
    .status { display: flex; flex-wrap: wrap; gap: 8px 20px; margin-top: 10px; color: var(--muted); font-variant-numeric: tabular-nums; }
    .status strong { color: var(--text); font-weight: 600; }
    .legend { display: flex; flex-wrap: wrap; gap: 8px 18px; margin-top: 9px; color: var(--muted); font-size: .9rem; }
    .key { display: inline-flex; align-items: center; gap: 6px; }
    .swatch { display: inline-block; width: 24px; height: 3px; border-radius: 2px; background: var(--ray); }
    .swatch.tagged { background: var(--tagged); }
    .swatch.path { height: 0; border-top: 2px dashed var(--trail); background: transparent; }
    @media (max-width: 560px) {
      main { padding: 16px 10px 24px; }
      .canvas-wrap { aspect-ratio: 1 / 1; min-height: 280px; }
      .range-label { align-items: flex-start; flex-direction: column; gap: 0; }
    }
  </style>
</head>
<body>
<main>
  <h1>Regular-star path player · 正则星形路径播放器</h1>
  <p class="repo-link"><a href="https://github.com/hzyhhzy/y-triod-sweep">Research repository · 研究项目仓库</a></p>
  <p class="intro">The slider is path progress, not orientation angle, so the four-ray candidate can visibly retreat and advance. 滑块表示路径进度而非角度，因此能忠实显示四射线的回转。</p>
  <div class="toolbar">
    <div class="star-choice" role="group" aria-label="Number of unit rays">
      <button type="button" data-n="3" aria-pressed="true">3 rays</button>
      <button type="button" data-n="4" aria-pressed="false">4 rays</button>
      <button type="button" data-n="5" aria-pressed="false">5 rays</button>
      <button type="button" data-n="6" aria-pressed="false">6 rays</button>
    </div>
    <button type="button" id="play">Play · 播放</button>
    <button type="button" id="reset">Reset path · 路径归零</button>
    <button type="button" id="reset-view">Reset view · 视图复位</button>
  </div>
  <section class="player" aria-label="Interactive unit-ray star motion">
    <div class="canvas-wrap"><canvas id="motion" role="img" aria-label="Swept region, centre loop, and current unit-ray star pose; use the wheel to zoom and drag to pan"></canvas></div>
    <div class="controls">
      <div class="range-label">
        <div class="range-heading">
          <label for="progress"><strong>Path progress · 路径进度</strong></label>
          <label class="mode-toggle"><input id="single-loop" type="checkbox" checked><span>One centre loop · 单次中心环</span></label>
        </div>
        <output id="progress-value" for="progress">0.00%</output>
      </div>
      <input id="progress" type="range" min="0" max="10000" step="1" value="0">
      <p class="mode-help">On (default): one closed centre loop and a lifted turn of 360°/n. Off: n identical loop repetitions and a literal 360° turn. Switching modes preserves the current pose. 开启（默认）：中心闭环只走一遍，提升角增加 360°/n；关闭：重复 n 遍，真正转满 360°；切换时自动换算进度，当前姿态不变。</p>
      <div class="status" id="status" aria-live="polite">
        <span>Area · 面积 <strong id="area"></strong></span>
        <span>Sweep outline · 扫掠轮廓 <strong id="resolution"></strong></span>
        <span>Centre-loop repetition · 中心环重复 <strong id="loop"></strong></span>
        <span>Lifted orientation · 提升角 <strong id="angle"></strong></span>
        <span>Local turn · 局部转向 <strong id="direction"></strong></span>
        <span>Zoom · 缩放 <strong id="zoom">1.00×</strong></span>
      </div>
      <p class="view-help">Mouse wheel to zoom; drag the view to pan. 鼠标滚轮缩放；按住并拖动可平移视图。</p>
      <div class="legend" aria-label="Legend">
        <span class="key"><span class="swatch tagged"></span>tagged material ray · 标记射线</span>
        <span class="key"><span class="swatch"></span>other rays · 其余射线</span>
        <span class="key"><span class="swatch path"></span>closed centre loop · 闭合中心环</span>
      </div>
    </div>
  </section>
  <noscript>This player requires JavaScript. 此播放器需要 JavaScript。</noscript>
</main>
<script>
"use strict";
const DATA = __DATA__;
const canvas = document.getElementById("motion");
const context = canvas.getContext("2d");
const progress = document.getElementById("progress");
const progressValue = document.getElementById("progress-value");
const areaValue = document.getElementById("area");
const resolutionValue = document.getElementById("resolution");
const loopValue = document.getElementById("loop");
const angleValue = document.getElementById("angle");
const directionValue = document.getElementById("direction");
const zoomValue = document.getElementById("zoom");
const playButton = document.getElementById("play");
const resetButton = document.getElementById("reset");
const resetViewButton = document.getElementById("reset-view");
const singleLoopToggle = document.getElementById("single-loop");
const choiceButtons = Array.from(document.querySelectorAll("[data-n]"));
let selectedN = 3;
let playing = false;
let animationStart = 0;
let animationOrigin = 0;
let animationFrame = 0;
let cssWidth = 1;
let cssHeight = 1;
let viewZoom = 1;
let viewPanX = 0;
let viewPanY = 0;
let dragPointer = null;
let dragClientX = 0;
let dragClientY = 0;
let singleLoopOffset = 0;
const loopCache = new Map();

function rotate(point, angle) {
  const cosine = Math.cos(angle);
  const sine = Math.sin(angle);
  return [point[0] * cosine - point[1] * sine, point[0] * sine + point[1] * cosine];
}

function loopMotion(dataset, position) {
  const n = dataset.n;
  const symmetry = dataset.symmetry;
  if (position >= 1) return { centre: dataset.base[0], angle: 2 * Math.PI / n };
  const sectorPosition = Math.max(0, position) * symmetry;
  const sector = Math.min(symmetry - 1, Math.floor(sectorPosition));
  const withinSector = sectorPosition - sector;
  const segmentPosition = withinSector * dataset.base.length;
  const segment = Math.min(dataset.base.length - 1, Math.floor(segmentPosition));
  const alpha = segmentPosition - segment;
  const sectorAngle = -2 * Math.PI * sector / symmetry;
  const start = rotate(dataset.base[segment], sectorAngle);
  const finish = segment + 1 < dataset.base.length
    ? rotate(dataset.base[segment + 1], sectorAngle)
    : rotate(dataset.base[0], sectorAngle - 2 * Math.PI / symmetry);
  const centre = [start[0] + alpha * (finish[0] - start[0]), start[1] + alpha * (finish[1] - start[1])];
  const f0 = dataset.fractions[segment];
  const f1 = dataset.fractions[segment + 1];
  const localFraction = f0 + alpha * (f1 - f0);
  const delta = 2 * Math.PI / (n * symmetry);
  return { centre, angle: (sector + localFraction) * delta };
}

function fullPhase(dataset, position) {
  if (position >= 1) return { repetition: dataset.n - 1, local: 1 };
  const total = Math.max(0, position) * dataset.n;
  let repetition = Math.floor(total);
  let local = total - repetition;
  if (repetition > 0 && local < 1e-10) {
    repetition -= 1;
    local = 1;
  }
  return { repetition, local };
}

function fullMotion(dataset, position) {
  const phase = fullPhase(dataset, position);
  const state = loopMotion(dataset, phase.local);
  return {
    centre: state.centre,
    angle: state.angle + phase.repetition * 2 * Math.PI / dataset.n,
    repetition: phase.repetition + 1,
    local: phase.local,
  };
}

function sliderMotion(dataset, position) {
  if (!singleLoopToggle.checked) return fullMotion(dataset, position);
  const state = loopMotion(dataset, position);
  return {
    ...state,
    angle: state.angle + singleLoopOffset * 2 * Math.PI / dataset.n,
    repetition: 1,
    local: position >= 1 ? 1 : Math.max(0, position),
  };
}

function cachedLoop(dataset) {
  if (!loopCache.has(dataset.n)) {
    const samples = Math.max(720, dataset.base.length * dataset.symmetry * 2);
    const points = [];
    for (let index = 0; index <= samples; index += 1) points.push(loopMotion(dataset, index / samples).centre);
    loopCache.set(dataset.n, points);
  }
  return loopCache.get(dataset.n);
}

function palette() {
  const style = getComputedStyle(document.documentElement);
  const value = name => style.getPropertyValue(name).trim();
  return { panel: value("--panel"), sweep: value("--sweep"), sweepStroke: value("--sweep-stroke"), ray: value("--ray"), tagged: value("--tagged"), trail: value("--trail") };
}

function transformFor(dataset) {
  const [minX, minY, maxX, maxY] = dataset.bounds;
  const width = maxX - minX;
  const height = maxY - minY;
  const padding = Math.max(26, Math.min(cssWidth, cssHeight) * 0.055);
  const scale = Math.min((cssWidth - 2 * padding) / width, (cssHeight - 2 * padding) / height);
  const centreX = (minX + maxX) / 2;
  const centreY = (minY + maxY) / 2;
  return point => [
    cssWidth / 2 + viewPanX + (point[0] - centreX) * scale * viewZoom,
    cssHeight / 2 + viewPanY - (point[1] - centreY) * scale * viewZoom,
  ];
}

function traceRing(ring, project) {
  if (!ring.length) return;
  const first = project(ring[0]);
  context.moveTo(first[0], first[1]);
  for (let index = 1; index < ring.length; index += 1) {
    const point = project(ring[index]);
    context.lineTo(point[0], point[1]);
  }
  context.closePath();
}

function strokePolyline(points, project, stopIndex) {
  if (stopIndex < 1) return;
  context.beginPath();
  const first = project(points[0]);
  context.moveTo(first[0], first[1]);
  for (let index = 1; index <= stopIndex; index += 1) {
    const point = project(points[index]);
    context.lineTo(point[0], point[1]);
  }
  context.stroke();
}

function localDirection(dataset, value) {
  const epsilon = 1e-6;
  const lower = Math.max(0, value - epsilon);
  const upper = Math.min(1, value + epsilon);
  const change = sliderMotion(dataset, upper).angle - sliderMotion(dataset, lower).angle;
  if (change < -1e-9) return "backward · 回转";
  if (change > 1e-9) return "forward · 正转";
  return "stationary · 暂停";
}

function draw() {
  const dataset = DATA[String(selectedN)];
  const value = Number(progress.value) / Number(progress.max);
  const state = sliderMotion(dataset, value);
  const colours = palette();
  const project = transformFor(dataset);
  context.clearRect(0, 0, cssWidth, cssHeight);
  context.fillStyle = colours.panel;
  context.fillRect(0, 0, cssWidth, cssHeight);

  context.beginPath();
  for (const polygon of dataset.polygons) {
    traceRing(polygon.outer, project);
    for (const hole of polygon.holes) traceRing(hole, project);
  }
  context.fillStyle = colours.sweep;
  context.fill("evenodd");
  context.strokeStyle = colours.sweepStroke;
  context.lineWidth = 1.5;
  context.stroke();

  const loop = cachedLoop(dataset);
  context.strokeStyle = colours.trail;
  context.lineWidth = 1.35;
  context.setLineDash([6, 6]);
  strokePolyline(loop, project, loop.length - 1);
  context.setLineDash([]);
  context.strokeStyle = colours.tagged;
  context.lineWidth = 2.1;
  strokePolyline(loop, project, Math.max(1, Math.floor(state.local * (loop.length - 1))));

  const centre = project(state.centre);
  for (let ray = selectedN - 1; ray >= 0; ray -= 1) {
    const theta = state.angle + 2 * Math.PI * ray / selectedN;
    const endpointWorld = [state.centre[0] + Math.cos(theta), state.centre[1] + Math.sin(theta)];
    const endpoint = project(endpointWorld);
    context.beginPath();
    context.moveTo(centre[0], centre[1]);
    context.lineTo(endpoint[0], endpoint[1]);
    context.strokeStyle = ray === 0 ? colours.tagged : colours.ray;
    context.lineWidth = ray === 0 ? 3.4 : 2.4;
    context.stroke();
    if (ray === 0) {
      context.beginPath();
      context.arc(endpoint[0], endpoint[1], 4.1, 0, 2 * Math.PI);
      context.fillStyle = colours.tagged;
      context.fill();
    }
  }
  context.beginPath();
  context.arc(centre[0], centre[1], 4.2, 0, 2 * Math.PI);
  context.fillStyle = colours.ray;
  context.fill();

  progressValue.value = `${(100 * value).toFixed(2)}%`;
  areaValue.textContent = `≈ ${dataset.area}`;
  resolutionValue.textContent = `q = ${dataset.outlineQ}`;
  loopValue.textContent = `${state.repetition} / ${singleLoopToggle.checked ? 1 : selectedN}`;
  angleValue.textContent = `${(state.angle * 180 / Math.PI).toFixed(7)}°`;
  directionValue.textContent = localDirection(dataset, value);
  zoomValue.textContent = `${viewZoom.toFixed(2)}×`;
  progress.setAttribute("aria-valuetext", `${(100 * value).toFixed(2)} percent; lifted orientation ${(state.angle * 180 / Math.PI).toFixed(7)} degrees`);
}

function resetView(redraw = true) {
  viewZoom = 1;
  viewPanX = 0;
  viewPanY = 0;
  if (redraw) draw();
}

function resize() {
  const box = canvas.getBoundingClientRect();
  cssWidth = Math.max(1, box.width);
  cssHeight = Math.max(1, box.height);
  const ratio = Math.min(2, window.devicePixelRatio || 1);
  canvas.width = Math.round(cssWidth * ratio);
  canvas.height = Math.round(cssHeight * ratio);
  context.setTransform(ratio, 0, 0, ratio, 0, 0);
  draw();
}

function setPlaying(value) {
  if (!value && animationFrame) {
    cancelAnimationFrame(animationFrame);
    animationFrame = 0;
  }
  playing = value;
  playButton.textContent = playing ? "Pause · 暂停" : "Play · 播放";
  if (playing) {
    animationStart = performance.now();
    animationOrigin = Number(progress.value) / Number(progress.max);
    animationFrame = requestAnimationFrame(animate);
  }
}

function animate(timestamp) {
  if (!playing) return;
  const value = animationOrigin + (timestamp - animationStart) / 16000;
  if (value >= 1) {
    progress.value = progress.max;
    draw();
    setPlaying(false);
    return;
  }
  progress.value = String(Math.round(value * Number(progress.max)));
  draw();
  animationFrame = requestAnimationFrame(animate);
}

choiceButtons.forEach(button => button.addEventListener("click", () => {
  selectedN = Number(button.dataset.n);
  choiceButtons.forEach(item => item.setAttribute("aria-pressed", String(item === button)));
  progress.value = "0";
  singleLoopOffset = 0;
  setPlaying(false);
  resetView(false);
  draw();
}));
progress.addEventListener("input", () => { if (playing) setPlaying(false); draw(); });
singleLoopToggle.addEventListener("change", () => {
  if (playing) setPlaying(false);
  const dataset = DATA[String(selectedN)];
  const maximum = Number(progress.max);
  const value = Number(progress.value) / maximum;
  if (singleLoopToggle.checked) {
    const phase = fullPhase(dataset, value);
    singleLoopOffset = phase.repetition;
    progress.value = String(phase.local * maximum);
  } else {
    progress.value = String((singleLoopOffset + value) * maximum / dataset.n);
  }
  draw();
});
playButton.addEventListener("click", () => {
  if (!playing && Number(progress.value) >= Number(progress.max)) progress.value = "0";
  setPlaying(!playing);
});
resetButton.addEventListener("click", () => { setPlaying(false); progress.value = "0"; singleLoopOffset = 0; draw(); });
resetViewButton.addEventListener("click", () => resetView());
canvas.addEventListener("wheel", event => {
  event.preventDefault();
  const rect = canvas.getBoundingClientRect();
  const cursorX = event.clientX - rect.left;
  const cursorY = event.clientY - rect.top;
  const oldZoom = viewZoom;
  const nextZoom = Math.min(1024, Math.max(0.5, oldZoom * Math.exp(-event.deltaY * 0.0015)));
  const factor = nextZoom / oldZoom;
  viewPanX = cursorX - cssWidth / 2 - factor * (cursorX - cssWidth / 2 - viewPanX);
  viewPanY = cursorY - cssHeight / 2 - factor * (cursorY - cssHeight / 2 - viewPanY);
  viewZoom = nextZoom;
  draw();
}, { passive: false });
canvas.addEventListener("pointerdown", event => {
  if (event.button !== undefined && event.button !== 0) return;
  dragPointer = event.pointerId;
  dragClientX = event.clientX;
  dragClientY = event.clientY;
  canvas.setPointerCapture(event.pointerId);
  canvas.classList.add("dragging");
});
canvas.addEventListener("pointermove", event => {
  if (event.pointerId !== dragPointer) return;
  viewPanX += event.clientX - dragClientX;
  viewPanY += event.clientY - dragClientY;
  dragClientX = event.clientX;
  dragClientY = event.clientY;
  draw();
});
function finishDrag(event) {
  if (event.pointerId !== dragPointer) return;
  dragPointer = null;
  canvas.releasePointerCapture(event.pointerId);
  canvas.classList.remove("dragging");
}
canvas.addEventListener("pointerup", finishDrag);
canvas.addEventListener("pointercancel", finishDrag);
new ResizeObserver(resize).observe(canvas.parentElement);
window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", draw);
</script>
</body>
</html>
'''


def main() -> None:
    # Keep the original builder (including the thin-tongue containment fix)
    # available explicitly, but never overwrite current results with old data.
    if "--legacy" not in sys.argv:
        if len(sys.argv) != 1:
            raise SystemExit("The current builder has fixed display settings. Use --legacy for historical --q/--output options.")
        builder = MODULE.parent / "multi-shape-envelope-search/build_player.py"
        sys.path.insert(0, str(builder.parent))
        runpy.run_path(str(builder), run_name="__main__")
        return
    sys.argv.remove("--legacy")
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=MODULE / "legacy-rotation-player.html")
    parser.add_argument("--q", type=int, default=32, help="finite sweep subdivisions per path interval")
    parser.add_argument("--simplify", type=float, default=4e-4, help="boundary simplification tolerance")
    args = parser.parse_args()
    if args.output.resolve() == (MODULE / "rotation-player.html").resolve():
        raise SystemExit("Refusing to replace the current player with historical datasets.")
    payload = {str(n): build_dataset(n, args.q, args.simplify) for n in CANDIDATES}
    html = HTML_TEMPLATE.replace("__DATA__", json.dumps(payload, separators=(",", ":")))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(html, encoding="utf-8")
    print(json.dumps({"output": str(args.output), "bytes": args.output.stat().st_size, "q": args.q}))


if __name__ == "__main__":
    main()
