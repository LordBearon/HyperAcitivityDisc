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

test("actor projection keeps a shared identity, original order and parallel work",()=>{
  const a = {id:"1",startDate:"2028-01-01",endDate:"2028-01-20",actorIds:["x","y"],trackIds:["t"]};
  const actors = ["x","z","y"].map(id=>({id}));
  const plan = {actors,activities:[a,{...a,id:"2",actorIds:["x"]}]};
  const view = {byActor:true,year:2028,today:"2028-01-10"};
  const separate = layout(plan,view);
  assert.equal(separate.tracks[1].items.length,0);
  assert.equal(separate.tracks[2].items[0].a,a);
  const joined = layout({...plan,actors:[actors[0],actors[2]]},view);
  assert.equal(joined.tracks[0].items[0].row,1);
  assert.equal(joined.tracks[1].items[0].row,2);
  assert.equal(joined.tracks[0].items[1].row,0);
});

test("Gantt preserves inclusive intervals and one today across the year boundary",()=>{
  const plan = {tracks:[],activities:[{startDate:"2027-12-20",endDate:"2028-01-10"},
    {startDate:"2028-03-30",endDate:"2028-04-02"}]};
  const view = {mode:"Gantt",year:2027,span:"24",today:"2028-01-05"};
  const both = layout(plan,view);
  assert.equal(both.ticks.length,24);
  assert.equal(both.visible[0].clippedDays,22);
  assert.equal(both.today,369/731);
  for (const [span,n] of [["month",3],["month",4],["quarter",1],["quarter",2]]) {
    const d = layout(plan,{...view,year:2028,span,ganttMonth:n,ganttQuarter:n,today:"2028-05-07"});
    assert.equal(d.visible.at(-1).clippedDays,2);
    assert.equal(d.today>=0 && d.today<1,span==="quarter" && n===2);
  }
  assert.equal(layout(plan,{...view,year:9999}).period.endDate,"9999-12-31");
});
