# Plan Schema v2 (`DEP-001`, `ARK-002`, `TK-002`, `TK-004`)

This document defines the canonical in-memory and JSON file contract (`schemaVersion: 2`) shared across all HyperActivityDisc views (annual wheel, Gantt, activity table), JSON save/load, optional local copy, and exports (SVG, PowerPoint).

## Top-level structure

```json
{
  "schemaVersion": 2,
  "meta": { "title": "Plan name" },
  "presentation": {
    "themeMode": "dark",
    "fontId": "system-sans",
    "paletteId": "default"
  },
  "tracks": [{ "id": "trk-1", "name": "Grupp 1", "order": 0 }],
  "actors": [{ "id": "act-x", "name": "Aktör X" }],
  "activities": [
    {
      "id": "a-1",
      "title": "Aktivitet A",
      "startDate": "2026-05-01",
      "endDate": "2026-05-10",
      "trackIds": ["trk-1"],
      "actorIds": ["act-x"],
      "priority": "high",
      "parentId": null,
      "notes": ""
    },
    {
      "id": "a-2",
      "title": "Aktivitet B",
      "startDate": "2026-05-10",
      "endDate": "2026-05-15",
      "trackIds": ["trk-1"],
      "actorIds": ["act-x"],
      "priority": "none",
      "parentId": null,
      "notes": ""
    }
  ],
  "dependencies": [
    { "id": "dep-1", "fromId": "a-1", "toId": "a-2" }
  ]
}
```

## Binding invariants

1. **Versioning (`ARK-002`, `TK-004`, `RISK-001`):** `schemaVersion` is written as `2`. Reading v1 preserves theme, font and palette with the original HAD appearance. Only v2 accepts optional `presentation.style`, containing a base ID and a flat overrides object, e.g. `{"base":"swiss","overrides":{"radius":8}}`. Allowed keys, IDs, ranges and six-digit hex colors are defined by `validStyle` in `src/plan/styles.js`. V1 readers reject v2 before replacement. Any unknown or newer version (e.g., `3`) is rejected in full with zero partial import.
2. **Stable IDs (`TK-002`):** `tracks`, `actors`, `activities`, and `dependencies` each have unique non-empty string `id` values. Display names and view positions are never keys.
3. **Calendar dates (`ARK-003`, `TK-003`):** `startDate` and `endDate` are inclusive `YYYY-MM-DD` Gregorian calendar dates in the year range `0001`–`9999`, without time-of-day or timezone offset. Invalid dates (e.g. `2026-04-31`, `2027-02-29`) and `startDate > endDate` are rejected.
4. **Tracks and shared activities (`FK-004`, `FK-018`, `BES-015`):** `trackIds` is a non-empty array of unique existing track IDs. Overlapping activities within the same track are allowed (`BES-008`).
5. **Actors (`FK-004`, `BES-007`):** `actorIds` is an array of unique existing actor IDs with no mandatory role selection.
6. **Priorities (`FK-007`, `BES-009`):** `priority` must be one of `"high"`, `"normal"`, `"low"`, or `"none"` (`Ej angiven`). `"none"` is strictly distinct from `"normal"`.
7. **Single-level subactivities (`FK-005`, `BES-005`):** `parentId` is `null` or an existing activity ID whose own `parentId` is `null` (max depth 1; self-parenting is rejected).
8. **Directed dependencies (`FK-006`, `FK-019`, `FK-023`):** `fromId` and `toId` reference distinct existing activities. Overlapping or reversed dates are **valid** in the schema and surfaced only as advisory warnings (`BES-004`, `BES-021`).
9. **Plain-text safety (`TK-008`, `RISK-006`):** String fields (`title`, `name`, `notes`, `meta.title`) are stored and round-tripped verbatim as plain text without HTML/script interpretation.
10. **Forward evolution (`DEP-001`):** Optional fields have deterministic v1 defaults (`meta`, `presentation`, `notes`, `actorIds`, `parentId`, `order`); omitted `color` remains absent. Unknown fields anywhere in either version are rejected in full with `UNKNOWN_FIELD` (or `INVALID_STYLE` within the style object) rather than silently discarded. Adding fields or changing their meaning requires a new `schemaVersion` and an explicit compatibility policy.
