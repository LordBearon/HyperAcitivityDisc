import test from "node:test";
import assert from "node:assert/strict";
import { moved } from "../../src/vyer/drag.js";
test("move across leap day, swap tracks, reject reversed resize",()=>{
  const a = {startDate:"2028-02-28",endDate:"2028-03-01",trackIds:["a"]};
  const b = moved(a,"move",1,"a","b");
  assert.deepEqual(b,{startDate:"2028-02-29",endDate:"2028-03-02",trackIds:["b"]});
  assert.equal(moved(a,"start",3),null);
  assert.equal(moved(a,"end",-1).endDate,"2028-02-29");
});
