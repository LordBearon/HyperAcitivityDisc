import test from "node:test";
import assert from "node:assert/strict";
import { editActivity } from "../../src/vyer/editor.js";
import { layout } from "../../src/vyer/layout.js";
import { relationships } from "../../src/vyer/links.js";
import { editPlan } from "../../src/plan/editor.js";
import {
  createEmptyPlan,
  parseAndValidatePlanJson,
  serializePlan,
  validatePlanDocument,
} from "../../src/plan/schema.js";

function withDom(run) {
  class FakeElement {
    constructor(tag) {
      this.tagName = tag.toUpperCase();
      this.children = [];
      this.value = "";
      this.checked = false;
      this.textContent = "";
      this.closed = false;
      this.shown = false;
    }
    get lastChild() {
      return this.children.at(-1);
    }
    append(...nodes) {
      for (const node of nodes) {
        if (typeof node === "string") {
          this.textContent += node;
        } else if (node) {
          this.children.push(node);
        }
      }
    }
    showModal() {
      this.shown = true;
    }
    close() {
      this.closed = true;
      this.onclose?.();
    }
    remove() {
      const i = app.children.indexOf(this);
      if (i >= 0) app.children.splice(i, 1);
    }
  }

  const app = new FakeElement("div");
  const previous = globalThis.document;
  globalThis.document = {
    createElement: (tag) => new FakeElement(tag),
    getElementById: (id) => (id === "app" ? app : null),
  };

  const findAll = (root, predicate) => {
    const out = [];
    const visit = (node) => {
      if (predicate(node)) out.push(node);
      for (const child of node.children) visit(child);
    };
    visit(root);
    return out;
  };

  try {
    return run({ app, findAll });
  } finally {
    if (previous === undefined) delete globalThis.document;
    else globalThis.document = previous;
  }
}

function basePlan() {
  return {
    ...createEmptyPlan(),
    tracks: [{ id: "trk-1", name: "Spår 1", order: 0 }],
    actors: [{ id: "act-x", name: "X" }],
    activities: [
      {
        id: "a",
        title: "Huvud A",
        startDate: "2028-05-01",
        endDate: "2028-05-10",
        trackIds: ["trk-1"],
        actorIds: ["act-x"],
        priority: "normal",
        parentId: null,
        notes: "",
      },
      {
        id: "b",
        title: "Aktivitet B",
        startDate: "2028-05-12",
        endDate: "2028-05-18",
        trackIds: ["trk-1"],
        actorIds: ["act-x"],
        priority: "normal",
        parentId: null,
        notes: "",
      },
      {
        id: "d1",
        title: "Del 1",
        startDate: "2028-05-02",
        endDate: "2028-05-05",
        trackIds: ["trk-1"],
        actorIds: ["act-x"],
        priority: "none",
        parentId: null,
        notes: "",
      },
      {
        id: "d2",
        title: "Del 2",
        startDate: "2028-05-06",
        endDate: "2028-05-09",
        trackIds: ["trk-1"],
        actorIds: ["act-x"],
        priority: "none",
        parentId: null,
        notes: "",
      },
    ],
    dependencies: [{ id: "dep-ab", fromId: "a", toId: "b" }],
  };
}

test("TF-040: editor enforces single-level subactivities, collapse/expand works in both views, and JSON round-trips", () => {
  withDom(({ app, findAll }) => {
    let plan = basePlan();
    assert.equal(validatePlanDocument(plan).ok, true);
    const view = { year: 2028, today: "2028-05-07", mode: "Årshjul", collapsed: new Set() };
    const commit = (change) => {
      plan = editPlan(plan, change);
    };

    // Assign Del 1 under Huvud A
    editActivity(plan, commit, view, plan.activities[2]);
    let dialog = app.children.at(-1);
    let form = dialog.children[0];
    let parentSelect = findAll(form, (n) => n.tagName === "SELECT" && n.title === "Huvudaktivitet")[0];
    assert.ok(parentSelect, "Huvudaktivitet select should be shown for standalone activity");
    assert.deepEqual(
      parentSelect.children.map((o) => o.value),
      ["", "a", "b", "d2"],
    );
    parentSelect.value = "a";
    form.onsubmit({ preventDefault() {} });
    assert.equal(plan.activities.find((x) => x.id === "d1").parentId, "a");

    // Assign Del 2 under Huvud A; Del 1 (a subactivity) must NOT be offered as parent
    editActivity(plan, commit, view, plan.activities[3]);
    dialog = app.children.at(-1);
    form = dialog.children[0];
    parentSelect = findAll(form, (n) => n.tagName === "SELECT" && n.title === "Huvudaktivitet")[0];
    assert.ok(parentSelect);
    const parentValues = parentSelect.children.map((o) => o.value);
    assert.equal(parentValues.includes("d1"), false, "Subactivity cannot be selected as parent (max depth 1)");
    assert.equal(parentValues.includes("a"), true);
    parentSelect.value = "a";
    form.onsubmit({ preventDefault() {} });
    assert.equal(plan.activities.find((x) => x.id === "d2").parentId, "a");

    // Editing Huvud A (which has children) must NOT offer Huvudaktivitet select
    editActivity(plan, commit, view, plan.activities[0]);
    dialog = app.children.at(-1);
    form = dialog.children[0];
    assert.equal(
      findAll(form, (n) => n.tagName === "SELECT" && n.title === "Huvudaktivitet").length,
      0,
      "Activity with children cannot become a subactivity",
    );
    const notices = findAll(form, (n) => n.tagName === "SMALL").map((n) => n.textContent);
    assert.ok(
      notices.some((text) => text.includes("egna delar")),
      "Editor should explain why a parent activity cannot become a subactivity",
    );
    dialog.close();

    // No synthetic dependencies between parent and children; A -> B preserved
    assert.deepEqual(plan.dependencies, [{ id: "dep-ab", fromId: "a", toId: "b" }]);

    // Collapse hides subactivities in both Annual Wheel and Gantt; expand restores them
    for (const mode of ["Årshjul", "Gantt"]) {
      const collapsed = layout(plan, { year: 2028, today: "2028-05-07", mode, collapsed: new Set(["a"]) });
      assert.deepEqual(
        collapsed.visible.map((v) => v.a.id),
        ["a", "b"],
      );
      const expanded = layout(plan, { year: 2028, today: "2028-05-07", mode, collapsed: new Set() });
      assert.deepEqual(
        expanded.visible.map((v) => v.a.id),
        ["a", "b", "d1", "d2"],
      );
    }

    // JSON round-trip preserves parentId, dates, and dependency direction A -> B
    const reloaded = parseAndValidatePlanJson(serializePlan(plan));
    assert.equal(reloaded.ok, true);
    assert.deepEqual(
      reloaded.value.activities.map((x) => ({ id: x.id, parentId: x.parentId, startDate: x.startDate, endDate: x.endDate })),
      plan.activities.map((x) => ({ id: x.id, parentId: x.parentId, startDate: x.startDate, endDate: x.endDate })),
    );
    assert.deepEqual(reloaded.value.dependencies, [{ id: "dep-ab", fromId: "a", toId: "b" }]);
  });
});

