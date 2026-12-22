/**
 * View module entry point for HyperActivityDisc (ARK-001, ARK-005, BES-028).
 * Owns offline-safe theme modes, Office-compatible font stacks, and view rendering.
 */

export const DEFAULT_THEME = "dark";
export const THEME_MODES = Object.freeze(["dark", "light"]);

export const FONT_BANK = Object.freeze([
  {
    id: "system-sans",
    label: "System Sans (Calibri / Segoe UI)",
    stack: '"Segoe UI", Calibri, Arial, Helvetica, sans-serif',
  },
  {
    id: "arial",
    label: "Arial / Helvetica",
    stack: 'Arial, Helvetica, "Liberation Sans", sans-serif',
  },
  {
    id: "georgia",
    label: "Georgia / Cambria",
    stack: 'Georgia, Cambria, "Times New Roman", serif',
  },
  {
    id: "consolas",
    label: "Consolas / Monospace",
    stack: 'Consolas, "Courier New", monospace',
  },
]);

/**
 * Renders the bootstrap shell structure using safe text assignment (no innerHTML for data).
 */
export function renderBootstrapShell(rootEl, state) {
  if (!rootEl) {
    return;
  }
  rootEl.setAttribute("data-theme", state.theme);
  rootEl.setAttribute("data-app", "hyperactivitydisc");
  rootEl.textContent = `HyperActivityDisc · schema v${state.plan.schemaVersion} · tema: ${state.theme} · lokal lagring: ${state.storage.localAutoSaveEnabled ? "på" : "av"}`;
}
