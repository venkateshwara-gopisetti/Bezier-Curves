import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import vm from "node:vm";

const context = { window: {} };
vm.runInNewContext(readFileSync(new URL("./svg.js", import.meta.url), "utf8"), context);
const { beziervisBuildSvg: buildSvg } = context.window;

const svg = buildSvg({
  width: 220,
  height: 150,
  curve: [[10, 140], [110, 40], [210, 140]],
  controlPolygon: [[10, 140], [110, 10], [210, 140]],
  head: [110, 40],
  colors: {
    stage: "#ffffff",
    polygon: "#9aa0aa",
    fg: "#16181d",
    head: "#fde725",
  },
});

assert.match(svg, /^<\?xml version="1.0" encoding="UTF-8"\?>/);
assert.match(svg, /viewBox="0 0 220\.00 150\.00"/);
assert.match(svg, /points="10\.00,140\.00 110\.00,40\.00 210\.00,140\.00"/);
assert.match(svg, /stroke="#9aa0aa"/);
assert.match(svg, /cx="110\.00" cy="40\.00"/);
