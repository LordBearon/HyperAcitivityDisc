import { validStyle } from "./styles.js";
/**
 * Canonical Plan Schema v2, pre-import validator, serializer, and reference fixture.
 * Pure domain module (ARK-002, TK-002, TK-004, DEP-001, BES-005, BES-009, BES-023, BES-028).
 */

export const SUPPORTED_SCHEMA_VERSION = 2;

export const PRIORITY_VALUES = Object.freeze(["high", "normal", "low", "none"]);
export const THEME_MODE_VALUES = Object.freeze(["dark", "light"]);
export const ACTOR_MODE_VALUES = Object.freeze(["roles", "roles-and-names", "free"]);
export const DEFAULT_ACTOR_SETTINGS = Object.freeze({
  mode: "roles",
  roles: Object.freeze(["Projektledare", "Kommunikation", "Verksamhet", "Teknik", "Ekonomi"]),
});

export function getActorSettings(plan) {
  const raw = plan?.meta?.actorSettings;
  if (!raw || typeof raw !== "object") {
    return { mode: DEFAULT_ACTOR_SETTINGS.mode, roles: [...DEFAULT_ACTOR_SETTINGS.roles] };
  }
  return {
    mode: ACTOR_MODE_VALUES.includes(raw.mode) ? raw.mode : DEFAULT_ACTOR_SETTINGS.mode,
    roles: Array.isArray(raw.roles) ? [...raw.roles] : [...DEFAULT_ACTOR_SETTINGS.roles],
  };
}

import { isValidIsoDate } from "./dates.js";
export { isValidIsoDate };

function isPlainObject(value) {
  return value !== null && typeof value === "object" && !Array.isArray(value);
}

function isNonEmptyString(value) {
  return typeof value === "string" && value.trim().length > 0;
}

/**
 * Creates a valid empty v2 plan payload.
 */
export function createEmptyPlan() {
  return {
    schemaVersion: SUPPORTED_SCHEMA_VERSION,
    meta: { title: "" },
    presentation: {
      themeMode: "dark",
      fontId: "system-sans",
      paletteId: "default",
    },
    tracks: [],
    actors: [],
    activities: [],
    dependencies: [],
  };
}

/**
 * Validates an untrusted candidate plan object in full before replacing any active plan.
 * Returns { ok: true, value } (normalized deep clone) or { ok: false, errors }.
 */
