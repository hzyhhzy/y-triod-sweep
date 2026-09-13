// Reuse the existing player's interaction regression suite without editing
// anything in either Git checkout. This is a Node/DOM mock test, not a real
// browser screenshot or a substitute for visual inspection.
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const root = path.dirname(fileURLToPath(import.meta.url));
const workspace = path.dirname(root);
const sourceDir = path.join(workspace, "y-triod-sweep", "regular-stars", "scripts");
const preview = path.join(workspace, "regular-star-sweeps-preview.html");
const sourceHtml = fs.readFileSync(path.join(sourceDir, "..", "rotation-player.html"), "utf8");
const previewHtml = fs.readFileSync(preview, "utf8");
const getData = html => JSON.parse(html.match(/const DATA = (\{.*\});\r?\nconst canvas/s)[1]);
const oldData = getData(sourceHtml);
const newData = getData(previewHtml);
// The shared preview now has all six shapes. Keep this old entry point useful
// while retaining the historical assertions for a separately rebuilt 4-only page.
if (newData.triangle && newData.square) {
  await import(pathToFileURL(path.join(workspace, "multi-shape-envelope-search", "test_player.mjs")));
} else {
for (const n of ["3", "5", "6"]) assert.deepEqual(newData[n], oldData[n]);
const candidate = JSON.parse(fs.readFileSync(path.join(root, "joint40_from20.json"), "utf8"));
assert.deepEqual(newData["4"].base, candidate.sector_knots_re_im);
assert.deepEqual(newData["4"].fractions, candidate.sector_orientation_fractions);
assert.equal(newData["4"].base.length, 40);
assert.equal(newData["4"].fractions.length, 41);
assert.equal(newData["4"].area, "2.0165604");
assert.match(previewHtml, /data-n="4" aria-pressed="true"/);
assert.match(previewHtml, /let selectedN = 4;/);

let test = fs.readFileSync(path.join(sourceDir, "test_rotation_player.mjs"), "utf8");
function replaceOnce(oldText, newText) {
  assert.equal(test.split(oldText).length - 1, 1, `Regression suite template changed: ${oldText}`);
  test = test.replace(oldText, newText);
}
replaceOnce('const scriptDirectory = path.dirname(fileURLToPath(import.meta.url));',
            `const scriptDirectory = ${JSON.stringify(sourceDir)};`);
replaceOnce('const playerPath = path.join(scriptDirectory, "..", "rotation-player.html");',
            `const playerPath = ${JSON.stringify(preview)};`);
replaceOnce('String(n === 3)', 'String(n === 4)');
replaceOnce('assert.equal(ids.area.textContent, "≈ 1.7675142");',
            'assert.equal(ids.area.textContent, "≈ 2.0165604");\n' +
            'assert.equal(ids.resolution.textContent, "fold · 包络, q = 128");\n' +
            'buttons[0].dispatch("click");\n' +
            'assert.equal(ids.area.textContent, "≈ 1.7675142");');
replaceOnce('assert.equal(ids.area.textContent, "≈ 2.0177317");',
            'assert.equal(ids.area.textContent, "≈ 2.0165604");');
replaceOnce('console.log(JSON.stringify({', `
const knotError = vm.runInContext(\`(() => {
  const dataset = DATA["4"], loop = cachedLoop(dataset);
  const intervals = dataset.base.length * dataset.symmetry;
  const stride = (loop.length - 1) / intervals;
  if (!Number.isInteger(stride)) throw new Error("Centre display skips PL knots");
  let error = 0;
  for (let i = 0; i <= intervals; i++) {
    const pose = loopMotion(dataset, i / intervals).centre;
    const point = loop[i * stride];
    error = Math.max(error, Math.hypot(pose[0] - point[0], pose[1] - point[1]));
  }
  return error;
})()\`, sandbox);
assert.ok(knotError < 1e-13, "Displayed centre path must preserve every actual knot");
console.log(JSON.stringify({`);
await import(`data:text/javascript;base64,${Buffer.from(test).toString("base64")}`);
console.log(JSON.stringify({
  extraChecks: ["new 4-ray default", "exact new candidate parameters", "unchanged 3/5/6 data", "every centre knot displayed"],
  browserVisualCheck: "not performed: local file URL rejected by browser tool policy",
}));
}
