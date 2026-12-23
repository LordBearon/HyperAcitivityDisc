import test from "node:test";
import assert from "node:assert/strict";
import { isoWeeks, getYearPeriod, getMonthPeriod, inclusiveDayCount } from "../../src/plan/dates.js";

test("ISO-veckår och klippta måndagsveckor över nyår",()=>{
  assert.deepEqual(isoWeeks({startDate:"2020-12-27",endDate:"2021-01-05"}),[
    {key:"2020-W52",number:52,startDate:"2020-12-27",endDate:"2020-12-27"},
    {key:"2020-W53",number:53,startDate:"2020-12-28",endDate:"2021-01-03"},
    {key:"2021-W01",number:1,startDate:"2021-01-04",endDate:"2021-01-05"}
  ]);
  assert.equal(isoWeeks(getYearPeriod(2024)).at(-1).key,"2025-W01");
  assert.equal(isoWeeks(getYearPeriod(2026)).at(-1).key,"2026-W53");
});

test("Skottdag, datumgränser och inga tappade eller dubblerade veckor",()=>{
  const feb = isoWeeks(getMonthPeriod(2024,2));
  assert.deepEqual(feb.at(-1),{key:"2024-W09",number:9,startDate:"2024-02-26",endDate:"2024-02-29"});
  for (const year of [1,99,1969,2000,2020,2021,9999]) {
    const period = getYearPeriod(year);
    const weeks = isoWeeks(period);
    assert.equal(weeks[0].startDate,period.startDate);
    assert.equal(weeks.at(-1).endDate,period.endDate);
    assert.equal(new Set(weeks.map(w=>w.key)).size,weeks.length);
    assert.equal(weeks.reduce((n,w)=>n+inclusiveDayCount(w.startDate,w.endDate),0),
      inclusiveDayCount(period.startDate,period.endDate));
  }
});
