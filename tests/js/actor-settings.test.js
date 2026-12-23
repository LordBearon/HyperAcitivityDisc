import test from "node:test";
import assert from "node:assert/strict";
import {
  DEFAULT_ACTOR_SETTINGS,
  getActorSettings,
  parseAndValidatePlanJson,
  serializePlan,
  validatePlanDocument,
} from "../../src/plan/schema.js";
import { editPlan } from "../../src/plan/editor.js";
import { actorModes, editActivity, editActorSettings } from "../../src/vyer/editor.js";

function fakeDom() {
  class FakeElement {
    constructor(tag) {
      this.tag = tag;
      this.attrs = {};
      this.children = [];
      this.textContent = "";
      this.value = "";
      this.checked = false;
      this.removed = false;
      this.open = false;
    }
    setAttribute(k, v) { this.attrs[k] = String(v); }
    getAttribute(k) { return this.attrs[k] ?? null; }
    append(...nodes) {
      for (const n of nodes) {
        if (typeof n === "string") this.textContent += n;
        else if (n) this.children.push(n);
      }
    }
    get lastChild() { return this.children[this.children.length - 1]; }
    showModal() { this.open = true; }
    close() { this.open = false; if (this.onclose) this.onclose(); }
    remove() { this.removed = true; }
    findAll(pred, out = []) {
      if (pred(this)) out.push(this);
      for (const c of this.children) c.findAll(pred, out);
      return out;
    }
  }
  const app = new FakeElement("div");
  app.id = "app";
  const oldDoc = globalThis.document;
  globalThis.document = {
    createElement: tag => new FakeElement(tag),
    getElementById: id => (id === "app" ? app : null),
  };
  return {
    app,
    restore() {
      if (oldDoc === undefined) delete globalThis.document;
      else globalThis.document = oldDoc;
    },
  };
}

function samplePlan() {
  return {
    schemaVersion: 1,
    meta: { title: "Aktörsplan" },
    presentation: { themeMode: "dark", fontId: "system-sans", paletteId: "default" },
    tracks: [{ id: "t1", name: "Spår 1" }],
    actors: [
      { id: "a1", name: "Projektledare" },
      { id: "a2", name: "Kommunikation" },
    ],
    activities: [
      {
        id: "act1", title: "Planera", startDate: "2028-02-01", endDate: "2028-02-10",
        trackIds: ["t1"], actorIds: ["a1"], priority: "normal", notes: "", parentId: null,
      },
      {
        id: "act2", title: "Genomföra", startDate: "2028-03-01", endDate: "2028-03-10",
        trackIds: ["t1"], actorIds: ["a1", "a2"], priority: "high", notes: "", parentId: null,
      },
    ],
    dependencies: [],
  };
}

test("TF-038 / BES-031: project actorSettings defaults, JSON roundtrip, and strict validation", () => {
  const base = samplePlan();
  assert.deepEqual(getActorSettings(base), {
    mode: DEFAULT_ACTOR_SETTINGS.mode,
    roles: [...DEFAULT_ACTOR_SETTINGS.roles],
  });
  const updated = editPlan(base, d => {
    d.meta.actorSettings = { mode: "roles-and-names", roles: ["Ansvarig", "Granskare"] };
  });
  const parsed = parseAndValidatePlanJson(serializePlan(updated));
  assert.equal(parsed.ok, true);
  assert.deepEqual(parsed.value.meta.actorSettings, {
    mode: "roles-and-names",
    roles: ["Ansvarig", "Granskare"],
  });

  // Invalid mode, duplicate roles, and unknown fields are rejected without mutating plan.
  const badMode = validatePlanDocument({
    ...base,
    meta: { title: "X", actorSettings: { mode: "invalid", roles: ["A"] } },
  });
  assert.equal(badMode.ok, false);
  assert.equal(badMode.errors[0].code, "INVALID_ACTOR_MODE");

  const dupRole = validatePlanDocument({
    ...base,
    meta: { title: "X", actorSettings: { mode: "roles", roles: ["A", " A "] } },
  });
  assert.equal(dupRole.ok, false);
  assert.equal(dupRole.errors[0].code, "DUPLICATE_ACTOR_ROLE");

  const extraField = validatePlanDocument({
    ...base,
    meta: { title: "X", actorSettings: { mode: "free", roles: [], extra: true } },
  });
  assert.equal(extraField.ok, false);
  assert.equal(extraField.errors[0].code, "UNKNOWN_FIELD");
});

