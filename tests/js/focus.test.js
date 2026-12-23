import test from "node:test";
import assert from "node:assert/strict";
import { activityMatches } from "../../src/vyer/focus.js";

test("Filter kombineras utan att ändra identitet, ordning eller plan",()=>{
  const base = {title:"Årsplan",trackIds:["a","b"],actorIds:["x","y"],priority:"high"};
  const activities = [{...base,id:"1",priority:"normal"},{...base,id:"2",parentId:"1"},
    {...base,id:"3",actorIds:["x"]},{...base,id:"4",trackIds:["a"]},{...base,id:"5",title:"Möte"}];
  const original = structuredClone(activities);
  const filters = {query:" års ",track:"b",actor:"y",priority:"high"};
  const matches = activityMatches(activities,filters);
  assert.equal(matches.length,1);
  assert.equal(matches[0],activities[1]);
  assert.deepEqual(activityMatches(activities,{...filters,priority:"low"}),[]);
  assert.equal(activityMatches(activities,{query:" "}),null);
  assert.deepEqual(activities,original);
});
