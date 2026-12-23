import test from "node:test";
import assert from "node:assert/strict";
import { exportWheel } from "../../src/export/index.js";
import { wheel } from "../../src/vyer/wheel.js";
import { appearance } from "../../src/vyer/index.js";

// Inspect the actual exported tree. Standalone XML/browser serialization is
// separately tested by US-025 in offline.py.
class SvgElement {
  attrs = {};
  children = [];
  classList = { add() {} };
  style = {};
  dataset = {};
  constructor(tag) { this.tag = tag; }
  setAttribute(key, value) { this.attrs[key] = String(value); }
  getAttribute(key) { return this.attrs[key]; }
  removeAttribute(key) { delete this.attrs[key]; }
  append(...children) { this.children.push(...children); this.lastChild = this.children.at(-1); }
}
function withSvgTree(action) {
  const priorDoc = globalThis.document, priorSerializer = globalThis.XMLSerializer;
  try {
    globalThis.document = {
      createElementNS: (_, tag) => new SvgElement(tag),
      createElement: () => ({ getContext: () => ({ measureText: s => ({ width: s.length * 8 }) }) }),
    };
    globalThis.XMLSerializer = class { serializeToString(node) { return JSON.stringify(node); } };
    action();
  } finally {
    if (priorDoc === undefined) delete globalThis.document; else globalThis.document = priorDoc;
    if (priorSerializer === undefined) delete globalThis.XMLSerializer; else globalThis.XMLSerializer = priorSerializer;
  }
}

const name = 'Gemensam <img src="https://example.invalid/x"> & "B"';
const style = appearance({ themeMode: "dark" });
const view = { mode: "Årshjul", year: 2028, quarter: 2, today: "2028-05-07",
  byActor: true, actorFocus: "", collapsed: new Set(), lines: false };
function fixture(order) {
  return {
    meta: { title: "Årsplan" },
    tracks: [{ id: "track", name: "Arbete", order: 0 }],
    actors: order.map((id, order) => ({ id, name: id, order })),
    activities: [
      { id: "shared", title: name, trackIds: ["track"], actorIds: ["X", "Y"],
        startDate: "2028-05-01", endDate: "2028-05-10" },
      { id: "later", title: "Utanför perioden", trackIds: ["track"], actorIds: ["Z"],
        startDate: "2028-10-01", endDate: "2028-10-10" },
    ],
    dependencies: [],
  };
}
function inspect(node, f) {
  f(node);
  for (const child of node.children) inspect(child, f);
}

for (const order of ["XYZ", "XZY"]) {
  test("TF-051/061: shared wheel SVG for actor order " + order, () => withSvgTree(() => {
    const plan = fixture([...order]);
    const before = JSON.stringify(plan);
    const tree = JSON.parse(exportWheel(plan, view, style, false));
    const chart = tree.children.find(n => n.tag === "svg");
    // All plotted elements (including bridge geometry) match the renderer.
    const expected = wheel(plan, { ...view, month: 0 }, style);
    assert.deepEqual(chart.children, JSON.parse(JSON.stringify(expected.children)));
    const groups = chart.children.filter(n => n.attrs["data-number"]);
    assert.deepEqual(groups.map(n => [n.attrs["data-number"], n.attrs["data-actor"]]), [["1", "X"], ["1", "Y"]]);
    const bridges = chart.children.filter(n => n.attrs["data-shared-id"]);
    assert.equal(bridges.length, order === "XYZ" ? 1 : 0);
    if (bridges.length) {
      assert.equal(bridges[0].tag, "path");
      assert.equal(bridges[0].attrs["data-shared-id"], "shared");
    }
    const texts = tree.children.filter(n => n.tag === "text").map(n => n.textContent);
    assert.deepEqual(texts, ["Årsplan", "Aktörsspår utifrån och in · " + [...order].join(" · "), "1   " + name, "2028-05-01 – 2028-05-10 · Arbete · X, Y"]);
    assert.ok(chart.children.some(n => n.textContent === "1 aktiviteter"));
    inspect(tree, n => {
      assert.ok(!["img", "image", "script", "iframe", "foreignobject"].includes(n.tag.toLowerCase()));
      for (const [key, val] of Object.entries(n.attrs)) {
        assert.ok(!key.toLowerCase().startsWith("on"));
        assert.ok(!/https?:\/\//.test(val));
      }
    });
    assert.equal(JSON.stringify(plan), before);
    assert.equal(view.byActor, true);
    assert.equal(view.lines, false);
  }));
}
