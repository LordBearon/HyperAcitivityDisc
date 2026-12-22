import test from "node:test";
import assert from "node:assert/strict";

import {
  addDays,
  parseIsoDate,
  formatIsoDate,
  isValidIsoDate,
  toEpochDay,
  fromEpochDay,
  inclusiveDayCount,
  getLocalTodayIso,
  isDateInPeriod,
  getMonthPeriod,
  getQuarterPeriod,
  getYearPeriod,
  get24MonthPeriod,
  clipIntervalToPeriod,
  hasDependencyDateWarning,
  findActorConcurrencyWarnings,
} from "../../../src/plan/dates.js";

test("single-day leap day 2028-02-29 stays visible (1 inclusive day) without shifting (TF-070)", () => {
  const leapDay = { startDate: "2028-02-29", endDate: "2028-02-29" };
  assert.equal(inclusiveDayCount(leapDay.startDate, leapDay.endDate), 1);
  assert.equal(addDays("2028-02-28", 1), "2028-02-29");
  assert.equal(addDays("2028-02-29", 1), "2028-03-01");

  const feb2028 = getMonthPeriod(2028, 2);
  assert.deepEqual(feb2028, { startDate: "2028-02-01", endDate: "2028-02-29" });

  const clipped = clipIntervalToPeriod(leapDay, feb2028);
  assert.deepEqual(clipped, {
    clippedStart: "2028-02-29",
    clippedEnd: "2028-02-29",
    clippedDays: 1,
    clippedBefore: false,
    clippedAfter: false,
    originalStart: "2028-02-29",
    originalEnd: "2028-02-29",
  });
});

test("quarter and year clipping preserves original dates without mutation (TF-026, TF-030, BES-025)", () => {
  const crossQuarter = Object.freeze({ startDate: "2026-03-30", endDate: "2026-04-02" });
  const q1 = clipIntervalToPeriod(crossQuarter, getQuarterPeriod(2026, 1));
  const q2 = clipIntervalToPeriod(crossQuarter, getQuarterPeriod(2026, 2));
  const q3 = clipIntervalToPeriod(crossQuarter, getQuarterPeriod(2026, 3));
  const q4 = clipIntervalToPeriod(crossQuarter, getQuarterPeriod(2026, 4));

  assert.equal(q1.clippedStart, "2026-03-30");
  assert.equal(q1.clippedEnd, "2026-03-31");
  assert.equal(q1.clippedAfter, true);
  assert.equal(q1.clippedBefore, false);
  assert.equal(q1.originalEnd, "2026-04-02");

  assert.equal(q2.clippedStart, "2026-04-01");
  assert.equal(q2.clippedEnd, "2026-04-02");
  assert.equal(q2.clippedBefore, true);
  assert.equal(q2.clippedAfter, false);
  assert.equal(q2.originalStart, "2026-03-30");

  assert.equal(q3, null);
  assert.equal(q4, null);

  // Cross-year interval (20 Dec - 10 Jan) in separate years and in 24-month continuous Gantt (TF-030, TF-042)
  const crossYear = Object.freeze({ startDate: "2026-12-20", endDate: "2027-01-10" });
  const y2026 = clipIntervalToPeriod(crossYear, getYearPeriod(2026));
  const y2027 = clipIntervalToPeriod(crossYear, getYearPeriod(2027));
  const g24 = clipIntervalToPeriod(crossYear, get24MonthPeriod(2026, 1));

  assert.equal(y2026.clippedStart, "2026-12-20");
  assert.equal(y2026.clippedEnd, "2026-12-31");
  assert.equal(y2026.clippedAfter, true);

  assert.equal(y2027.clippedStart, "2027-01-01");
  assert.equal(y2027.clippedEnd, "2027-01-10");
  assert.equal(y2027.clippedBefore, true);

  assert.equal(g24.clippedStart, "2026-12-20");
  assert.equal(g24.clippedEnd, "2027-01-10");
  assert.equal(g24.clippedBefore, false);
  assert.equal(g24.clippedAfter, false);
});

test("injectable local clock updates today across midnight rollover and checks period membership (TF-026, TF-070)", () => {
  let current = new Date(2026, 4, 7, 23, 59, 59); // 2026-05-07 local
  const clock = () => current;

  const day1 = getLocalTodayIso(clock);
  assert.equal(day1, "2026-05-07");
  assert.equal(isDateInPeriod(day1, getQuarterPeriod(2026, 2)), true);
  assert.equal(isDateInPeriod(day1, getQuarterPeriod(2026, 1)), false);

  // Advance past midnight
  current = new Date(2026, 4, 8, 0, 0, 1); // 2026-05-08 local
  assert.equal(getLocalTodayIso(clock), "2026-05-08");
});