export function validatePlanDocument(input) {
  const errors = [];
  const pushError = (code, path, message) => errors.push({ code, path, message });
  // Unknown keys cannot be dropped by normalization: reject the entire payload.
  const rejectUnknownFields = (obj, path, allowed) => {
    for (const key of Object.keys(obj)) {
      if (!allowed.includes(key)) {
        pushError("UNKNOWN_FIELD", `${path}.${key}`, "Field is not part of this schema version.");
      }
    }
  };

  if (!isPlainObject(input)) {
    pushError("INVALID_ROOT", "$", "Plan payload must be a JSON object.");
    return { ok: false, errors };
  }

  if (input.schemaVersion !== 1 && input.schemaVersion !== SUPPORTED_SCHEMA_VERSION) {
    pushError(
      "UNSUPPORTED_SCHEMA_VERSION",
      "$.schemaVersion",
      `Unsupported schemaVersion; expected 1 or ${SUPPORTED_SCHEMA_VERSION}.`
    );
    return { ok: false, errors };
  }

  rejectUnknownFields(input, "$", ["schemaVersion", "meta", "presentation", "tracks", "actors", "activities", "dependencies"]);

  // Optional meta
  let metaTitle = "";
  let actorSettings;
  if (input.meta !== undefined) {
    if (!isPlainObject(input.meta)) {
      pushError("INVALID_META", "$.meta", "meta must be an object when provided.");
    } else {
      rejectUnknownFields(input.meta, "$.meta", ["title", "actorSettings"]);
      if (input.meta.title !== undefined && typeof input.meta.title !== "string") {
        pushError("INVALID_META_TITLE", "$.meta.title", "meta.title must be a string.");
      } else if (typeof input.meta.title === "string") {
        metaTitle = input.meta.title;
      }
      if (input.meta.actorSettings !== undefined) {
        const raw = input.meta.actorSettings;
        if (!isPlainObject(raw)) {
          pushError("INVALID_ACTOR_SETTINGS", "$.meta.actorSettings", "meta.actorSettings must be an object.");
        } else {
          rejectUnknownFields(raw, "$.meta.actorSettings", ["mode", "roles"]);
          let mode = DEFAULT_ACTOR_SETTINGS.mode;
          if (raw.mode !== undefined) {
            if (!ACTOR_MODE_VALUES.includes(raw.mode)) {
              pushError(
                "INVALID_ACTOR_MODE",
                "$.meta.actorSettings.mode",
                `mode must be one of ${ACTOR_MODE_VALUES.join(", ")}.`
              );
            } else {
              mode = raw.mode;
            }
          }
          let roles = [...DEFAULT_ACTOR_SETTINGS.roles];
          if (raw.roles !== undefined) {
            if (!Array.isArray(raw.roles)) {
              pushError("INVALID_ACTOR_ROLES", "$.meta.actorSettings.roles", "roles must be an array of strings.");
            } else {
              const seenRoles = new Set();
              roles = [];
              raw.roles.forEach((role, index) => {
                if (!isNonEmptyString(role)) {
                  pushError("INVALID_ACTOR_ROLE", `$.meta.actorSettings.roles[${index}]`, "role must be a non-empty string.");
                } else {
                  const trimmed = role.trim();
                  if (seenRoles.has(trimmed)) {
                    pushError("DUPLICATE_ACTOR_ROLE", `$.meta.actorSettings.roles[${index}]`, `Duplicate role '${trimmed}'.`);
                  } else {
                    seenRoles.add(trimmed);
                    roles.push(trimmed);
                  }
                }
              });
            }
          }
          actorSettings = { mode, roles };
        }
      }
    }
  }

  // Optional presentation
  const presentation = {
    themeMode: "dark",
    fontId: "system-sans",
    paletteId: "default",
  };
  if (input.presentation !== undefined) {
    if (!isPlainObject(input.presentation)) {
      pushError("INVALID_PRESENTATION", "$.presentation", "presentation must be an object when provided.");
    } else {
      const fields = ["themeMode", "fontId", "paletteId"];
      if (input.schemaVersion === 2) {
        fields.push("style");
        if (input.presentation.style !== undefined) {
          if (validStyle(input.presentation.style)) presentation.style = structuredClone(input.presentation.style);
          else pushError("INVALID_STYLE", "$.presentation.style", "Invalid style or overrides.");
        }
      }
      rejectUnknownFields(input.presentation, "$.presentation", fields);
      if (input.presentation.themeMode !== undefined) {
        if (!THEME_MODE_VALUES.includes(input.presentation.themeMode)) {
          pushError(
            "INVALID_THEME_MODE",
            "$.presentation.themeMode",
            `themeMode must be one of ${THEME_MODE_VALUES.join(", ")}.`
          );
        } else {
          presentation.themeMode = input.presentation.themeMode;
        }
      }
      if (input.presentation.fontId !== undefined) {
        if (!isNonEmptyString(input.presentation.fontId)) {
          pushError("INVALID_FONT_ID", "$.presentation.fontId", "fontId must be a non-empty string.");
        } else {
          presentation.fontId = input.presentation.fontId;
        }
      }
      if (input.presentation.paletteId !== undefined) {
        if (!isNonEmptyString(input.presentation.paletteId)) {
          pushError("INVALID_PALETTE_ID", "$.presentation.paletteId", "paletteId must be a non-empty string.");
        } else {
          presentation.paletteId = input.presentation.paletteId;
        }
      }
    }
  }

  // Tracks
  const trackIds = new Set();
  const normalizedTracks = [];
  if (!Array.isArray(input.tracks)) {
    pushError("MISSING_TRACKS", "$.tracks", "tracks must be an array.");
  } else {
    input.tracks.forEach((trk, idx) => {
      const p = `$.tracks[${idx}]`;
      if (!isPlainObject(trk)) {
        pushError("INVALID_TRACK", p, "Track entry must be an object.");
        return;
      }
      rejectUnknownFields(trk, p, ["id", "name", "order", "color"]);
      if (!isNonEmptyString(trk.id)) {
        pushError("MISSING_TRACK_ID", `${p}.id`, "Track id must be a non-empty string.");
      } else if (trackIds.has(trk.id)) {
        pushError("DUPLICATE_TRACK_ID", `${p}.id`, `Duplicate track id '${trk.id}'.`);
      } else {
        trackIds.add(trk.id);
      }
      if (!isNonEmptyString(trk.name)) {
        pushError("MISSING_TRACK_NAME", `${p}.name`, "Track name must be a non-empty string.");
      }
      const order = trk.order === undefined ? idx : trk.order;
      if (typeof order !== "number" || !Number.isFinite(order)) {
        pushError("INVALID_TRACK_ORDER", `${p}.order`, "Track order must be a finite number.");
      }
      if (trk.color !== undefined && typeof trk.color !== "string") {
        pushError("INVALID_TRACK_COLOR", `${p}.color`, "Track color must be a string when provided.");
      }
      normalizedTracks.push({
        id: trk.id,
        name: trk.name,
        order,
        ...(trk.color !== undefined ? { color: trk.color } : {}),
      });
    });
  }

  // Actors
  const actorIds = new Set();
  const normalizedActors = [];
  if (!Array.isArray(input.actors)) {
    pushError("MISSING_ACTORS", "$.actors", "actors must be an array.");
  } else {
    input.actors.forEach((act, idx) => {
      const p = `$.actors[${idx}]`;
      if (!isPlainObject(act)) {
        pushError("INVALID_ACTOR", p, "Actor entry must be an object.");
        return;
      }
      rejectUnknownFields(act, p, ["id", "name"]);
      if (!isNonEmptyString(act.id)) {
        pushError("MISSING_ACTOR_ID", `${p}.id`, "Actor id must be a non-empty string.");
      } else if (actorIds.has(act.id)) {
        pushError("DUPLICATE_ACTOR_ID", `${p}.id`, `Duplicate actor id '${act.id}'.`);
      } else {
        actorIds.add(act.id);
      }
      if (!isNonEmptyString(act.name)) {
        pushError("MISSING_ACTOR_NAME", `${p}.name`, "Actor name must be a non-empty string.");
      }
      normalizedActors.push({ id: act.id, name: act.name });
    });
  }

  // Activities
  const activityById = new Map();
  const normalizedActivities = [];
  if (!Array.isArray(input.activities)) {
    pushError("MISSING_ACTIVITIES", "$.activities", "activities must be an array.");
  } else {
    input.activities.forEach((act, idx) => {
      const p = `$.activities[${idx}]`;
      if (!isPlainObject(act)) {
        pushError("INVALID_ACTIVITY", p, "Activity entry must be an object.");
        return;
      }
      rejectUnknownFields(act, p, ["id", "title", "startDate", "endDate", "trackIds", "actorIds", "priority", "parentId", "notes"]);
      if (!isNonEmptyString(act.id)) {
        pushError("MISSING_ACTIVITY_ID", `${p}.id`, "Activity id must be a non-empty string.");
      } else if (activityById.has(act.id)) {
        pushError("DUPLICATE_ACTIVITY_ID", `${p}.id`, `Duplicate activity id '${act.id}'.`);
      } else {
        activityById.set(act.id, act);
      }
      if (!isNonEmptyString(act.title)) {
        pushError("MISSING_ACTIVITY_TITLE", `${p}.title`, "Activity title must be a non-empty string.");
      }
      const startOk = isValidIsoDate(act.startDate);
      const endOk = isValidIsoDate(act.endDate);
      if (!startOk) {
        pushError("INVALID_START_DATE", `${p}.startDate`, "Invalid start calendar date; expected YYYY-MM-DD.");
      }
      if (!endOk) {
        pushError("INVALID_END_DATE", `${p}.endDate`, "Invalid end calendar date; expected YYYY-MM-DD.");
      }
      if (startOk && endOk && act.startDate > act.endDate) {
        pushError(
          "REVERSED_ACTIVITY_DATES",
          p,
          `startDate '${act.startDate}' must be on or before endDate '${act.endDate}'.`
        );
      }

      if (!Array.isArray(act.trackIds) || act.trackIds.length === 0) {
        pushError("MISSING_ACTIVITY_TRACKS", `${p}.trackIds`, "Activity must reference at least one trackId.");
      } else {
        const seenTrack = new Set();
        act.trackIds.forEach((tid, ti) => {
          if (!isNonEmptyString(tid) || !trackIds.has(tid)) {
            pushError("UNKNOWN_TRACK_REF", `${p}.trackIds[${ti}]`, "Track reference must be an existing track ID.");
          } else if (seenTrack.has(tid)) {
            pushError("DUPLICATE_TRACK_REF", `${p}.trackIds[${ti}]`, `Duplicate track reference '${tid}'.`);
          } else {
            seenTrack.add(tid);
          }
        });
      }

      const actActorIds = act.actorIds === undefined ? [] : act.actorIds;
      if (!Array.isArray(actActorIds)) {
        pushError("INVALID_ACTIVITY_ACTORS", `${p}.actorIds`, "actorIds must be an array.");
      } else {
        const seenActor = new Set();
        actActorIds.forEach((aid, ai) => {
          if (!isNonEmptyString(aid) || !actorIds.has(aid)) {
            pushError("UNKNOWN_ACTOR_REF", `${p}.actorIds[${ai}]`, "Actor reference must be an existing actor ID.");
          } else if (seenActor.has(aid)) {
            pushError("DUPLICATE_ACTOR_REF", `${p}.actorIds[${ai}]`, `Duplicate actor reference '${aid}'.`);
          } else {
            seenActor.add(aid);
          }
        });
      }

      if (!PRIORITY_VALUES.includes(act.priority)) {
        pushError(
          "INVALID_PRIORITY",
          `${p}.priority`,
          `priority must be one of ${PRIORITY_VALUES.join(", ")}.`
        );
      }

      const parentId = act.parentId === undefined ? null : act.parentId;
      if (parentId !== null && !isNonEmptyString(parentId)) {
        pushError("INVALID_PARENT_ID", `${p}.parentId`, "parentId must be null or a non-empty string.");
      }

      const notes = act.notes === undefined ? "" : act.notes;
      if (typeof notes !== "string") {
        pushError("INVALID_NOTES", `${p}.notes`, "notes must be a string.");
      }

      normalizedActivities.push({
        id: act.id,
        title: act.title,
        startDate: act.startDate,
        endDate: act.endDate,
        trackIds: Array.isArray(act.trackIds) ? [...act.trackIds] : [],
        actorIds: Array.isArray(actActorIds) ? [...actActorIds] : [],
        priority: act.priority,
        parentId,
        notes: typeof notes === "string" ? notes : "",
      });
    });

    // Second pass: validate parentId references and max hierarchy depth 1 (BES-005 / FK-005)
    input.activities.forEach((act, idx) => {
      // Type errors are already reported during the first pass. Do not coerce invalid IDs.
      if (!isPlainObject(act) || !isNonEmptyString(act.id) || !isNonEmptyString(act.parentId)) return;
      const p = `$.activities[${idx}].parentId`;
      if (act.parentId === act.id) {
        pushError("SELF_PARENT", p, `Activity '${act.id}' cannot be its own parent.`);
        return;
      }
      const parent = activityById.get(act.parentId);
      if (!parent) {
        pushError("UNKNOWN_PARENT_REF", p, `Unknown parentId '${act.parentId}'.`);
        return;
      }
      if (parent.parentId !== undefined && parent.parentId !== null) {
        pushError(
          "HIERARCHY_DEPTH_EXCEEDED",
          p,
          `Activity '${act.id}' exceeds max subactivity depth 1 (parent '${act.parentId}' is already a subactivity).`
        );
      }
    });
  }

  // Dependencies
  const depIds = new Set();
  const normalizedDependencies = [];
  if (!Array.isArray(input.dependencies)) {
    pushError("MISSING_DEPENDENCIES", "$.dependencies", "dependencies must be an array.");
  } else {
    input.dependencies.forEach((dep, idx) => {
      const p = `$.dependencies[${idx}]`;
      if (!isPlainObject(dep)) {
        pushError("INVALID_DEPENDENCY", p, "Dependency entry must be an object.");
        return;
      }
      rejectUnknownFields(dep, p, ["id", "fromId", "toId"]);
      if (!isNonEmptyString(dep.id)) {
        pushError("MISSING_DEPENDENCY_ID", `${p}.id`, "Dependency id must be a non-empty string.");
      } else if (depIds.has(dep.id)) {
        pushError("DUPLICATE_DEPENDENCY_ID", `${p}.id`, `Duplicate dependency id '${dep.id}'.`);
      } else {
        depIds.add(dep.id);
      }
      if (!isNonEmptyString(dep.fromId) || !activityById.has(dep.fromId)) {
        pushError("UNKNOWN_DEPENDENCY_FROM", `${p}.fromId`, "fromId must reference an existing activity.");
      }
      if (!isNonEmptyString(dep.toId) || !activityById.has(dep.toId)) {
        pushError("UNKNOWN_DEPENDENCY_TO", `${p}.toId`, "toId must reference an existing activity.");
      }
      if (isNonEmptyString(dep.fromId) && dep.fromId === dep.toId) {
        pushError("SELF_DEPENDENCY", p, `Dependency cannot connect '${dep.fromId}' to itself.`);
      }
      normalizedDependencies.push({
        id: dep.id,
        fromId: dep.fromId,
        toId: dep.toId,
      });
    });
  }

  if (errors.length > 0) {
    return { ok: false, errors };
  }

  return {
    ok: true,
    value: {
      schemaVersion: SUPPORTED_SCHEMA_VERSION,
      meta: actorSettings ? { title: metaTitle, actorSettings } : { title: metaTitle },
      presentation,
      tracks: normalizedTracks,
      actors: normalizedActors,
      activities: normalizedActivities,
      dependencies: normalizedDependencies,
    },
  };
}

