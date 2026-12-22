/**
 * Pure domain module for HyperActivityDisc (ARK-001, ARK-002).
 * Must remain free of DOM, browser storage, and network dependencies.
 */

export const PLAN_DOMAIN_VERSION = 1;

/**
 * Creates a minimal empty plan shell before the full v1 schema is established in T-002.
 */
export function createEmptyPlanShell() {
  return {
    schemaVersion: PLAN_DOMAIN_VERSION,
    tracks: [],
    activities: [],
    dependencies: [],
  };
}
