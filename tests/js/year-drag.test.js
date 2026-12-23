import test from "node:test";
import assert from "node:assert/strict";
import { moved, yearShift } from "../../src/vyer/drag.js";
import { getYearPeriod, inclusiveDayCount } from "../../src/plan/dates.js";

const year = n=>{
  const period = getYearPeriod(n);
  return {period,count:inclusiveDayCount(period.startDate,period.endDate)};
};
const leap = year(2028);
test("quick year-line crossings preserve grip and length without a June jump",()=>{
  for (const [startDate,endDate,grip,to,start,end] of [
    ["2028-12-20","2028-12-25",-9,11,"2028-01-09","2028-01-14"],
    ["2028-01-10","2028-01-15",12,-8,"2028-12-21","2028-12-26"],
    ["2028-12-20","2028-12-25",-9,-2,"2028-12-27","2029-01-01"]
  ]) {
    const shift = yearShift(leap,grip/366,leap,to/366);
    const a = moved({startDate,endDate,trackIds:["a"]},"move",shift,"a","b");
    assert.deepEqual([a.startDate,a.endDate,a.trackIds],[start,end,["b"]]);
  }
  assert.equal(yearShift(leap,179/360,leap,-179/360),2);
});
test("year turn retains grip through leap boundary and rejects reversed or out-of-range dates",()=>{
  const a = {startDate:"2028-12-20",endDate:"2028-12-25",trackIds:["a"]};
  assert.equal(moved(a,"move",yearShift(leap,-9/366,year(2029),11/365),"a","a").startDate,"2029-01-09");
  assert.equal(yearShift(leap,-9.000001/366,year(2029),0),9);
  assert.equal(yearShift(leap,1,year(2029),8/365,"end"),8);
  assert.equal(yearShift(leap,0,year(2027),-1/365,"start"),-1);
  assert.equal(moved(a,"end",-6),null);
  assert.throws(()=>moved({...a,endDate:"9999-12-31"},"end",1));
  assert.throws(()=>moved({...a,startDate:"0001-01-01"},"start",-1));
});
