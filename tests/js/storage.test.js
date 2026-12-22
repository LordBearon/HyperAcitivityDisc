import test from "node:test";
import assert from "node:assert/strict";
import { replacement } from "../../src/lagring/index.js";
import { createReferencePlanFixture, serializePlan } from "../../src/plan/schema.js";
test("validate before prompting, preserve identities after reload",()=>{
  const text = serializePlan(createReferencePlanFixture());
  for (const invalid of ["{", '{"schemaVersion":2}']) {
    assert.throws(()=>replacement(invalid,true,()=>assert.fail()),/Ogiltig/);
  }
  assert.equal(replacement(text,true,()=>false),null);
  assert.equal(serializePlan(replacement(text,true,()=>true)),text);
});