test("dependency date warning follows BES-021 exact boundary (TF-032)", () => {
  const predA = { id: "a", startDate: "2026-05-01", endDate: "2026-05-10" };

  // Earlier start (9 May) -> warning
  assert.equal(hasDependencyDateWarning(predA, { id: "b", startDate: "2026-05-09", endDate: "2026-05-15" }), true);
  // Completely reversed (April) -> warning
  assert.equal(hasDependencyDateWarning(predA, { id: "b", startDate: "2026-04-01", endDate: "2026-04-10" }), true);
  // Same-day handoff (10 May) -> NO dependency date warning
  assert.equal(hasDependencyDateWarning(predA, { id: "b", startDate: "2026-05-10", endDate: "2026-05-15" }), false);
  // Next day (11 May) -> NO dependency date warning
  assert.equal(hasDependencyDateWarning(predA, { id: "b", startDate: "2026-05-11", endDate: "2026-05-15" }), false);
});

test("actor concurrency warning is separate from dependency warning and fires on same-day handoff (BES-026, TF-039)", () => {
  const actA = { id: "a", startDate: "2026-05-01", endDate: "2026-05-10", actorIds: ["act-x"] };
  const actBSameDay = { id: "b", startDate: "2026-05-10", endDate: "2026-05-15", actorIds: ["act-x"] };
  const actBNextDay = { id: "c", startDate: "2026-05-11", endDate: "2026-05-15", actorIds: ["act-x"] };
  const actOtherActor = { id: "d", startDate: "2026-05-05", endDate: "2026-05-12", actorIds: ["act-y"] };

  // Same-day handoff (10 May): NO dependency warning, YES actor warning (1 overlapping day: 10 May)
  assert.equal(hasDependencyDateWarning(actA, actBSameDay), false);
  const wSameDay = findActorConcurrencyWarnings([actA, actBSameDay]);
  assert.equal(wSameDay.length, 1);
  assert.deepEqual(wSameDay[0], {
    activityAId: "a",
    activityBId: "b",
    sharedActorIds: ["act-x"],
    overlapStart: "2026-05-10",
    overlapEnd: "2026-05-10",
    overlapDays: 1,
  });

  // Next day (11 May): NO actor warning
  assert.equal(findActorConcurrencyWarnings([actA, actBNextDay]).length, 0);

  // Different actors overlapping in time: NO actor warning
  assert.equal(findActorConcurrencyWarnings([actA, actOtherActor]).length, 0);
});


test("four-digit Gregorian dates roundtrip including years 0001..0099", () => {
  for (const iso of ["0001-01-01", "0004-02-29", "0099-12-31", "0100-01-01", "9999-12-31"]) {
    assert.equal(isValidIsoDate(iso), true);
    assert.equal(formatIsoDate(parseIsoDate(iso)), iso);
    assert.equal(fromEpochDay(toEpochDay(iso)), iso);
  }
  assert.equal(addDays("0099-12-31", 1), "0100-01-01");
  assert.equal(getMonthPeriod(4, 2).endDate, "0004-02-29");
  assert.equal(getMonthPeriod(99, 2).endDate, "0099-02-28");
  assert.equal(get24MonthPeriod(9998).endDate, "9999-12-31");
});

test("date operations reject invalid types, non-existent dates, and year overflow", () => {
  for (const value of ["0000-01-01", "0100-02-29", "2026-04-31", "2026-01-01\n", "10000-01-01", { toString: null }]) {
    assert.equal(isValidIsoDate(value), false);
    assert.throws(() => parseIsoDate(value), { name: "Error" });
  }
  assert.throws(() => formatIsoDate({ year: 2026, month: 4, day: 31 }), /Gregorian/);
  assert.throws(() => addDays("0001-01-01", -1), /year/);
  assert.throws(() => addDays("9999-12-31", 1), /year/);
  assert.throws(() => addDays("2026-01-01", "1"), /delta/);
  assert.throws(() => fromEpochDay(1.5), /epoch day/);
  assert.throws(() => getMonthPeriod(0, 2), /year/);
  assert.throws(() => getMonthPeriod("2026", 2), /year/);
  assert.throws(() => getMonthPeriod(2026, { toString: null }), { name: "Error" });
  assert.throws(() => getQuarterPeriod(2026, 5), /quarter/);
  assert.throws(() => getYearPeriod(10000), /year/);
  assert.throws(() => get24MonthPeriod(9999, 1), /year/);
});
