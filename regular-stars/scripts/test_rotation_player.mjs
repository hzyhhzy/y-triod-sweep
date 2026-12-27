"use strict";

import assert from "node:assert/strict";
import fs from "node:fs";
import vm from "node:vm";
import { fileURLToPath } from "node:url";
import path from "node:path";


const scriptDirectory = path.dirname(fileURLToPath(import.meta.url));
if (!process.argv.includes("--legacy")) {
  await import("../research/test_ui.mjs");
  process.argv.push("--no-report");
  await import("../../multi-shape-envelope-search/test_player.mjs");
  process.exit(0);
}
const playerPath = path.join(scriptDirectory, "..", "legacy-rotation-player.html");
const html = fs.readFileSync(playerPath, "utf8");
assert.ok(html.length < 1_000_000, "player should remain a compact single file");
assert.equal(/<script\s+src=/i.test(html), false, "player must not load external scripts");
assert.equal(/\b(?:fetch|XMLHttpRequest|WebSocket)\s*\(/.test(html), false, "player must not fetch external data");

const scriptMatches = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)];
assert.equal(scriptMatches.length, 1, "expected one inline program");
const program = scriptMatches[0][1];
new vm.Script(program);
const dataMatch = program.match(/const DATA = (\{.*\});\r?\nconst canvas/s);
assert.ok(dataMatch, "embedded data object not found");
const data = JSON.parse(dataMatch[1]);
assert.deepEqual(Object.keys(data), ["3", "4", "5", "6"]);

class MockElement {
  constructor(id = "") {
    this.id = id;
    this.value = "";
    this.max = "";
    this.dataset = {};
    this.attributes = new Map();
    this.listeners = new Map();
    this.textContent = "";
    this.parentElement = null;
    this.checked = false;
    this.capturedPointer = null;
    const classes = new Set();
    this.classList = {
      add: name => classes.add(name),
      remove: name => classes.delete(name),
      contains: name => classes.has(name),
    };
  }
  addEventListener(type, listener) { this.listeners.set(type, listener); }
  dispatch(type, values = {}) {
    const event = {
      type,
      target: this,
      defaultPrevented: false,
      preventDefault() { this.defaultPrevented = true; },
      ...values,
    };
    this.listeners.get(type)?.(event);
    return event;
  }
  setAttribute(name, value) { this.attributes.set(name, String(value)); }
  getAttribute(name) { return this.attributes.get(name) ?? null; }
  setPointerCapture(pointerId) { this.capturedPointer = pointerId; }
  releasePointerCapture(pointerId) { if (this.capturedPointer === pointerId) this.capturedPointer = null; }
}

const drawCounts = { lineTo: 0, stroke: 0, fill: 0 };
const mockContext = {
  clearRect() {}, fillRect() {}, beginPath() {}, moveTo() {}, closePath() {}, setLineDash() {}, arc() {}, setTransform() {},
  lineTo() { drawCounts.lineTo += 1; },
  stroke() { drawCounts.stroke += 1; },
  fill() { drawCounts.fill += 1; },
};

const canvas = new MockElement("motion");
canvas.getContext = () => mockContext;
let mockWidth = 960;
let mockHeight = 600;
let resizeCallback = null;
canvas.getBoundingClientRect = () => ({ width: mockWidth, height: mockHeight, left: 0, top: 0 });
canvas.parentElement = { getBoundingClientRect: () => ({ width: mockWidth, height: mockHeight }) };
const progress = new MockElement("progress");
progress.value = "0";
progress.max = "10000";
const singleLoop = new MockElement("single-loop");
singleLoop.checked = true;
const ids = {
  motion: canvas,
  progress,
  "progress-value": new MockElement("progress-value"),
  area: new MockElement("area"),
  resolution: new MockElement("resolution"),
  loop: new MockElement("loop"),
  angle: new MockElement("angle"),
  direction: new MockElement("direction"),
  zoom: new MockElement("zoom"),
  play: new MockElement("play"),
  reset: new MockElement("reset"),
  "reset-view": new MockElement("reset-view"),
  "single-loop": singleLoop,
  status: new MockElement("status"),
};
const buttons = [3, 4, 5, 6].map(n => {
  const button = new MockElement(`n${n}`);
  button.dataset.n = String(n);
  button.setAttribute("aria-pressed", String(n === 3));
  return button;
});

const colours = {
  "--panel": "#ffffff", "--sweep": "#c8e1ff", "--sweep-stroke": "#247bd1",
  "--ray": "#0b63ce", "--tagged": "#e36a16", "--trail": "#46596f",
};
let nextAnimationFrame = 1;
const sandbox = {
  console,
  document: {
    documentElement: {},
    getElementById: id => ids[id],
    querySelectorAll: selector => selector === "[data-n]" ? buttons : [],
  },
  getComputedStyle: () => ({ getPropertyValue: name => colours[name] ?? "" }),
  ResizeObserver: class { constructor(callback) { resizeCallback = callback; } observe() { resizeCallback(); } },
  window: { devicePixelRatio: 1, matchMedia: () => ({ addEventListener() {} }) },
  performance: { now: () => 0 },
  requestAnimationFrame: () => nextAnimationFrame++,
  cancelAnimationFrame: () => {},
  Math,
  Number,
  String,
  Map,
  Array,
  JSON,
  ResizeObserverEntry: class {},
};
vm.createContext(sandbox);
vm.runInContext(program, sandbox, { filename: "rotation-player.html" });

assert.equal(ids.area.textContent, "≈ 1.7675142");
assert.equal(ids.resolution.textContent, "q = 32");
assert.equal(singleLoop.checked, true);
assert.equal(ids.loop.textContent, "1 / 1");
assert.equal(ids.angle.textContent, "0.0000000°");
assert.equal(ids.zoom.textContent, "1.00×");
assert.ok(drawCounts.lineTo > 100, "initial canvas draw did not trace the geometry");

