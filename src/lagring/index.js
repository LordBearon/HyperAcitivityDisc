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
