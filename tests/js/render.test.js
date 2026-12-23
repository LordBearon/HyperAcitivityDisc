import test from "node:test";
import assert from "node:assert/strict";
import { wheel } from "../../src/vyer/wheel.js";
import { gantt } from "../../src/vyer/gantt.js";
import { exportWheel } from "../../src/export/index.js";
import { appearance } from "../../src/vyer/index.js";

// Minimal SVG tree double for renderer geometry; not a browser/serialization proof.
class SvgElement {
  attrs = {};
  children = [];
  classList = { add() {} };
  style = {};
  dataset = {};
  constructor(tag) { this.tag = tag; }
  setAttribute(key, value) { this.attrs[key] = value; }
  removeAttribute(key) { delete this.attrs[key]; }
  append(...children) { this.children.push(...children); this.lastChild = this.children.at(-1); }
  get viewBox() { return {baseVal:{width:Number(this.attrs.viewBox.split(" ")[2])}}; }
}
function withSvgTree(action) {
  const priorDoc = globalThis.document, priorSerializer = globalThis.XMLSerializer;
  try {
    globalThis.document = {
      createElementNS:(_,tag)=>new SvgElement(tag),
      createElement:()=>({getContext:()=>({measureText:s=>({width:s.length*8})})})
    };
    globalThis.XMLSerializer = class { serializeToString(node) { return JSON.stringify(node); } };
    action();
  } finally {
    if (priorDoc===undefined) delete globalThis.document; else globalThis.document=priorDoc;
    if (priorSerializer===undefined) delete globalThis.XMLSerializer; else globalThis.XMLSerializer=priorSerializer;
  }
}
const plan = {
  meta:{title:"Min plan"},
  tracks:[{id:"t",name:"Planering",order:0}],
  activities:["A","B"].map((id,i)=>({id,title:"Test <"+id+">",trackIds:["t"],
    startDate:"2028-03-"+(25+i),endDate:"2028-04-02"})),
  dependencies:[{fromId:"A",toId:"B"}]
};
const style = appearance({themeMode:"dark"});
const view = {year:2028,quarter:1,today:"2028-05-07",lines:true};

test("wheel renders distinct numbered parallel arcs for the selected period",()=>withSvgTree(()=>{
  const chart = wheel(plan,view,style);
  const items = chart.children.filter(n=>n.attrs["data-number"]);
  assert.deepEqual(items.map(n=>n.attrs["data-number"]),[1,2]);
  assert.notEqual(items[0].children[1].attrs.d,items[1].children[1].attrs.d);
  assert.equal(wheel(plan,{...view,quarter:3},style).children.filter(n=>n.attrs["data-number"]).length,0);
}));

test("Gantt renders distinct numbered parallel bars on separate rows",()=>withSvgTree(()=>{
  const chart = gantt(plan,{...view,mode:"Gantt"},style);
  const items = chart.children.filter(n=>n.attrs["data-number"]);
  assert.deepEqual(items.map(n=>n.attrs["data-number"]),[1,2]);
  assert.notEqual(items[0].children[1].attrs.y,items[1].children[1].attrs.y);
  assert.equal(gantt(plan,{...view,year:2029,mode:"Gantt"},style).children.filter(n=>n.attrs["data-number"]).length,0);
}));

test("wheel export projects numbered key and independent relation option without plan mutation",()=>withSvgTree(()=>{
  const before = JSON.stringify(plan);
  for (const lines of [true,false]) {
    const tree = JSON.parse(exportWheel(plan,{...view,quarter:0},style,lines));
    const chart = tree.children.find(n=>n.tag==="svg");
    assert.equal(chart.children.filter(n=>n.attrs["marker-end"]).length,Number(lines));
    assert.deepEqual(tree.children.filter(n=>n.tag==="text" && n.textContent?.includes("Test"))
      .map(n=>n.textContent),["1   Test <A>","2   Test <B>"]);
  }
  assert.equal(JSON.stringify(plan),before);
}));
