import test from "node:test";
import assert from "node:assert/strict";
import { layout } from "../../src/vyer/layout.js";
import { editPlan } from "../../src/plan/editor.js";
import { createEmptyPlan, serializePlan } from "../../src/plan/schema.js";
import { replacement } from "../../src/lagring/index.js";
import { hasDependencyDateWarning } from "../../src/plan/dates.js";

const view = {today:"2028-05-07",year:2028};
const track = {id:"t",name:"Planering",order:0};
function activity(id,startDate,endDate) {
  return {id,title:"Test <"+id+">",startDate,endDate,actorIds:["X",id],trackIds:["t"],priority:"none"};
}

test("TF-026/030/070: quarter, year, leap day and today use local calendar days",()=>{
  const plan = {tracks:[track],activities:[activity("A","2028-03-30","2028-04-02")]};
  for (const [quarter,days] of [[0,4],[1,2],[2,2],[3,0],[4,0]]) {
    const data = layout(plan,{...view,quarter});
    assert.equal(data.visible[0]?.clippedDays || 0,days);
    assert.equal(data.today>=0 && data.today<1,quarter===0 || quarter===2);
  }
  plan.activities = [activity("A","2028-12-20","2029-01-10"),activity("B","2028-02-29","2028-02-29")];
  for (const [year,days] of [[2028,[12,1]],[2029,[10]],[2030,[]],[2028,[12,1]]]) {
    const data = layout(plan,{...view,year,mode:"Gantt"});
    assert.deepEqual(data.visible.map(x=>x.clippedDays),days);
    assert.equal(data.today>=0 && data.today<1,year===2028);
  }
});

test("TF-027/031/032/033/080/082: actor identity survives reorder, priority and JSON",()=>{
  const a = activity("Y","2028-05-01","2028-05-10");
  const b = activity("Z","2028-05-05","2028-05-15");
  const plan = {...createEmptyPlan(),tracks:[track],actors:["X","Y","Z"].map(id=>({id,name:id})),
    activities:[b,a],dependencies:[{id:"d",fromId:"Y",toId:"Z"}]};
  for (const priority of ["normal","low","high","none"]) {
    const draft = editPlan(plan,p=>{ p.activities[1].priority=priority; });
    const copy = replacement(serializePlan(draft),false);
    assert.equal(copy.activities[1].priority,priority);
    assert.equal(copy.activities[0].priority,"none");
    assert.deepEqual(copy.dependencies,plan.dependencies);
    for (const mode of ["Årshjul","Gantt"]) {
      const data = layout(copy,{...view,mode});
      assert.equal(data.rows,2);
      assert.deepEqual(data.tracks[0].items.map(x=>x.a.actorIds),[["X","Y"],["X","Z"]]);
    }
  }
  for (const day of ["09","10","11"]) {
    assert.equal(hasDependencyDateWarning(a,{...b,startDate:"2028-05-"+day}),day==="09");
  }
  assert.equal(hasDependencyDateWarning(a,{...b,startDate:"2028-04-01",endDate:"2028-04-20"}),true);
});

test("TF-025/080: same-title activities keep unique IDs and isolated actor edits across JSON roundtrip",()=>{
  const first = {...activity("A","2028-05-01","2028-05-05"),title:"Möte",actorIds:["X"]};
  const second = {...activity("B","2028-05-01","2028-05-05"),title:"Möte",actorIds:["Y"]};
  const plan = {...createEmptyPlan(),tracks:[track],actors:["X","Y","Z"].map(id=>({id,name:id})),
    activities:[first,second],dependencies:[{id:"d",fromId:"A",toId:"B"}]};
  const roundtripped = replacement(serializePlan(plan),false);
  const edited = editPlan(roundtripped,p=>{ p.activities[0].actorIds = ["Z"]; });
  const reloaded = replacement(serializePlan(edited),false);
  assert.deepEqual(reloaded.activities.map(x=>x.id),["A","B"]);
  assert.deepEqual(reloaded.activities.map(x=>x.title),["Möte","Möte"]);
  assert.deepEqual(reloaded.activities.map(x=>x.actorIds),[["Z"],["Y"]]);
  assert.deepEqual(reloaded.dependencies,plan.dependencies);
});
