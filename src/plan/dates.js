/**
 * Pure calendar-day rules, period clipping, injectable local clock, and advisory
 * dependency/actor warning evaluators (ARK-003, TK-003, BES-021, BES-025, BES-026).
 * Zero DOM, storage, or network dependencies.
 */

const ISO_DATE_RE = /^(\d{4})-(\d{2})-(\d{2})$/;
const MS_PER_DAY = 86400000;

// Four-digit Gregorian years are the shared Plan Schema v1 date domain.
function assertYear(year) {
  if (!Number.isInteger(year) || year < 1 || year > 9999) {
    throw new Error("Invalid year: expected integer 1..9999.");
  }
}

// Unlike Date.UTC(), setUTCFullYear does not reinterpret years 0..99 as 1900..1999.
function utcDate(year, month, day) {
  const dt = new Date(0);
  dt.setUTCFullYear(year, month - 1, day);
  return dt;
}

function assertCalendarDate(year, month, day) {
  assertYear(year);
  if (!Number.isInteger(month) || month < 1 || month > 12 ||
      !Number.isInteger(day) || day < 1 || day > 31) {
    throw new Error("Invalid calendar date: expected integer month and day.");
  }
  const dt = utcDate(year, month, day);
  if (dt.getUTCFullYear() !== year || dt.getUTCMonth() !== month - 1 || dt.getUTCDate() !== day) {
    throw new Error("Non-existent Gregorian calendar date.");
  }
}

function pad2(n) {
  return String(n).padStart(2, "0");
}

function pad4(n) {
  return String(n).padStart(4, "0");
}

/**
 * Parses and strictly validates an ISO calendar date string (YYYY-MM-DD).
 */
export function parseIsoDate(iso) {
  if (typeof iso !== "string") {
    throw new Error("Invalid ISO date: expected YYYY-MM-DD string.");
  }
  const match = iso.length === 10 && ISO_DATE_RE.exec(iso);
  if (!match) {
    throw new Error("Invalid ISO date: expected YYYY-MM-DD format.");
  }
  const year = Number(match[1]);
  const month = Number(match[2]);
  const day = Number(match[3]);
  assertCalendarDate(year, month, day);
  return { year, month, day };
}

export function isValidIsoDate(iso) {
  try {
    parseIsoDate(iso);
    return true;
  } catch {
    return false;
  }
}

export function formatIsoDate({ year, month, day }) {
  assertCalendarDate(year, month, day);
  return `${pad4(year)}-${pad2(month)}-${pad2(day)}`;
}

/**
 * Converts a YYYY-MM-DD calendar date to a DST-immune integer UTC epoch day.
 */
export function toEpochDay(iso) {
  const { year, month, day } = parseIsoDate(iso);
  return utcDate(year, month, day).getTime() / MS_PER_DAY;
}

export function fromEpochDay(epochDay) {
  if (!Number.isSafeInteger(epochDay)) {
    throw new Error("Invalid epoch day: expected safe integer.");
  }
  const dt = new Date(epochDay * MS_PER_DAY);
  return formatIsoDate({
    year: dt.getUTCFullYear(),
    month: dt.getUTCMonth() + 1,
    day: dt.getUTCDate(),
  });
}

// ISO weeks start on Monday. Their Thursday determines the week-year.
export function isoWeeks({startDate, endDate}) {
  const first = toEpochDay(startDate);
  const last = toEpochDay(endDate);
  const monday = first - ((first + 3) % 7 + 7) % 7;
  const weeks = [];
  for (let day = monday; day <= last; day += 7) {
    const thursday = day + 3;
    const year = fromEpochDay(thursday).slice(0, 4);
    const number = 1 + Math.floor((thursday - toEpochDay(year + "-01-01")) / 7);
    weeks.push({key:year + "-W" + pad2(number), number,
      startDate:fromEpochDay(Math.max(first, day)), endDate:fromEpochDay(Math.min(last, day + 6))});
  }
  return weeks;
}

export function addDays(iso, deltaDays) {
  if (!Number.isSafeInteger(deltaDays)) {
    throw new Error("Invalid delta: expected safe integer days.");
  }
  return fromEpochDay(toEpochDay(iso) + deltaDays);
}

/**
 * Inclusive calendar-day length (a single-day activity has length 1 per ARK-003).
 */
export function inclusiveDayCount(startDate, endDate) {
  const start = toEpochDay(startDate);
  const end = toEpochDay(endDate);
  if (start > end) {
    throw new Error(`startDate '${startDate}' must be on or before endDate '${endDate}'.`);
  }
  return end - start + 1;
}

/**
 * Returns today's local calendar date (YYYY-MM-DD) using an explicit injectable clock
 * for deterministic tests across midnight rollover and sleep/resume (TK-003, TF-070).
 */
export function getLocalTodayIso(clock = () => new Date()) {
  const now = clock();
  if (!(now instanceof Date) || Number.isNaN(now.getTime())) {
    throw new Error("Clock must return a valid Date instance.");
  }
  return formatIsoDate({
    year: now.getFullYear(),
    month: now.getMonth() + 1,
    day: now.getDate(),
  });
}

