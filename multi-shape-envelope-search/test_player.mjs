// DOM/canvas regression checks; not a browser screenshot or visual QA.
import assert from "node:assert/strict";
import fs from "node:fs";
import vm from "node:vm";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.dirname(fileURLToPath(import.meta.url));
const workspace = path.dirname(root);
const player = path.resolve(process.env.SWEEP_PLAYER_HTML || path.join(workspace, "regular-stars/rotation-player-2026-09.html"));
const html = fs.readFileSync(player, "utf8");
assert.ok(Buffer.byteLength(html) < 5_000_000, "self-contained player unexpectedly large");
assert.equal(/<script\s+src=/i.test(html), false);
assert.equal(/\b(?:fetch|XMLHttpRequest|WebSocket)\s*\(/.test(html), false);
assert.match(html, /id="progress"[^>]*step="any"/, "mode conversions need fractional slider values");
assert.match(html, /<html lang="en">/, "English must be the initial language");
assert.match(html, /html\[lang="en"\] \[data-lang="zh"\]/);
assert.match(html, /html\[lang="zh-CN"\] \[data-lang="en"\]/);
assert.equal((html.match(/data-lang="en"/g) || []).length, (html.match(/data-lang="zh"/g) || []).length,
  "static copy must have both language variants");
const programs = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)];
assert.equal(programs.length, 1);
const program = programs[0][1];
new vm.Script(program);
const getData = text => JSON.parse(text.match(/const DATA = (\{.*\});\r?\nconst canvas/s)[1]);
const data = getData(html);
const old = getData(fs.readFileSync(path.join(workspace, "regular-stars/legacy-rotation-player.html"), "utf8"));
assert.deepEqual(Object.keys(data), ["3", "4", "5", "6", "triangle", "square"]);
const variants = Object.entries(data).flatMap(([key, d]) => [
  [key, "latest", d],
  ...(d.previous ? [[key, "previous", d.previous]] : []),
  ...(d.control ? [[key, "control", d.control]] : []),
]);
for (const key of ["3", "4", "5", "6"]) {
  for (const field of ["n", "symmetry", "area", "base", "fractions", "polygons", "bounds"])
    assert.deepEqual(data[key].previous[field], old[key][field], `${key} old ${field} changed`);
}
for (const [key, name] of [["3", "rays3"], ["5", "rays5"], ["6", "rays6"], ["triangle", "triangle"], ["square", "square"]]) {
  const source = JSON.parse(fs.readFileSync(path.join(root, "retained", name + ".json"), "utf8"));
  const retained = key === "5" ? data[key].control : data[key];
  assert.deepEqual(retained.base, source.sector_knots_re_im);
  assert.deepEqual(retained.fractions, source.sector_orientation_fractions);
  assert.equal(retained.areaEstimate, source.area_estimate);
}
const five = JSON.parse(fs.readFileSync(path.join(workspace, "star-spike-structure/five-ray-followups/from4_best32.json"), "utf8"));
const fiveChecks = JSON.parse(fs.readFileSync(path.join(workspace, "star-spike-structure/five-ray-followups/verification.json"), "utf8"));
const fiveBranch = fiveChecks.branches.find(b => b.name === "from4_best32");
assert.deepEqual(data["5"].base, five.sector_knots_re_im);
assert.deepEqual(data["5"].fractions, five.sector_orientation_fractions);
assert.equal(data["5"].areaEstimate, fiveBranch.checks.find(c => c.q === 512).area);
assert.equal(data["5"].backtracking, true);
assert.equal(data["5"].control.backtracking, false);
assert.equal(data["5"].research.acuteCornerCount, 12);
assert.equal(data["5"].research.backwardDegreesOneCycle, fiveBranch.backward_degrees_one_cycle);
assert.ok(data["5"].control.areaEstimate - data["5"].areaEstimate > 0.000018);
assert.match(html, /2\.2053945/);
assert.match(html, /0\.2660616/);
assert.match(html, /10\.8050557/);
for (const match of html.matchAll(/href="(star-spike-structure\/[^"#]+)(?:#[^"]*)?"/g))
  assert.ok(fs.existsSync(path.join(workspace, match[1])), "missing research document");
for (const match of html.matchAll(/href="https:\/\/github\.com\/hzyhhzy\/y-triod-sweep\/blob\/main\/([^"#]+)(?:#[^"]*)?"/g))
  assert.ok(fs.existsSync(path.join(workspace, match[1])), "missing linked repository document");
const cross = JSON.parse(fs.readFileSync(path.join(workspace, "n4-envelope-search/joint40_from20.json"), "utf8"));
assert.deepEqual(data["4"].base, cross.sector_knots_re_im);
assert.deepEqual(data["4"].fractions, cross.sector_orientation_fractions);

class Element {
  constructor(id = "") {
    this.id = id; this.value = ""; this.max = ""; this.checked = false; this.disabled = false;
    this.dataset = {}; this.textContent = ""; this.listeners = new Map(); this.attributes = new Map();
    this.parentElement = {}; this.capturedPointer = null;
    const classes = new Set();
    this.classList = { add: v => classes.add(v), remove: v => classes.delete(v), contains: v => classes.has(v) };
  }
  addEventListener(type, callback) { this.listeners.set(type, callback); }
  dispatch(type, args = {}) {
    const event = { target: this, defaultPrevented: false, preventDefault() { this.defaultPrevented = true; }, ...args };
    this.listeners.get(type)?.(event);
    return event;
  }
  setAttribute(key, value) { this.attributes.set(key, String(value)); }
  getAttribute(key) { return this.attributes.get(key); }
  setPointerCapture(id) { this.capturedPointer = id; }
  releasePointerCapture(id) { if (this.capturedPointer === id) this.capturedPointer = null; }
}
const ids = Object.fromEntries([...html.matchAll(/\bid="([^"]+)"/g)].map(m => [m[1], new Element(m[1])]));
const buttons = [...html.matchAll(/<button[^>]*data-shape="([^"]+)"[^>]*aria-pressed="([^"]+)"/g)].map(m => {
  const e = new Element(m[1]); e.dataset.shape = m[1]; e.setAttribute("aria-pressed", m[2]); return e;
});
assert.equal(buttons.length, 6);
let width = 960, height = 600, resizeCallback, frameId = 0;
const pendingFrames = new Map();
let pathCommands = [], fills = [], strokes = [], draws = 0;
const context = {
  globalAlpha: 1,
  clearRect() { draws++; }, fillRect() {}, setLineDash() {}, setTransform() {},
  beginPath() { pathCommands = []; },
  moveTo(...p) { assert.ok(p.every(Number.isFinite)); pathCommands.push(["M", ...p]); },
  lineTo(...p) { assert.ok(p.every(Number.isFinite)); pathCommands.push(["L", ...p]); },
  closePath() { pathCommands.push(["Z"]); },
  arc(...p) { assert.ok(p.every(Number.isFinite)); pathCommands.push(["A", ...p]); },
  fill(rule) { fills.push({ commands: pathCommands.slice(), alpha: this.globalAlpha, rule }); },
  stroke() { strokes.push(pathCommands.slice()); },
};
ids.motion.getContext = () => context;
ids.motion.getBoundingClientRect = () => ({ left: 0, top: 0, width, height });
ids.progress.value = "0"; ids.progress.max = "10000";
ids["single-loop"].checked = true; ids.version.value = "latest";
const sandbox = {
  console,
  document: {
    documentElement: {},
    getElementById(id) { assert.ok(ids[id], `missing HTML element ${id}`); return ids[id]; },
    querySelectorAll(selector) { assert.equal(selector, "[data-shape]"); return buttons; },
  },
  getComputedStyle: () => ({ getPropertyValue: () => "#426d9b" }),
  ResizeObserver: class { constructor(fn) { resizeCallback = fn; } observe() { resizeCallback(); } },
  window: { devicePixelRatio: 1, matchMedia: () => ({ addEventListener() {} }) },
  performance: { now: () => 0 },
  requestAnimationFrame: callback => { pendingFrames.set(++frameId, callback); return frameId; },
  cancelAnimationFrame: id => pendingFrames.delete(id),
};
vm.createContext(sandbox);
vm.runInContext(program, sandbox, { filename: player });
const run = code => vm.runInContext(code, sandbox);
const plain = value => JSON.parse(JSON.stringify(value));
const state = () => plain(run("sliderMotion(currentDataset(), Number(progress.value) / Number(progress.max))"));
const nearPose = (a, b) => {
  assert.ok(Math.hypot(a.centre[0] - b.centre[0], a.centre[1] - b.centre[1]) < 2e-12);
  assert.ok(Math.abs(a.angle - b.angle) < 2e-12);
};
const select = (key, version = "latest") => {
  buttons.find(b => b.dataset.shape === key).dispatch("click");
  ids.version.value = version; ids.version.dispatch("change");
};
assert.equal(ids.area.textContent, "≈ 2.0165604");
assert.equal(ids.angle.textContent, "0.0000000°");
assert.equal(ids.zoom.textContent, "1.00×");
assert.equal(ids.loop.textContent, "1 / 1");
assert.ok(draws > 0 && strokes.length > 5);
assert.equal(sandbox.document.documentElement.lang, "en");
assert.equal(ids["language-toggle"].textContent, "中文");
assert.equal(ids["language-toggle"].getAttribute("aria-label"), "Switch to Chinese");
assert.equal(ids["latest-option"].textContent, "Current representative");
const languageShape = obj => Object.fromEntries(Object.entries(obj).map(([key, value]) =>
  [key, value && typeof value === "object" ? languageShape(value) : typeof value]));
assert.deepEqual(languageShape(plain(run("LANGUAGE_COPY.en"))), languageShape(plain(run("LANGUAGE_COPY.zh"))));
const motionAndView = () => plain(run("({ selectedShape, version: versionSelect.value, progress: progress.value,"
  + " singleLoop: singleLoopToggle.checked, singleLoopOffset, viewZoom, viewPanX, viewPanY,"
  + " playing, animationStart, animationOrigin, animationFrame })"));
const toggleLanguage = () => {
  const before = motionAndView(), pose = state();
  ids["language-toggle"].dispatch("click");
  assert.deepEqual(motionAndView(), before, "language switch changed player state");
  nearPose(state(), pose);
};

for (const [key, version, d] of variants) {
  select(key, version);
  assert.equal(ids.area.textContent, `≈ ${d.area}`);
  assert.equal(ids.version.disabled, !data[key].previous);
  assert.equal(ids["control-option"].disabled, !data[key].control);
  ids["single-loop"].checked = true;
  run("singleLoopOffset = 0");
  ids.progress.value = "10000"; ids.progress.dispatch("input");
  assert.equal(ids.angle.textContent, `${(360 / d.n).toFixed(7)}°`);
  nearPose(state(), { centre: d.base[0], angle: 2 * Math.PI / d.n });
  ids["single-loop"].checked = false; ids["single-loop"].dispatch("change");
  assert.ok(Math.abs(Number(ids.progress.value) - 10000 / d.n) < 1e-9);
  ids.progress.value = "10000"; ids.progress.dispatch("input");
  assert.equal(ids.angle.textContent, "360.0000000°");
  assert.equal(ids.loop.textContent, `${d.n} / ${d.n}`);
  for (const p of [0, .1273456, .33333, .6254321, 1]) {
    ids.progress.value = String(p * 10000); ids.progress.dispatch("input");
    const before = state();
    ids["single-loop"].checked = true; ids["single-loop"].dispatch("change");
    nearPose(before, state());
    ids["single-loop"].checked = false; ids["single-loop"].dispatch("change");
    nearPose(before, state());
    assert.ok(Math.abs(Number(ids.progress.value) - p * 10000) < 1e-8);
  }
  const error = run(`(() => {
    const d = currentDataset(), loop = cachedLoop(d), intervals = d.base.length * d.symmetry;
    const stride = (loop.length - 1) / intervals;
    if (!Number.isInteger(stride)) throw Error("skipped centre knots");
    let e = 0;
    for (let k = 0; k <= intervals; k++) {
      const a = loop[k * stride], b = loopMotion(d, k / intervals).centre;
      e = Math.max(e, Math.hypot(a[0] - b[0], a[1] - b[1]));
    }
    return e;
  })()`);
  assert.ok(error < 1e-12, `centre cache corruption: ${key} ${version}`);
  assert.doesNotMatch(ids["candidate-info"].textContent, /[\u4e00-\u9fff]|undefined/);
  toggleLanguage();
  assert.equal(sandbox.document.documentElement.lang, "zh-CN");
  assert.equal(ids["language-toggle"].textContent, "English");
  assert.equal(ids["latest-option"].textContent, "当前代表方案");
  assert.match(ids["candidate-info"].textContent, /[\u4e00-\u9fff]/);
  assert.match(ids.progress.getAttribute("aria-valuetext"), /路径进度/);
  assert.doesNotMatch(ids["candidate-info"].textContent, /undefined/);
  toggleLanguage();
  assert.equal(sandbox.document.documentElement.lang, "en");
  assert.match(sandbox.document.title, /Rotation sweeps/);
  assert.doesNotMatch(ids["candidate-info"].textContent, /[\u4e00-\u9fff]|undefined/);
}

for (const key of ["4", "5", "6"]) {
  select(key); ids["single-loop"].checked = true; run("singleLoopOffset = 0");
  const d = data[key];
  const j = d.fractions.findIndex((f, i) => i + 1 < d.fractions.length && d.fractions[i + 1] < f - 1e-5);
  assert.ok(j >= 0);
  ids.progress.value = String(10000 * (j + .5) / (d.base.length * d.symmetry));
  ids.progress.dispatch("input");
  assert.match(ids.direction.textContent, /backward/);
  toggleLanguage(); assert.equal(ids.direction.textContent, "回转"); toggleLanguage();
}

select("5", "control");
assert.match(ids["candidate-info"].textContent, /0\.0000183/);
assert.match(ids["candidate-info"].textContent, /monotone orientation/);
select("3");
ids.version.value = "control"; ids.version.dispatch("change");
assert.equal(ids.version.value, "latest", "unavailable control must not remain selected");

for (const key of ["triangle", "square"]) {
  select(key); fills = []; strokes = [];
  run("drawBody(currentDataset(), loopMotion(currentDataset(), 0), p => p, palette())");
  const n = data[key].n;
  const filledBody = fills.find(f => f.alpha === .23);
  assert.ok(filledBody, "polygon must have a filled interior");
  assert.equal(filledBody.commands.filter(c => c[0] === "L").length, n - 1);
  assert.equal(strokes.length, 2, "polygon should draw its perimeter and tagged edge, not radial arms");
  assert.equal(context.globalAlpha, 1);
  const pts = plain(run("bodyVertices(currentDataset(), loopMotion(currentDataset(), 0))"));
  const c = data[key].base[0];
  for (const p of pts) assert.ok(Math.abs(Math.hypot(p[0] - c[0], p[1] - c[1]) - 1) < 1e-12);
  let area = 0;
  for (let j = 0; j < n; j++) area += pts[j][0] * pts[(j+1)%n][1] - pts[j][1] * pts[(j+1)%n][0];
  assert.ok(Math.abs(area / 2 - n * Math.sin(2 * Math.PI / n) / 2) < 1e-12);
  assert.match(ids["body-legend"].textContent, /filled polygon/);
  toggleLanguage(); assert.equal(ids["body-legend"].textContent, "实心多边形"); toggleLanguage();
}

select("6");
const anchor = [0.25, -0.15];
const beforeZoom = plain(run(`transformFor(currentDataset())(${JSON.stringify(anchor)})`));
const wheel = ids.motion.dispatch("wheel", { deltaY: -300, clientX: beforeZoom[0], clientY: beforeZoom[1] });
assert.ok(wheel.defaultPrevented);
const afterZoom = plain(run(`transformFor(currentDataset())(${JSON.stringify(anchor)})`));
assert.ok(Math.hypot(...afterZoom.map((v, i) => v - beforeZoom[i])) < 1e-9, "cursor-centred zoom drift");
ids.motion.dispatch("wheel", { deltaY: -100000, clientX: 200, clientY: 200 });
assert.equal(ids.zoom.textContent, "1024.00×");
const beforePan = plain(run("[viewPanX, viewPanY]"));
ids.motion.dispatch("pointerdown", { button: 0, pointerId: 9, clientX: 100, clientY: 100 });
ids.motion.dispatch("pointermove", { pointerId: 9, clientX: 127, clientY: 115 });
const afterPan = plain(run("[viewPanX, viewPanY]"));
assert.deepEqual(afterPan.map((v, i) => v - beforePan[i]), [27, 15]);
toggleLanguage(); toggleLanguage();
ids.motion.dispatch("pointerup", { pointerId: 9 });
assert.equal(ids.motion.classList.contains("dragging"), false);
ids["reset-view"].dispatch("click"); assert.equal(ids.zoom.textContent, "1.00×");
for (const size of [320, 360, 736]) {
  width = size; height = size; resizeCallback();
  assert.equal(ids.motion.width, size); assert.equal(ids.motion.height, size);
}
ids.reset.dispatch("click"); assert.equal(ids.progress.value, "0");
ids.play.dispatch("click"); assert.match(ids.play.textContent, /Pause/);
const queuedFrameCount = pendingFrames.size;
toggleLanguage(); assert.equal(ids.play.textContent, "暂停");
toggleLanguage(); assert.equal(ids.play.textContent, "Pause");
assert.equal(pendingFrames.size, queuedFrameCount, "language switch restarted animation");
const callback = [...pendingFrames.values()].at(-1); callback(17000);
assert.equal(ids.progress.value, ids.progress.max); assert.match(ids.play.textContent, /Play/);
ids.play.dispatch("click"); ids.play.dispatch("click"); assert.match(ids.play.textContent, /Play/);

const report = {
  player: path.basename(player), bytes: Buffer.byteLength(html), datasets: Object.keys(data), variants: variants.length,
  checked: ["exact retained motion parameters", "unchanged old ray data", "all single-loop/full-turn endpoints",
    "pose-preserving mode conversion", "dataset-specific centre caches and every knot", "4/5/6-ray backtracking",
    "five-ray spiky source and monotone control", "five-ray research numbers and local document links",
    "filled polygon interiors, circumradius and material edge", "seven-decimal angles", "1024x cursor-centred zoom",
    "pan, reset and playback", "320/360/736 canvas sizes", "no external dependencies",
    "English default and complete language-key parity", "all 11 variants in English and Chinese",
    "language switch preserves pose, progress, mode, zoom, pan and active playback"],
  browserVisualCheck: "Not performed; these are numerical and DOM/canvas mock checks, not browser QA.",
};
if (!process.argv.includes("--no-report"))
  fs.writeFileSync(path.join(root, process.env.SWEEP_PLAYER_HTML ? "player_site_test.json" : "player_test.json"), JSON.stringify(report, null, 2) + "\n");
console.log(JSON.stringify(report, null, 2));
