import { createEmptyPlan, SUPPORTED_SCHEMA_VERSION } from "./schema.js";

// Compatibility entry point for the original bootstrap shell.
export const PLAN_DOMAIN_VERSION = SUPPORTED_SCHEMA_VERSION;
export function createEmptyPlanShell() {
  return createEmptyPlan();
}