export function isDateInPeriod(isoDate, period) {
  const day = toEpochDay(isoDate);
  return day >= toEpochDay(period.startDate) && day <= toEpochDay(period.endDate);
}

export function getMonthPeriod(year, month) {
  assertYear(year);
  if (!Number.isInteger(month) || month < 1 || month > 12) {
    throw new Error("Invalid month: expected integer 1..12.");
  }
  const lastDay = utcDate(year, month + 1, 0).getUTCDate();
  return {
    startDate: formatIsoDate({ year, month, day: 1 }),
    endDate: formatIsoDate({ year, month, day: lastDay }),
  };
}

export function getQuarterPeriod(year, quarter) {
  if (!Number.isInteger(quarter) || quarter < 1 || quarter > 4) {
    throw new Error("Invalid quarter: expected integer 1..4.");
  }
  const startMonth = (quarter - 1) * 3 + 1;
  const endMonth = startMonth + 2;
  return {
    startDate: getMonthPeriod(year, startMonth).startDate,
    endDate: getMonthPeriod(year, endMonth).endDate,
  };
}

export function getYearPeriod(year) {
  return {
    startDate: formatIsoDate({ year, month: 1, day: 1 }),
    endDate: formatIsoDate({ year, month: 12, day: 31 }),
  };
}

export function get24MonthPeriod(startYear, startMonth = 1) {
  const start = getMonthPeriod(startYear, startMonth).startDate;
  const totalMonths = startYear * 12 + (startMonth - 1) + 23;
  const endYear = Math.floor(totalMonths / 12);
  const endMonth = (totalMonths % 12) + 1;
  const end = getMonthPeriod(endYear, endMonth).endDate;
  return { startDate: start, endDate: end };
}

/**
 * Clips an inclusive activity interval to a display period without mutating the source interval
 * (FK-022, BES-025). Returns null if the interval does not intersect the period.
 */
export function clipIntervalToPeriod(interval, period) {
  const aStart = toEpochDay(interval.startDate);
  const aEnd = toEpochDay(interval.endDate);
  if (aStart > aEnd) {
    throw new Error(`Invalid interval: startDate '${interval.startDate}' > endDate '${interval.endDate}'.`);
  }
  const pStart = toEpochDay(period.startDate);
  const pEnd = toEpochDay(period.endDate);
  if (pStart > pEnd) {
    throw new Error(`Invalid period: startDate '${period.startDate}' > endDate '${period.endDate}'.`);
  }

  if (aEnd < pStart || aStart > pEnd) {
    return null;
  }

  const clippedStartDay = Math.max(aStart, pStart);
  const clippedEndDay = Math.min(aEnd, pEnd);

  return {
    clippedStart: fromEpochDay(clippedStartDay),
    clippedEnd: fromEpochDay(clippedEndDay),
    clippedDays: clippedEndDay - clippedStartDay + 1,
    clippedBefore: aStart < pStart,
    clippedAfter: aEnd > pEnd,
    originalStart: interval.startDate,
    originalEnd: interval.endDate,
  };
}

/**
 * Computes inclusive calendar-day overlap between two intervals, or null if disjoint.
 */
export function getDateOverlap(a, b) {
  const startDay = Math.max(toEpochDay(a.startDate), toEpochDay(b.startDate));
  const endDay = Math.min(toEpochDay(a.endDate), toEpochDay(b.endDate));
  if (startDay > endDay) {
    return null;
  }
  return {
    startDate: fromEpochDay(startDay),
    endDate: fromEpochDay(endDay),
    days: endDay - startDay + 1,
  };
}

/**
 * Advisory dependency date warning (FK-006, BES-021, DEP-002, TF-032).
 * Same-day handoff (successor.startDate === predecessor.endDate) is ACCEPTED (no warning).
 * Earlier start (successor.startDate < predecessor.endDate) triggers an advisory warning.
 */
export function hasDependencyDateWarning(predecessor, successor) {
  return toEpochDay(successor.startDate) < toEpochDay(predecessor.endDate);
}

/**
 * Advisory actor concurrency warnings (FK-013, BES-026, TF-039).
 * Triggers on every shared inclusive calendar day (including same-day handoff) for any shared actor,
 * completely independent of dependencies and tracks.
 */
export function findActorConcurrencyWarnings(activities) {
  const warnings = [];
  for (let i = 0; i < activities.length; i += 1) {
    const a = activities[i];
    const actorsA = new Set(a.actorIds || []);
    if (actorsA.size === 0) continue;

    for (let j = i + 1; j < activities.length; j += 1) {
      const b = activities[j];
      const sharedActors = (b.actorIds || []).filter((aid) => actorsA.has(aid));
      if (sharedActors.length === 0) continue;

      const overlap = getDateOverlap(a, b);
      if (!overlap) continue;

      warnings.push({
        activityAId: a.id,
        activityBId: b.id,
        sharedActorIds: sharedActors,
        overlapStart: overlap.startDate,
        overlapEnd: overlap.endDate,
        overlapDays: overlap.days,
      });
    }
  }
  return warnings;
}
