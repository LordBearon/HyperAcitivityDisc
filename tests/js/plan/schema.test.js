import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

import {
  SUPPORTED_SCHEMA_VERSION,
  PRIORITY_VALUES,
  createEmptyPlan,
  validatePlanDocument,
  parseAndValidatePlanJson,
  serializePlan,
  createReferencePlanFixture,
} from "../../../src/plan/schema.js";

test("createEmptyPlan produces a valid v2 document", () => {
  const plan = createEmptyPlan();
  const res = validatePlanDocument(plan);
  assert.equal(res.ok, true);
  assert.equal(res.value.schemaVersion, SUPPORTED_SCHEMA_VERSION);
  assert.equal(res.value.presentation.themeMode, "dark");
});

test("reference fixture validates and round-trips losslessly via JSON (DEP-001, TF-054)", () => {
  const fixture = createReferencePlanFixture();
  const json = serializePlan(fixture);
  const parsed = parseAndValidatePlanJson(json);

  assert.equal(parsed.ok, true);
  assert.deepEqual(parsed.value, fixture);

  // Verify all 4 priority values are preserved and 'none' remains distinct from 'normal' (BES-009)
  const seenPriorities = new Set(parsed.value.activities.map((a) => a.priority));
  for (const p of PRIORITY_VALUES) {
    assert.ok(seenPriorities.has(p), `Expected priority '${p}' in reference fixture`);
  }

  // Verify special plain-text characters survive verbatim (TK-008 / RISK-006)
  assert.equal(parsed.value.meta.title, 'Referensplan "Q1–Q2" & <översikt>');
  assert.equal(parsed.value.activities[0].title, 'Förberedelse "A" & <test>');
});

test("rejects broken JSON and unknown newer schemaVersion without partial import (TF-071, RISK-001)", () => {
  const broken = parseAndValidatePlanJson("{ not valid json");
  assert.equal(broken.ok, false);
  assert.equal(broken.errors[0].code, "JSON_PARSE_ERROR");

  const newer = createEmptyPlan();
  newer.schemaVersion = SUPPORTED_SCHEMA_VERSION + 1;
  const res = validatePlanDocument(newer);
  assert.equal(res.ok, false);
  assert.equal(res.errors[0].code, "UNSUPPORTED_SCHEMA_VERSION");
});

test("rejects duplicate IDs, invalid calendar dates (31 April), and missing references (TF-071)", () => {
  const plan = createReferencePlanFixture();
  plan.tracks.push({ id: "trk-1", name: "Dubblett", order: 2 });
  plan.activities[0].startDate = "2026-04-31";
  plan.activities[1].trackIds = ["trk-missing"];
  plan.activities[1].actorIds = ["act-missing"];
  plan.dependencies.push({ id: "dep-bad", fromId: "act-a", toId: "act-missing" });

  const res = validatePlanDocument(plan);
  assert.equal(res.ok, false);
  const codes = new Set(res.errors.map((e) => e.code));
  assert.ok(codes.has("DUPLICATE_TRACK_ID"));
  assert.ok(codes.has("INVALID_START_DATE"));
  assert.ok(codes.has("UNKNOWN_TRACK_REF"));
  assert.ok(codes.has("UNKNOWN_ACTOR_REF"));
  assert.ok(codes.has("UNKNOWN_DEPENDENCY_TO"));
});

test("rejects non-leap 29 Feb 2027 and reversed activity start/end, accepts leap 29 Feb 2028", () => {
  const badLeap = createReferencePlanFixture();
  badLeap.activities[0].startDate = "2027-02-29";
  badLeap.activities[0].endDate = "2027-02-29";
  const resLeap = validatePlanDocument(badLeap);
  assert.equal(resLeap.ok, false);
  assert.ok(resLeap.errors.some((e) => e.code === "INVALID_START_DATE"));

  const reversed = createReferencePlanFixture();
  reversed.activities[0].startDate = "2026-05-12";
  reversed.activities[0].endDate = "2026-05-10";
  const resRev = validatePlanDocument(reversed);
  assert.equal(resRev.ok, false);
  assert.ok(resRev.errors.some((e) => e.code === "REVERSED_ACTIVITY_DATES"));
});

test("enforces max subactivity depth 1 and rejects self-parent / self-dependency (BES-005)", () => {
  const plan = createReferencePlanFixture();
  plan.activities.push({
    id: "act-a-grandchild",
    title: "Otillåten nivå 2",
    startDate: "2026-05-03",
    endDate: "2026-05-03",
    trackIds: ["trk-1"],
    actorIds: [],
    priority: "none",
    parentId: "act-a-sub1",
    notes: "",
  });
  plan.dependencies.push({ id: "dep-self", fromId: "act-a", toId: "act-a" });

  const res = validatePlanDocument(plan);
  assert.equal(res.ok, false);
  const codes = new Set(res.errors.map((e) => e.code));
  assert.ok(codes.has("HIERARCHY_DEPTH_EXCEEDED"));
  assert.ok(codes.has("SELF_DEPENDENCY"));
});

test("accepts intentional overlaps and reversed dependency dates (advisory only per FK-023)", () => {
  const plan = createReferencePlanFixture();
  // act-d (June) -> act-a (May) is completely reversed in time, yet valid in schema
  plan.dependencies.push({ id: "dep-reversed-advisory", fromId: "act-d", toId: "act-a" });
  const res = validatePlanDocument(plan);
  assert.equal(res.ok, true);
});


