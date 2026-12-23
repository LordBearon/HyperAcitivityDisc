import test from "node:test";
import assert from "node:assert/strict";
import { createEmptyPlan, serializePlan } from "../../src/plan/schema.js";
import {
  LOCAL_COPY_KEY,
  createSessionStorageState,
  deleteLocalCopy,
  disableLocalAutoSave,
  enableLocalAutoSave,
  hasLocalCopy,
  readLocalCopy,
  writeLocalCopy,
} from "../../src/lagring/index.js";

function memoryStore(initial = {}) {
  const map = new Map(Object.entries(initial));
  return {
    map,
    getItem(k) { return map.has(k) ? map.get(k) : null; },
    setItem(k, v) { map.set(k, String(v)); },
    removeItem(k) { map.delete(k); },
  };
}

function failingStore(mode = "write") {
  const map = new Map();
  return {
    getItem(k) {
      if (mode === "all") throw new Error("SecurityError");
      return map.has(k) ? map.get(k) : null;
    },
    setItem() { throw new Error("QuotaExceededError"); },
    removeItem() { throw new Error("SecurityError"); },
  };
}

function makePlan(title) {
  const p = createEmptyPlan();
  p.meta.title = title;
  p.tracks.push({ id: "t1", name: "Spår 1" });
  p.activities.push({
    id: "a1",
    title: `${title} <img src="https://example.invalid/probe"> & "1"`,
    startDate: "2028-04-01",
    endDate: "2028-04-10",
    trackIds: ["t1"],
    actorIds: [],
    priority: "normal",
    notes: "",
    parentId: null,
  });
  return p;
}

test("TF-043 / TF-055: session starts disabled, saves when enabled, reads back with exact text, and does not write when disabled", () => {
  const store = memoryStore();
  const s1 = createSessionStorageState();
  assert.equal(s1.localAutoSaveEnabled, false);
  const planA = makePlan("Plan A");
  assert.equal(writeLocalCopy(s1, planA, store).issue, "disabled");
  assert.equal(hasLocalCopy(store).exists, false);

  const enabled = enableLocalAutoSave(s1, planA, store, () => false);
  assert.equal(enabled.ok, true);
  assert.equal(s1.localAutoSaveEnabled, true);
  assert.equal(s1.hasUnsavedChanges, false);

  // New session: starts disabled, neutral probe finds copy, readLocalCopy validates & preserves text.
  const s2 = createSessionStorageState();
  assert.equal(s2.localAutoSaveEnabled, false);
  assert.equal(hasLocalCopy(store).exists, true);
  const loaded = readLocalCopy(store);
  assert.equal(loaded.status, "ok");
  assert.equal(loaded.plan.meta.title, "Plan A");
  assert.equal(loaded.plan.activities[0].title, planA.activities[0].title);

  // Editing without re-enabling does not overwrite stored copy.
  const edited = makePlan("Plan A ändrad utan lagring");
  assert.equal(writeLocalCopy(s2, edited, store).issue, "disabled");
  assert.equal(readLocalCopy(store).plan.meta.title, "Plan A");

  // Disable after plan switch leaves stored copy untouched.
  disableLocalAutoSave(s1);
  assert.equal(s1.localAutoSaveEnabled, false);
});

test("TF-044: deleteLocalCopy removes only LOCAL_COPY_KEY and preserves unrelated keys; denied storage gives no false saved state", () => {
  const store = memoryStore({ "other.app.key": "keep-me" });
  const s = createSessionStorageState();
  const planA = makePlan("Plan A");
  assert.equal(enableLocalAutoSave(s, planA, store, () => true).ok, true);
  assert.equal(hasLocalCopy(store).exists, true);

  const del = deleteLocalCopy(s, store);
  assert.equal(del.ok, true);
  assert.equal(hasLocalCopy(store).exists, false);
  assert.equal(store.getItem("other.app.key"), "keep-me");
  assert.equal(s.localAutoSaveEnabled, false);

  // Denied/full storage fails safely without claiming saved.
  const denied = failingStore("write");
  const sDenied = createSessionStorageState();
  const res = enableLocalAutoSave(sDenied, planA, denied, () => true);
  assert.equal(res.ok, false);
  assert.equal(res.issue, "unavailable");
  assert.equal(sDenied.localAutoSaveEnabled, false);
  assert.equal(sDenied.hasUnsavedChanges, true);

  const blockedAll = failingStore("all");
  assert.equal(hasLocalCopy(blockedAll).ok, false);
  assert.equal(readLocalCopy(blockedAll).status, "unavailable");
});

test("TF-072 / TF-079: overwrite confirmation protects saved plan A, external conflict halts write, corrupt/newer copy is rejected cleanly", () => {
  const store = memoryStore();
  const sA = createSessionStorageState();
  const planA = makePlan("Plan A");
  assert.equal(enableLocalAutoSave(sA, planA, store, () => false).ok, true);

  // Plan B tries to enable local save; declining overwrite keeps Plan A intact.
  const sB = createSessionStorageState();
  const planB = makePlan("Plan B");
  let prompted = 0;
  const declined = enableLocalAutoSave(sB, planB, store, () => { prompted += 1; return false; });
  assert.equal(prompted, 1);
  assert.equal(declined.ok, false);
  assert.equal(declined.issue, "declined");
  assert.equal(sB.localAutoSaveEnabled, false);
  assert.equal(readLocalCopy(store).plan.meta.title, "Plan A");

  // External tab modifies stored copy -> writeLocalCopy detects conflict and stops overwriting.
  store.setItem(LOCAL_COPY_KEY, serializePlan(makePlan("Plan C extern")));
  const conflict = writeLocalCopy(sA, makePlan("Plan A sen"), store);
  assert.equal(conflict.ok, false);
  assert.equal(conflict.issue, "conflict");
  assert.equal(sA.localAutoSaveEnabled, false);
  assert.equal(sA.hasUnsavedChanges, true);
  assert.equal(readLocalCopy(store).plan.meta.title, "Plan C extern");

  // Corrupt JSON and newer schemaVersion are rejected without partial load.
  store.setItem(LOCAL_COPY_KEY, "{broken-json");
  assert.equal(readLocalCopy(store).status, "unreadable");
  store.setItem(LOCAL_COPY_KEY, JSON.stringify({ schemaVersion: 99, tracks: [], actors: [], activities: [], dependencies: [] }));
  assert.equal(readLocalCopy(store).status, "newer");
});