progress.value = "10000";
progress.dispatch("input");
assert.equal(ids.loop.textContent, "1 / 1");
assert.equal(ids.angle.textContent, "120.0000000°");
const endpointAngle = ids.angle.textContent;
singleLoop.checked = false;
singleLoop.dispatch("change");
assert.ok(Math.abs(Number(progress.value) / Number(progress.max) - 1 / 3) < 1e-12);
assert.equal(ids.angle.textContent, endpointAngle, "one-loop to full-turn conversion should preserve the pose");
singleLoop.checked = true;
singleLoop.dispatch("change");
assert.ok(Math.abs(Number(progress.value) / Number(progress.max) - 1) < 1e-12);
assert.equal(ids.angle.textContent, endpointAngle, "full-turn to one-loop conversion should preserve the pose");

buttons[1].dispatch("click");
assert.equal(ids.area.textContent, "≈ 2.0177317");
assert.equal(progress.value, "0");
const fractions4 = data["4"].fractions;
let backwardSegment = -1;
let strongestRetreat = 0;
for (let index = 0; index + 1 < fractions4.length; index += 1) {
  const change = fractions4[index + 1] - fractions4[index];
  if (change < strongestRetreat) {
    strongestRetreat = change;
    backwardSegment = index;
  }
}
assert.ok(backwardSegment >= 0, "four-ray data should contain backtracking");
const backwardProgress = (backwardSegment + 0.5) / (data["4"].base.length * data["4"].symmetry);
progress.value = String(Math.round(10000 * backwardProgress));
progress.dispatch("input");
assert.match(ids.direction.textContent, /backward/);

const singleLoopEndpoints = ["120.0000000°", "90.0000000°", "72.0000000°", "60.0000000°"];
for (const index of [0, 1, 2, 3]) {
  buttons[index].dispatch("click");
  progress.value = "10000";
  progress.dispatch("input");
  assert.equal(ids.angle.textContent, singleLoopEndpoints[index]);
  assert.equal(ids.loop.textContent, "1 / 1");
}

singleLoop.checked = false;
singleLoop.dispatch("change");
for (const index of [0, 1, 2, 3]) {
  buttons[index].dispatch("click");
  progress.value = "10000";
  progress.dispatch("input");
  assert.equal(ids.angle.textContent, "360.0000000°");
  assert.equal(ids.loop.textContent, `${index + 3} / ${index + 3}`);
}

buttons[1].dispatch("click");
progress.value = "6250";
progress.dispatch("input");
const laterLoopAngle = ids.angle.textContent;
singleLoop.checked = true;
singleLoop.dispatch("change");
assert.ok(Math.abs(Number(progress.value) / Number(progress.max) - 0.5) < 1e-12);
assert.equal(ids.angle.textContent, laterLoopAngle, "later full-turn repetition should keep the tagged-ray pose");
singleLoop.checked = false;
singleLoop.dispatch("change");
assert.ok(Math.abs(Number(progress.value) / Number(progress.max) - 0.625) < 1e-12);
assert.equal(ids.angle.textContent, laterLoopAngle, "round-trip mode conversion should preserve the pose");

for (const index of [2, 3]) {
  buttons[index].dispatch("click");
  progress.value = "5000";
  progress.dispatch("input");
  assert.equal(ids.angle.textContent, "180.0000000°");
  assert.match(ids.direction.textContent, /forward/);
}

singleLoop.checked = true;
singleLoop.dispatch("change");
buttons[1].dispatch("click");
progress.value = "10000";
progress.dispatch("input");
assert.equal(ids.angle.textContent, "90.0000000°");

const wheelEvent = canvas.dispatch("wheel", { deltaY: -400, clientX: 180, clientY: 180 });
assert.equal(wheelEvent.defaultPrevented, true);
assert.ok(Number.parseFloat(ids.zoom.textContent) > 1, "wheel should zoom in");
canvas.dispatch("wheel", { deltaY: -100000, clientX: 180, clientY: 180 });
assert.equal(ids.zoom.textContent, "1024.00×", "zoom should clamp at 1024x");
const beforeDrag = drawCounts.lineTo;
canvas.dispatch("pointerdown", { pointerId: 7, button: 0, clientX: 100, clientY: 100 });
assert.equal(canvas.classList.contains("dragging"), true);
canvas.dispatch("pointermove", { pointerId: 7, clientX: 128, clientY: 116 });
assert.ok(drawCounts.lineTo > beforeDrag, "dragging should redraw the view");
canvas.dispatch("pointerup", { pointerId: 7, clientX: 128, clientY: 116 });
assert.equal(canvas.classList.contains("dragging"), false);
ids["reset-view"].dispatch("click");
assert.equal(ids.zoom.textContent, "1.00×");

mockWidth = 360;
mockHeight = 360;
resizeCallback();
assert.equal(canvas.width, 360);
assert.equal(canvas.height, 360);
ids.play.dispatch("click");
assert.match(ids.play.textContent, /Pause/);
ids.play.dispatch("click");
assert.match(ids.play.textContent, /Play/);
ids.reset.dispatch("click");
assert.equal(progress.value, "0");

console.log(JSON.stringify({
  player: playerPath,
  bytes: Buffer.byteLength(html),
  datasets: Object.keys(data),
  checked: ["initial render", "default one-loop endpoints", "pose-preserving mode conversion", "full-turn switch and endpoints", "seven-decimal angles", "four-ray backtracking", "1024x wheel zoom and drag pan", "360 px resize", "play/reset controls", "single-file dependencies"],
}));
