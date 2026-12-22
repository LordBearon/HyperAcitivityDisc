/**
 * Application composition root for HyperActivityDisc (ARK-001).
 */

import { createEmptyPlanShell } from "../plan/index.js";
import { DEFAULT_THEME, renderBootstrapShell } from "../vyer/index.js";
import { createSessionStorageState } from "../lagring/index.js";
import { getExportCapabilities } from "../export/index.js";

export function createInitialAppState() {
  return {
    plan: createEmptyPlanShell(),
    theme: DEFAULT_THEME,
    storage: createSessionStorageState(),
    exportCapabilities: getExportCapabilities(),
  };
}

export function mountApp(rootEl) {
  const state = createInitialAppState();
  renderBootstrapShell(rootEl, state);
  return state;
}

if (typeof document !== "undefined") {
  const rootEl = document.getElementById("app");
  if (rootEl) {
    mountApp(rootEl);
  }
}