/**
 * Parses JSON text and runs full schema validation before returning a plan.
 */
export function parseAndValidatePlanJson(jsonText) {
  if (typeof jsonText !== "string") {
    return {
      ok: false,
      errors: [{ code: "INVALID_JSON_INPUT", path: "$", message: "JSON input must be a string." }],
    };
  }
  let parsed;
  try {
    parsed = JSON.parse(jsonText);
  } catch (err) {
    return {
      ok: false,
      errors: [{ code: "JSON_PARSE_ERROR", path: "$", message: `Invalid JSON: ${err.message}` }],
    };
  }
  return validatePlanDocument(parsed);
}

/**
 * Deterministically serializes a validated plan to formatted JSON.
 */
export function serializePlan(plan) {
  const result = validatePlanDocument(plan);
  if (!result.ok) {
    throw new Error(`Cannot serialize invalid plan: ${result.errors[0].code} (${result.errors[0].message})`);
  }
  return `${JSON.stringify(result.value, null, 2)}\n`;
}

/**
 * Canonical reference plan fixture (DEP-001) exercising tracks, actors, intentional overlap,
 * handoff between tracks, pause within track, all 4 priority values, 1-level subactivity,
 * leap day, and plain-text special characters (" ' & < >).
 */
export function createReferencePlanFixture() {
  return {
    schemaVersion: SUPPORTED_SCHEMA_VERSION,
    meta: { title: 'Referensplan "Q1–Q2" & <översikt>' },
    presentation: {
      themeMode: "dark",
      fontId: "system-sans",
      paletteId: "default",
    },
    tracks: [
      { id: "trk-1", name: "Grupp 1", order: 0 },
      { id: "trk-2", name: "Grupp 2", order: 1 },
    ],
    actors: [
      { id: "act-x", name: "Aktör X" },
      { id: "act-y", name: "Aktör Y" },
      { id: "act-z", name: "Aktör Z" },
    ],
    activities: [
      {
        id: "act-a",
        title: 'Förberedelse "A" & <test>',
        startDate: "2026-05-01",
        endDate: "2026-05-10",
        trackIds: ["trk-1"],
        actorIds: ["act-x", "act-y"],
        priority: "high",
        parentId: null,
        notes: "",
      },
      {
        id: "act-b",
        title: "Parallellt arbete B",
        startDate: "2026-05-05",
        endDate: "2026-05-15",
        trackIds: ["trk-1"],
        actorIds: ["act-x", "act-z"],
        priority: "normal",
        parentId: null,
        notes: "",
      },
      {
        id: "act-c",
        title: "Överlämning C",
        startDate: "2026-05-14",
        endDate: "2026-05-20",
        trackIds: ["trk-2"],
        actorIds: ["act-z"],
        priority: "low",
        parentId: null,
        notes: "",
      },
      {
        id: "act-d",
        title: "Fortsättning efter paus D",
        startDate: "2026-06-01",
        endDate: "2026-06-12",
        trackIds: ["trk-1"],
        actorIds: ["act-y"],
        priority: "none",
        parentId: null,
        notes: "",
      },
      {
        id: "act-a-sub1",
        title: "Delaktivitet under A",
        startDate: "2026-05-02",
        endDate: "2026-05-04",
        trackIds: ["trk-1"],
        actorIds: ["act-x"],
        priority: "none",
        parentId: "act-a",
        notes: "",
      },
      {
        id: "act-shared",
        title: "Gemensam aktivitet över två spår",
        startDate: "2028-02-29",
        endDate: "2028-02-29",
        trackIds: ["trk-1", "trk-2"],
        actorIds: ["act-x", "act-z"],
        priority: "normal",
        parentId: null,
        notes: "",
      },
    ],
    dependencies: [
      { id: "dep-overlap", fromId: "act-a", toId: "act-b" },
      { id: "dep-handoff", fromId: "act-a", toId: "act-c" },
      { id: "dep-pause", fromId: "act-a", toId: "act-d" },
    ],
  };
}
