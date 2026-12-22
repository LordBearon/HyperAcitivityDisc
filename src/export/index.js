/**
 * Export module entry point for HyperActivityDisc (ARK-001, ARK-005, BES-024).
 * All export pipelines run 100% locally without network access.
 */

export const EXPORT_FORMATS = Object.freeze(["svg", "pptx"]);

export function getExportCapabilities() {
  return {
    offlineOnly: true,
    formats: [...EXPORT_FORMATS],
  };
}
