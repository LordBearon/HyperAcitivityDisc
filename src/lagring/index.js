import { parseAndValidatePlanJson } from "../plan/schema.js";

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
 * Storage module entry point for HyperActivityDisc (ARK-001, ARK-004, BES-022).
 * Automatic local persistence is always disabled at session start.
 */

export function createSessionStorageState() {
  return {
    localAutoSaveEnabled: false,
    hasUnsavedChanges: false,
  };
}
