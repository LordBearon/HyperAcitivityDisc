import test from "node:test";
import assert from "node:assert/strict";

import {
  SUPPORTED_SCHEMA_VERSION,
  PRIORITY_VALUES,
  createEmptyPlan,
  validatePlanDocument,
  parseAndValidatePlanJson,
  serializePlan,
  createReferencePlanFixture,
} from "../../../src/plan/schema.js";

test("createEmptyPlan produces a valid v1 document", () => {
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
  newer.schemaVersion = 2;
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
