import { parseAndValidatePlanJson, serializePlan } from "../plan/schema.js";

export const LOCAL_COPY_KEY = "hyperactivitydisc.localCopy.v1";

function defaultStore() {
  try {
    return typeof globalThis !== "undefined" && globalThis.localStorage ? globalThis.localStorage : null;
  } catch {
    return null;
  }
}

export function replacement(text, dirty, approve) {
  const result = parseAndValidatePlanJson(text);
  if (!result.ok) throw new Error("Ogiltig plan ("+result.errors[0].code+"). Planen är oförändrad.");
  return !dirty || approve() ? result.value : null;
}

export function download(data,type,name) {
  const url = URL.createObjectURL(new Blob([data],{type}));
  const link = document.createElement("a");
  link.download = name;
  link.href = url;
  link.click();
  setTimeout(()=>URL.revokeObjectURL(url),60000);
}

/**
 * Storage module entry point for HyperActivityDisc (ARK-001, ARK-004, BES-022, BES-032).
 * Automatic local persistence is always disabled at session start.
 */
export function createSessionStorageState() {
  return {
    localAutoSaveEnabled: false,
    hasUnsavedChanges: false,
    knownRecord: undefined,
    issue: "",
  };
}

export function disableLocalAutoSave(storage) {
  storage.localAutoSaveEnabled = false;
}

export function hasLocalCopy(store = defaultStore()) {
  if (!store) return { ok: false, exists: false, raw: null, issue: "unavailable" };
  try {
    const raw = store.getItem(LOCAL_COPY_KEY);
    return { ok: true, exists: raw !== null, raw };
  } catch {
    return { ok: false, exists: false, raw: null, issue: "unavailable" };
  }
}

export function readLocalCopy(store = defaultStore()) {
  const probe = hasLocalCopy(store);
  if (!probe.ok) return { status: "unavailable", record: null };
  if (!probe.exists) return { status: "empty", record: null };
  const parsed = parseAndValidatePlanJson(probe.raw);
  if (parsed.ok) return { status: "ok", record: probe.raw, plan: parsed.value };
  const code = parsed.errors[0]?.code || "INVALID_JSON";
  const status = code === "UNSUPPORTED_SCHEMA_VERSION" ? "newer" : "unreadable";
  return { status, record: probe.raw, code };
}

export function writeLocalCopy(storage, plan, store = defaultStore(), force = false) {
  if (!storage.localAutoSaveEnabled && !force) return { ok: false, issue: "disabled" };
  const probe = hasLocalCopy(store);
  if (!probe.ok) {
    storage.localAutoSaveEnabled = false;
    storage.hasUnsavedChanges = true;
    storage.issue = "unavailable";
    return { ok: false, issue: "unavailable" };
  }
  if (!force && storage.knownRecord !== undefined && probe.raw !== storage.knownRecord) {
    storage.localAutoSaveEnabled = false;
    storage.hasUnsavedChanges = true;
    storage.issue = "conflict";
    return { ok: false, issue: "conflict" };
  }
  try {
    const raw = serializePlan(plan);
    store.setItem(LOCAL_COPY_KEY, raw);
    if (store.getItem(LOCAL_COPY_KEY) !== raw) {
      throw new Error("Verification failed");
    }
    storage.knownRecord = raw;
    storage.hasUnsavedChanges = false;
    storage.issue = "";
    return { ok: true, record: raw };
  } catch {
    storage.localAutoSaveEnabled = false;
    storage.hasUnsavedChanges = true;
    storage.issue = "unavailable";
    return { ok: false, issue: "unavailable" };
  }
}

export function enableLocalAutoSave(storage, plan, store = defaultStore(), approveOverwrite = () => false) {
  const probe = hasLocalCopy(store);
  if (!probe.ok) {
    storage.localAutoSaveEnabled = false;
    storage.hasUnsavedChanges = true;
    storage.issue = "unavailable";
    return { ok: false, issue: "unavailable" };
  }
  const hasOtherCopy = probe.exists && probe.raw !== storage.knownRecord;
  if (hasOtherCopy && !approveOverwrite()) {
    storage.localAutoSaveEnabled = false;
    storage.issue = "declined";
    return { ok: false, issue: "declined" };
  }
  storage.localAutoSaveEnabled = true;
  return writeLocalCopy(storage, plan, store, true);
}

export function deleteLocalCopy(storage, store = defaultStore()) {
  if (!store) {
    storage.issue = "unavailable";
    return { ok: false, issue: "unavailable" };
  }
  try {
    store.removeItem(LOCAL_COPY_KEY);
    if (store.getItem(LOCAL_COPY_KEY) !== null) {
      throw new Error("Removal verification failed");
    }
    storage.knownRecord = null;
    storage.localAutoSaveEnabled = false;
    storage.issue = "";
    return { ok: true };
  } catch {
    storage.issue = "unavailable";
    return { ok: false, issue: "unavailable" };
  }
}
