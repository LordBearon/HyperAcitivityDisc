import test from "node:test";
import assert from "node:assert/strict";
import { roundedSector } from "../../src/vyer/wheel.js";
import { appearance } from "../../src/vyer/index.js";
import { layout } from "../../src/vyer/layout.js";

const point = (r,t)=>[r*Math.sin(2*Math.PI*t),-r*Math.cos(2*Math.PI*t)];
const style = appearance({themeMode:"dark"});

test("Four rounded corners stay within exact day boundaries, even for a day or full turn",()=>{
  for (const [start,end] of [[0,1/366],[365/366,1],[0,1],[.1,.9],[.8,.81]]) {
    const path = roundedSector(point,140,start,end,18,style.radius);
    const points = [...path.matchAll(/(?:M |L |[01] )(-?[\d.e+-]+),(-?[\d.e+-]+)/g)]
      .map(m=>[Number(m[1]),Number(m[2])]);
    assert.equal(points.length,8);
    assert.equal(path.split(" A ").length,7);
    for (const [i,t] of [[0,start],[7,start],[3,end],[4,end]]) {
      const [x,y] = points[i];
      const length = Math.hypot(x,y);
      assert.ok(length>=131 && length<=149);
      const [px,py] = point(length,t);
      assert.ok(Math.hypot(x-px,y-py)<1e-8);
    }
    assert.ok(points.every(([x,y])=>Number.isFinite(x+y)));
    assert.ok(+path.split(" A ")[1].split(" ")[0]<=9);
  }
});

test("Year clip and adjacent single day meet at one boundary in both views",()=>{
  const plan = {tracks:[{id:"a"}],activities:[
    {trackIds:["a"],startDate:"2027-12-28",endDate:"2028-01-07"},
    {trackIds:["a"],startDate:"2028-01-08",endDate:"2028-01-08"}]};
  for (const mode of ["Årshjul","Gantt"]) {
    const {visible:[a,b]} = layout(plan,{year:2028,mode,today:"2028-05-07"});
    assert.equal(a.start,0);
    assert.ok(a.clippedBefore);
    assert.ok(Math.abs(a.end-b.start)<1e-12);
    assert.ok(Math.abs(b.end-b.start-1/366)<1e-12);
  }
});