test("TF-038 / AC-038: common actor setting applies to existing and new activities, cancel preserves, reset keeps actor links", () => {
  const dom = fakeDom();
  try {
    let plan = samplePlan();
    const commit = fn => { plan = editPlan(plan, fn); };
    const view = { year: 2028, today: "2028-02-01", actorWarnings: true };

    // 1. Open actor settings, change fields, then cancel -> plan unchanged.
    editActorSettings(plan, commit);
    let dialog = dom.app.children.at(-1);
    let modeSelect = dialog.findAll(n => n.tag === "select")[0];
    let rolesArea = dialog.findAll(n => n.tag === "textarea")[0];
    modeSelect.value = "roles-and-names";
    rolesArea.value = "Beställare\nUtförare";
    dialog.findAll(n => n.tag === "button" && n.textContent === "Avbryt")[0].onclick();
    assert.equal(plan.meta.actorSettings, undefined);

    // 2. Change setting and confirm -> applies to both existing activities and a new 3rd activity.
    editActorSettings(plan, commit);
    dialog = dom.app.children.at(-1);
    modeSelect = dialog.findAll(n => n.tag === "select")[0];
    rolesArea = dialog.findAll(n => n.tag === "textarea")[0];
    modeSelect.value = "roles-and-names";
    rolesArea.value = "Beställare\nUtförare";
    dialog.findAll(n => n.tag === "form")[0].onsubmit({ preventDefault() {} });
    assert.deepEqual(plan.meta.actorSettings, {
      mode: "roles-and-names",
      roles: ["Beställare", "Utförare"],
    });

    for (const act of plan.activities) {
      editActivity(plan, commit, view, act);
      const actDialog = dom.app.children.at(-1);
      const fs = actDialog.findAll(n => n.tag === "fieldset" && n.getAttribute("data-actor-mode"))[0];
      assert.equal(fs.getAttribute("data-actor-mode"), "roles-and-names");
      assert.equal(fs.findAll(n => n.tag === "legend")[0].textContent, "Aktörer · " + actorModes.get("roles-and-names"));
      const opts = fs.findAll(n => n.tag === "option").map(o => o.value);
      assert.deepEqual(opts, ["Beställare", "Utförare"]);
      actDialog.close();
    }

    // Create a 3rd activity under the new setting without separate reselection.
    editActivity(plan, commit, view);
    const newDialog = dom.app.children.at(-1);
    const newFs = newDialog.findAll(n => n.tag === "fieldset" && n.getAttribute("data-actor-mode"))[0];
    assert.equal(newFs.getAttribute("data-actor-mode"), "roles-and-names");
    newDialog.findAll(n => n.tag === "input" && n.required && !n.type)[0].value = "Följa upp";
    newFs.findAll(n => n.tag === "input" && n.type === "checkbox")[0].checked = true;
    newDialog.findAll(n => n.tag === "form")[0].onsubmit({ preventDefault() {} });
    assert.equal(plan.activities.length, 3);
    const linksBeforeReset = plan.activities.map(a => [a.id, a.actorIds]);

    // 3. Reset to defaults -> all 3 activities reflect default mode and ZERO actor links are lost.
    editActorSettings(plan, commit);
    dialog = dom.app.children.at(-1);
    dialog.findAll(n => n.tag === "button" && n.textContent === "Återställ standard")[0].onclick();
    dialog.findAll(n => n.tag === "form")[0].onsubmit({ preventDefault() {} });
    assert.deepEqual(plan.meta.actorSettings, {
      mode: DEFAULT_ACTOR_SETTINGS.mode,
      roles: [...DEFAULT_ACTOR_SETTINGS.roles],
    });
    assert.deepEqual(plan.activities.map(a => [a.id, a.actorIds]), linksBeforeReset);
    for (const act of plan.activities) {
      editActivity(plan, commit, view, act);
      const actDialog = dom.app.children.at(-1);
      const fs = actDialog.findAll(n => n.tag === "fieldset" && n.getAttribute("data-actor-mode"))[0];
      assert.equal(fs.getAttribute("data-actor-mode"), "roles");
      actDialog.close();
    }
  } finally {
    dom.restore();
  }
});
