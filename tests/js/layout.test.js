import test from "node:test";
import assert from "node:assert/strict";
import { layout } from "../../src/vyer/layout.js";
test("parallel lanes and clipped intervals preserve original dates",()=>{
  const a = {startDate:"2028-03-30",endDate:"2028-04-02",trackIds:["t"]};
  const data = layout({tracks:[{id:"t"}],activities:[a,{...a}]},
    {year:2028,quarter:1,today:"2028-02-29"});
  assert.equal(data.count,91);
  assert.equal(data.rows,2);
  assert.equal(data.visible[0].clippedDays,2);
  assert.equal(a.endDate,"2028-04-02");
});

test("period boundary separates adjacent labels only on circular projections",()=>{
  const activities = ["2028-01-01","2028-12-31"].map(date=>({
    startDate:date,endDate:date,trackIds:["t"]
  }));
  const plan = {tracks:[{id:"t"}],activities};
  const view = {year:2028,today:"2028-02-29"};
  assert.equal(layout(plan,view).rows,2);
  assert.equal(layout(plan,{...view,mode:"Gantt"}).rows,1);
});