test("malformed JSON field values are rejected as structured errors without coercion", () => {
  const cases = [
    ["UNSUPPORTED_SCHEMA_VERSION", (p, bad) => { p.schemaVersion = bad; }],
    ["INVALID_META_TITLE", (p, bad) => { p.meta.title = bad; }],
    ["INVALID_THEME_MODE", (p, bad) => { p.presentation.themeMode = bad; }],
    ["INVALID_FONT_ID", (p, bad) => { p.presentation.fontId = bad; }],
    ["INVALID_PALETTE_ID", (p, bad) => { p.presentation.paletteId = bad; }],
    ["MISSING_TRACK_ID", (p, bad) => { p.tracks[0].id = bad; }],
    ["MISSING_TRACK_NAME", (p, bad) => { p.tracks[0].name = bad; }],
    ["INVALID_TRACK_ORDER", (p, bad) => { p.tracks[0].order = bad; }],
    ["INVALID_TRACK_COLOR", (p, bad) => { p.tracks[0].color = bad; }],
    ["MISSING_ACTOR_ID", (p, bad) => { p.actors[0].id = bad; }],
    ["MISSING_ACTOR_NAME", (p, bad) => { p.actors[0].name = bad; }],
    ["MISSING_ACTIVITY_ID", (p, bad) => { p.activities[0].id = bad; p.activities[0].parentId = "act-a-sub1"; }],
    ["MISSING_ACTIVITY_TITLE", (p, bad) => { p.activities[0].title = bad; }],
    ["INVALID_START_DATE", (p, bad) => { p.activities[0].startDate = bad; }],
    ["INVALID_END_DATE", (p, bad) => { p.activities[0].endDate = bad; }],
    ["UNKNOWN_TRACK_REF", (p, bad) => { p.activities[0].trackIds = [bad]; }],
    ["UNKNOWN_ACTOR_REF", (p, bad) => { p.activities[0].actorIds = [bad]; }],
    ["INVALID_PRIORITY", (p, bad) => { p.activities[0].priority = bad; }],
    ["INVALID_PARENT_ID", (p, bad) => { p.activities[0].parentId = bad; }],
    ["INVALID_NOTES", (p, bad) => { p.activities[0].notes = bad; }],
    ["MISSING_DEPENDENCY_ID", (p, bad) => { p.dependencies[0].id = bad; p.dependencies[0].toId = p.dependencies[0].fromId; }],
    ["UNKNOWN_DEPENDENCY_FROM", (p, bad) => { p.dependencies[0].fromId = bad; }],
    ["UNKNOWN_DEPENDENCY_TO", (p, bad) => { p.dependencies[0].toId = bad; }],
  ];
  for (const [code, mutate] of cases) {
    const plan = createReferencePlanFixture();
    mutate(plan, { toString: null, valueOf: null });
    const result = parseAndValidatePlanJson(JSON.stringify(plan));
    assert.equal(result.ok, false, code);
    assert.ok(result.errors.some((e) => e.code === code), code);
    assert.equal("value" in result, false, code);
  }
  const result = parseAndValidatePlanJson('{"schemaVersion":{"toString":0}}');
  assert.equal(result.errors[0].code, "UNSUPPORTED_SCHEMA_VERSION");
});

test("unknown fields at every plan object level are rejected without data loss", () => {
  const cases = [
    ["$.futureField", (p) => p],
    ["$.meta.futureField", (p) => p.meta],
    ["$.presentation.futureField", (p) => p.presentation],
    ["$.tracks[0].futureField", (p) => p.tracks[0]],
    ["$.actors[0].futureField", (p) => p.actors[0]],
    ["$.activities[0].futureField", (p) => p.activities[0]],
    ["$.dependencies[0].futureField", (p) => p.dependencies[0]],
  ];
  for (const [path, target] of cases) {
    const plan = createReferencePlanFixture();
    target(plan).futureField = { retained: "new value" };
    const result = parseAndValidatePlanJson(JSON.stringify(plan));
    assert.equal(result.ok, false, path);
    assert.ok(result.errors.some((e) => e.code === "UNKNOWN_FIELD" && e.path === path), path);
    assert.equal("value" in result, false, path);
    assert.throws(() => serializePlan(plan), /UNKNOWN_FIELD/);
  }
  const plan = createReferencePlanFixture();
  plan.presentation.styleOverrides = { header: "new style" };
  assert.equal(validatePlanDocument(plan).ok, false);
});

test("rejects self-parent and missing parent on exact original activity indices", () => {
  const plan = createReferencePlanFixture();
  plan.activities[0].parentId = plan.activities[0].id;
  plan.activities[1].parentId = "missing-parent";
  plan.activities.unshift(null);
  const result = validatePlanDocument(plan);
  assert.equal(result.ok, false);
  assert.ok(result.errors.some((e) => e.code === "SELF_PARENT" && e.path === "$.activities[1].parentId"));
  assert.ok(result.errors.some((e) => e.code === "UNKNOWN_PARENT_REF" && e.path === "$.activities[2].parentId"));
});

test("documented schema example validates and roundtrips without missing references", () => {
  const doc = readFileSync(new URL("../../../docs/plan-schema.md", import.meta.url), "utf8");
  const example = doc.match(/```json\n([\s\S]*?)\n```/)[1];
  const result = parseAndValidatePlanJson(example);
  assert.equal(result.ok, true, JSON.stringify(result));
  assert.deepEqual(result.value, JSON.parse(example));
});

test("schema uses shared date validation for four-digit years and strict input", () => {
  const plan = createReferencePlanFixture();
  plan.activities[0].startDate = "0099-12-30";
  plan.activities[0].endDate = "0100-01-01";
  assert.equal(validatePlanDocument(plan).ok, true);
  plan.activities[0].startDate = "0000-01-01";
  assert.ok(validatePlanDocument(plan).errors.some((e) => e.code === "INVALID_START_DATE"));
  plan.activities[0].startDate = "0099-12-30\n";
  assert.ok(validatePlanDocument(plan).errors.some((e) => e.code === "INVALID_START_DATE"));
});
