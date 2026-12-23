import test from "node:test";
import assert from "node:assert/strict";
import { exportGantt, ganttPeriodLabel } from "../../src/export/index.js";
import { appearance } from "../../src/vyer/index.js";

function escapeXml(text) {
  return String(text)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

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
  get viewBox() {
    const [, , width = 0, height = 0] = (this.attrs.viewBox || "").split(" ").map(Number);
    return { baseVal: { width, height } };
  }
}

function serializeNode(node) {
  const attrs = Object.entries(node.attrs)
    .map(([k, v]) => ` ${k}="${escapeXml(v)}"`)
    .join("");
  const inner = node.textContent !== undefined
    ? escapeXml(node.textContent)
    : node.children.map(serializeNode).join("");
  return `<${node.tag}${attrs}>${inner}</${node.tag}>`;
}

function walk(node, visit) {
  visit(node);
  for (const child of node.children || []) walk(child, visit);
}

function withSvgDom(action) {
  const priorDoc = globalThis.document;
  const priorSerializer = globalThis.XMLSerializer;
  let lastRoot = null;
  try {
    globalThis.document = {
      createElementNS: (_, tag) => new SvgElement(tag),
      createElement: () => ({ getContext: () => ({ measureText: s => ({ width: String(s).length * 8 }) }) }),
    };
    globalThis.XMLSerializer = class {
      serializeToString(node) {
        lastRoot = node;
        return serializeNode(node);
      }
    };
    action(() => lastRoot);
  } finally {
    if (priorDoc === undefined) delete globalThis.document; else globalThis.document = priorDoc;
    if (priorSerializer === undefined) delete globalThis.XMLSerializer; else globalThis.XMLSerializer = priorSerializer;
  }
}

const style = appearance({ themeMode: "dark" });

function makePlan() {
  return {
    meta: { title: "Årsplan" },
    tracks: [
      { id: "t1", name: "Kommunikation", order: 0 },
      { id: "t2", name: "Produktion", order: 1 },
    ],
    actors: [
      { id: "a1", name: "Anna" },
      { id: "a2", name: "Bo" },
    ],
    activities: [
      { id: "A", title: "Kampanjstart", trackIds: ["t1"], actorIds: ["a1", "a2"], startDate: "2028-02-01", endDate: "2028-02-20" },
      { id: "B", title: "Leverans", trackIds: ["t2"], actorIds: ["a2"], startDate: "2028-02-10", endDate: "2028-03-10" },
      { id: "C", title: "Uppföljning", trackIds: ["t1"], actorIds: ["a1"], startDate: "2028-03-15", endDate: "2028-03-25" },
      { id: "D", title: "Höstplan", trackIds: ["t1"], actorIds: ["a1"], startDate: "2028-10-01", endDate: "2028-10-15" },
    ],
    dependencies: [
      { id: "d1", fromId: "A", toId: "B" },
      { id: "d2", fromId: "A", toId: "C" },
    ],
  };
}

test("TF-045: Gantt SVG matches selected period, overlapping rows, actor links and is repeatable", () => withSvgDom(getRoot => {
  const plan = makePlan();
  const view = { mode: "Gantt", span: "quarter", year: 2028, ganttQuarter: 1, ganttMonth: 2, today: "2028-02-15", lines: true, collapsed: new Set() };
  const beforePlan = JSON.stringify(plan);
  const beforeView = JSON.stringify({ ...view, collapsed: [...view.collapsed] });

  const first = exportGantt(plan, view, style, true);
  const root = getRoot();
  const chart = root.children.find(n => n.tag === "svg");
  const groups = chart.children.filter(n => n.attrs["data-number"]);
  assert.deepEqual(groups.map(n => n.attrs["data-number"]), ["1", "3", "2"]);

  const texts = root.children.filter(n => n.tag === "text").map(n => n.textContent);
  assert.ok(texts[0].includes("Gantt · Kvartal 1 2028"));
  assert.ok(texts.includes("1   Kampanjstart"));
  assert.ok(texts.includes("2028-02-01 – 2028-02-20 · Kommunikation · Anna, Bo"));
  assert.ok(texts.includes("2028-02-10 – 2028-03-10 · Produktion · Bo"));
  assert.ok(!texts.some(t => t.includes("Höstplan")));

  const second = exportGantt(plan, view, style, true);
  assert.equal(second, first);
  assert.equal(JSON.stringify(plan), beforePlan);
  assert.equal(JSON.stringify({ ...view, collapsed: [...view.collapsed] }), beforeView);

  assert.equal(ganttPeriodLabel({ span: "month", year: 2028, ganttMonth: 5 }), "Maj 2028");
  assert.equal(ganttPeriodLabel({ span: "24", year: 2028 }), "24 månader 2028–2029");
}));

test("TF-058: Gantt SVG keeps special characters as plain text without active elements or external links", () => withSvgDom(getRoot => {
  const rawName = 'Plan <img src="https://example.invalid/x"> & "B"';
  const plan = makePlan();
  plan.activities[0].title = rawName;
  const view = { mode: "Gantt", span: "year", year: 2028, ganttQuarter: 1, ganttMonth: 1, today: "2028-02-15", lines: false, collapsed: new Set() };

  const serialized = exportGantt(plan, view, style, false);
  const root = getRoot();
  const forbiddenTags = new Set(["img", "image", "script", "iframe", "foreignobject"]);
  walk(root, node => {
    assert.ok(!forbiddenTags.has(node.tag.toLowerCase()), `unexpected tag ${node.tag}`);
    for (const [key, val] of Object.entries(node.attrs || {})) {
      assert.ok(!key.toLowerCase().startsWith("on"), `event attribute ${key}`);
      assert.ok(!String(val).includes("http://") && !String(val).includes("https://"), `external url in ${key}`);
    }
  });
  const texts = [];
  walk(root, node => { if (node.tag === "text" && node.textContent !== undefined) texts.push(node.textContent); });
  assert.ok(texts.includes("1   " + rawName));
  assert.ok(!serialized.includes("<img "));
  assert.ok(serialized.includes("&lt;img src=&quot;https://example.invalid/x&quot;&gt; &amp; &quot;B&quot;"));
}));

test("TF-066: Gantt SVG connection option is independent of view state for cross-track handoff and same-track pause", () => withSvgDom(getRoot => {
  const plan = makePlan();
  const beforePlan = JSON.stringify(plan);
  for (const viewLines of [true, false]) {
    for (const exportLines of [true, false]) {
      const view = { mode: "Gantt", span: "quarter", year: 2028, ganttQuarter: 1, ganttMonth: 1, today: "2028-02-15", lines: viewLines, collapsed: new Set() };
      exportGantt(plan, view, style, exportLines);
      const root = getRoot();
      const chart = root.children.find(n => n.tag === "svg");
      const markers = chart.children.filter(n => n.attrs["marker-end"]);
      assert.equal(markers.length, exportLines ? 2 : 0);
      assert.equal(view.lines, viewLines);
      assert.equal(plan.activities.length, 4);
    }
  }
  assert.equal(JSON.stringify(plan), beforePlan);
}));
