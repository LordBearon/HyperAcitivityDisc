import test from "node:test";
import assert from "node:assert/strict";
import { bases, profile, parts, contrast, withPart, validStyle } from "../../src/plan/styles.js";
import { appearance, standardStyle } from "../../src/vyer/index.js";
import { createReferencePlanFixture, serializePlan, validatePlanDocument } from "../../src/plan/schema.js";

test("v1 presentation survives migration, unknown versions and malformed styles fail closed",()=>{
  const plan = createReferencePlanFixture();
  plan.schemaVersion = 1;
  plan.presentation = {themeMode:"light",fontId:"georgia",paletteId:"coast"};
  const copy = JSON.parse(serializePlan(plan));
  assert.equal(copy.schemaVersion,2);
  assert.deepEqual(copy.presentation,plan.presentation);
  assert.deepEqual(copy.activities,plan.activities);
  assert.match(appearance(copy.presentation).font,/Georgia/);
  plan.presentation.style = {base:"swiss",overrides:{}};
  assert.equal(validatePlanDocument(plan).ok,false);
  for (const overrides of [{bg:"url(x)"},{gap:9},{colors:[]},{family:"<svg>"},{other:true},{frame:1},{transparent:1}]) {
    copy.presentation.style = {base:"swiss",overrides};
    assert.equal(validatePlanDocument(copy).ok,false);
  }
  assert.equal(validStyle({base:"missing",overrides:{}}),false);
});

test("All bases resolve distinct, readable tokens and all parts reset independently",()=>{
  const plan = createReferencePlanFixture();
  const signatures = new Set();
  for (const [base] of bases) {
    const style = {base,overrides:{}};
    plan.presentation.style = style;
    const tokens = appearance(plan.presentation);
    assert.equal(new Set(tokens.colors).size,10);
    signatures.add([tokens.bg,tokens.accent,tokens.ink,tokens.radius,tokens.font].join());
    assert.ok(contrast(tokens.ink,tokens.bg)>=4.5 && contrast(tokens.bandInk,tokens.band)>=4.5);
    for (const color of [...tokens.colors,"#000000","#ffffff","#777777"]) {
      assert.ok(contrast(color,tokens.numberInk(color))>=4.5);
    }
    const source = profile(base,standardStyle(plan.presentation));
    for (const part of Object.keys(parts)) {
      const mixed = withPart(style,part,source);
      assert.ok(validStyle(mixed));
      assert.deepEqual(Object.keys(mixed.overrides),parts[part]);
      assert.deepEqual(withPart(mixed,part),style);
    }
    assert.deepEqual(JSON.parse(serializePlan(plan)).presentation.style,style);
  }
  assert.equal(signatures.size,15);
});