test("TF-075: distinguishes subactivity from predecessor dependency without creating implicit links", () => {
  withDom(({ app, findAll }) => {
    const plan = {
      ...basePlan(),
      activities: [
        {
          id: "a",
          title: "A",
          startDate: "2028-05-10",
          endDate: "2028-05-20",
          trackIds: ["trk-1"],
          actorIds: ["act-x"],
          priority: "normal",
          parentId: null,
          notes: "",
        },
        {
          id: "b",
          title: "B",
          startDate: "2028-05-01",
          endDate: "2028-05-10",
          trackIds: ["trk-1"],
          actorIds: ["act-x"],
          priority: "normal",
          parentId: null,
          notes: "",
        },
        {
          id: "d",
          title: "D",
          startDate: "2028-05-12",
          endDate: "2028-05-15",
          trackIds: ["trk-1"],
          actorIds: ["act-x"],
          priority: "none",
          parentId: "a",
          notes: "",
        },
      ],
      dependencies: [{ id: "dep-ba", fromId: "b", toId: "a" }],
    };
    assert.equal(validatePlanDocument(plan).ok, true);

    // Only B -> A is a dependency; subactivity D is not a dependency
    assert.deepEqual(relationships(plan, plan.activities[0]), ["B → A"]);
    assert.deepEqual(relationships(plan, plan.activities[2]), []);

    editActivity(plan, () => {}, { year: 2028, today: "2028-05-07" }, plan.activities[0]);
    const dialog = app.children.at(-1);
    const form = dialog.children[0];
    const predecessorFieldset = findAll(
      form,
      (n) => n.tagName === "FIELDSET" && n.children[0]?.textContent === "Föregångare",
    )[0];
    assert.ok(predecessorFieldset);
    const checkboxes = findAll(predecessorFieldset, (n) => n.tagName === "INPUT" && n.type === "checkbox");
    const byId = new Map(checkboxes.map((c) => [c.value, c.checked]));
    assert.equal(byId.get("b"), true, "B should be checked as predecessor of A");
    assert.equal(byId.get("d"), false, "Subactivity D must not be treated as a predecessor dependency");
    dialog.close();
  });
});

test("TF-078: invalid hierarchy depth in JSON or edit is rejected without replacing valid one-level plan", () => {
  const valid = basePlan();
  valid.activities[2].parentId = "a";
  valid.activities[3].parentId = "a";
  assert.equal(validatePlanDocument(valid).ok, true);
  const validSnapshot = serializePlan(valid);

  // Attempt to import JSON with depth 2 (d2 -> d1 -> a)
  const invalidDoc = structuredClone(valid);
  invalidDoc.activities[3].parentId = "d1";
  const failedImport = parseAndValidatePlanJson(JSON.stringify(invalidDoc));
  assert.equal(failedImport.ok, false);
  assert.ok(
    failedImport.errors.some((e) => e.code === "HIERARCHY_DEPTH_EXCEEDED"),
    "Import must fail with HIERARCHY_DEPTH_EXCEEDED",
  );

  // Transactional editPlan also rejects depth 2 and leaves valid plan untouched
  assert.throws(
    () =>
      editPlan(valid, (draft) => {
        draft.activities[3].parentId = "d1";
      }),
    /HIERARCHY_DEPTH_EXCEEDED/,
  );
  assert.equal(serializePlan(valid), validSnapshot);

  // Subsequent reload of valid one-level hierarchy succeeds
  const reloaded = parseAndValidatePlanJson(validSnapshot);
  assert.equal(reloaded.ok, true);
  assert.deepEqual(reloaded.value, valid);
});
