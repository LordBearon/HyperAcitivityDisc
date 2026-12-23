import test from "node:test";
import assert from "node:assert/strict";
import { exportTable } from "../../src/export/index.js";
import { appearance } from "../../src/vyer/index.js";

// Inspect the DOM built by the exporter. Real serialization and reopening are
// covered separately by the representative US-024 browser test.
function capture(plan, themeMode = "dark") {
  const doc = globalThis.document, serializer = globalThis.XMLSerializer;
  let result;
  try {
    globalThis.document = {
      createElementNS: (_, tag) => ({
        tag, attrs: {}, children: [],
        setAttribute(k,v) { this.attrs[k] = String(v); },
        append(...nodes) { this.children.push(...nodes); },
      }),
      createElement: () => ({ getContext: () => ({ measureText: text => ({ width: text.length * 8 }) }) }),
    };
    globalThis.XMLSerializer = class {
      serializeToString(root) { result = root; return "mock"; }
    };
    exportTable(plan, appearance({ themeMode }));
    return result;
  } finally {
    if (doc === undefined) delete globalThis.document; else globalThis.document = doc;
    if (serializer === undefined) delete globalThis.XMLSerializer; else globalThis.XMLSerializer = serializer;
  }
}
function activity(id, title, startDate, endDate, trackIds, actorIds, parentId = null) {
  return { id, title, startDate, endDate, trackIds, actorIds, parentId };
}
function fixture() {
  return {
    meta: { title: "Årsplan" },
    tracks: [{ id: "t1", name: "Spår ett" }, { id: "t2", name: "Spår två" }],
    actors: [{ id: "x", name: "X" }, { id: "y", name: "Y" }],
    activities: [
      activity("id-a", "Möte", "2028-01-03", "2028-01-15", ["t1"], ["x"]),
      activity("id-b", "Möte", "2028-01-05", "2028-01-09", ["t1"], ["x"], "id-a"),
      activity("id-c", "Gemensam", "2028-10-01", "2028-10-10", ["t1", "t2"], ["x", "y"]),
      activity("id-d", "Årsskifte", "2028-12-29", "2029-01-05", ["t2"], []),
    ],
  };
}
const activityRows = root => root.children.filter(node => node.attrs["data-activity-id"] !== undefined);
const cells = row => row.children.filter(node => node.tag === "text").map(node => node.textContent);

test("TF-046: one table row per stable activity ID, with complete original dates and associations", () => {
  const plan = fixture();
  const before = JSON.stringify(plan);
  const root = capture(plan);
  const rows = activityRows(root);
  assert.deepEqual(rows.map(row => row.attrs["data-activity-id"]), plan.activities.map(a => a.id));
  assert.deepEqual(rows.map(cells), [
    ["1", "Möte", "2028-01-03", "2028-01-15", "Spår ett", "X", ""],
    ["2", "Möte", "2028-01-05", "2028-01-09", "Spår ett", "X", "1"],
    ["3", "Gemensam", "2028-10-01", "2028-10-10", "Spår ett, Spår två", "X, Y", ""],
    ["4", "Årsskifte", "2028-12-29", "2029-01-05", "Spår två", "", ""],
  ]);
  assert.equal(JSON.stringify(capture(plan)), JSON.stringify(root));
  assert.equal(JSON.stringify(plan), before);
});

test("TF-059: arbitrary names remain text and long names receive sufficient space", () => {
  const plan = fixture();
  const raw = 'A <img src="https://example.invalid/probe"> & "B" ' + "långt namn ".repeat(20);
  plan.activities[0].title = raw;
  const root = capture(plan, "light");
  const row = activityRows(root)[0];
  assert.equal(cells(row)[1], raw);
  const texts = row.children.filter(node => node.tag === "text");
  assert.ok(+texts[2].attrs.x - +texts[1].attrs.x >= raw.length * 8 + 32);
  const walk = node => {
    assert.ok(["svg", "g", "rect", "line", "text"].includes(node.tag));
    assert.ok(Object.entries(node.attrs).every(([key, value]) => !key.startsWith("on") && !value.includes("https://")));
    node.children.forEach(walk);
  };
  walk(root);
});

test("Empty activity table is readable and contains no phantom activities", () => {
  const plan = fixture();
  plan.activities = [];
  const root = capture(plan);
  assert.equal(activityRows(root).length, 0);
  assert.ok(root.children.some(node => node.textContent === "Inga aktiviteter"));
  assert.ok(Number(root.attrs.height) > 150);
});
