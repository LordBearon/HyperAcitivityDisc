import test from "node:test";
import assert from "node:assert/strict";
import { focusIds } from "../../src/vyer/focus.js";

const plan = {
  activities:[["x"],["x","y"],["y"],[],["z"],[]].map((actorIds,id)=>({id:String(id),actorIds})),
  dependencies:[[0,1],[1,2],[2,3],[3,2],[3,4],[1,5]].map(([a,b])=>({fromId:String(a),toId:String(b)}))
};
test("connected focus follows ancestors and successors through cycles without sibling branches",()=>{
  assert.deepEqual(focusIds(plan,"2","connected"),new Set(["0","1","2","3","4"]));
});
test("single and actor focus use direct membership and keep unassigned activities separate",()=>{
  assert.deepEqual(focusIds(plan,"1","single"),new Set(["1"]));
  assert.deepEqual(focusIds(plan,"0","actors"),new Set(["0","1"]));
  assert.deepEqual(focusIds(plan,"1","actors"),new Set(["0","1","2"]));
  assert.deepEqual(focusIds(plan,"3","actors"),new Set(["3"]));
});
