import test from "node:test";
import assert from "node:assert/strict";
import { editPlan, put } from "../../../src/plan/editor.js";
import { createReferencePlanFixture } from "../../../src/plan/schema.js";

test("edits and rejected drafts never mutate the original", () => {
  const plan = createReferencePlanFixture();
  const original = structuredClone(plan);
  const changed = editPlan(plan, p => put(p.activities, { ...p.activities[0], title: "<ny>" }));
  assert.equal(changed.activities[0].title, "<ny>");
  assert.equal(changed.activities[0].id, plan.activities[0].id);
  assert.throws(() => editPlan(plan, p => { p.activities[1].trackIds = []; }));
  assert.deepEqual(plan, original);
});
