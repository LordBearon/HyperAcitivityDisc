import test from "node:test";
import assert from "node:assert/strict";
import { actorWarningDetails, relationships } from "../../src/vyer/links.js";
import { wheel } from "../../src/vyer/wheel.js";
import { gantt } from "../../src/vyer/gantt.js";
import { exportWheel, exportGantt } from "../../src/export/index.js";
import { appearance } from "../../src/vyer/index.js";

const plan = () => ({
  meta:{title:"Min plan"},
  tracks:[{id:"t1",name:"Planering",order:0},{id:"t2",name:"Utförande",order:1}],
  actors:[{id:"x",name:"X"},{id:"y",name:"Y"}],
  activities:[
    {id:"a",title:"A",trackIds:["t1"],actorIds:["x"],startDate:"2028-05-01",endDate:"2028-05-10"},
    {id:"b",title:"B",trackIds:["t2"],actorIds:["x"],startDate:"2028-05-10",endDate:"2028-05-15"},
  ],
  dependencies:[]
});

test("TF-039: shared actor, not track or dependency, drives advisory display; inclusive boundary",()=>{
  const p = plan();
  const before = JSON.stringify(p);
  assert.deepEqual([...actorWarningDetails(p,true)],[
    ["a",["Aktörsvarning: X · B · 2028-05-10"]],
    ["b",["Aktörsvarning: X · A · 2028-05-10"]]
  ]);
  assert.equal(actorWarningDetails(p,false).size,0);
  assert.equal(actorWarningDetails(p,true,{startDate:"2028-05-11",endDate:"2028-05-31"}).size,0);
  assert.equal(JSON.stringify(p),before);
  p.dependencies.push({fromId:"a",toId:"b"});
  assert.doesNotMatch(relationships(p,p.activities[0])[0],/Datumavvikelse/);
  assert.equal(actorWarningDetails(p,true).size,2);
  p.activities[1].startDate = "2028-05-11";
  assert.equal(actorWarningDetails(p,true).size,0);
  p.activities[1].startDate = "2028-05-09";
  p.activities[1].trackIds = ["t1"];
  assert.equal(actorWarningDetails(p,true).size,2);
  assert.match(relationships(p,p.activities[0])[0],/Datumavvikelse/);
  assert.equal(actorWarningDetails(p,false).size,0);
  assert.match(relationships(p,p.activities[0])[0],/Datumavvikelse/);
  p.activities[1].actorIds = ["y"];
  assert.equal(actorWarningDetails(p,true).size,0);
});

// Stub the SVG tree only; this checks actual renderer/export arguments, not browser appearance.
class SvgElement {
  attrs = {};
  children = [];
  classList = { add() {} };
  style = {};
  dataset = {};
  constructor(tag) { this.tag = tag; }
  setAttribute(key,value) { this.attrs[key] = value; }
  getAttribute(key) { return this.attrs[key]; }
  removeAttribute(key) { delete this.attrs[key]; }
  append(...children) { this.children.push(...children); this.lastChild = this.children.at(-1); }
}
function nodes(node,predicate) {
  return [...(predicate(node)?[node]:[]),...node.children.flatMap(n=>nodes(n,predicate))];
}
test("TF-039: warning and relation controls independent in both projections and exported geometry",()=>{
  const oldDoc = globalThis.document, oldSerializer = globalThis.XMLSerializer;
  try {
    globalThis.document = {
      createElementNS:(_,tag)=>new SvgElement(tag),
      createElement:()=>({getContext:()=>({measureText:s=>({width:s.length*8})})})
    };
    globalThis.XMLSerializer = class { serializeToString(node) { return JSON.stringify(node); } };
    const p = plan(), style = appearance({themeMode:"dark"});
    p.activities[0].title = 'Arbete <img src="https://example.invalid/probe">';
    p.activities[1].startDate = "2028-05-09";
    p.activities[1].trackIds = ["t1"];
    p.dependencies.push({fromId:"a",toId:"b"});
    const before = JSON.stringify(p);
    for (const [mode,render,exportSvg] of [["Årshjul",wheel,exportWheel],["Gantt",gantt,exportGantt]]) {
      const base = {mode,year:2028,quarter:0,span:"year",today:"2028-05-01"};
      const groups = nodes(render(p,{...base,actorWarnings:false},style),n=>n.attrs["data-number"])
        .map(n=>n.children[1].attrs);
      assert.equal(groups.length,2);
      assert.notDeepEqual(groups[0],groups[1]);
      for (const actorWarnings of [false,true]) for (const lines of [false,true]) {
        const view = {...base,actorWarnings,lines};
        const rendered = render(p,view,style);
        const exported = JSON.parse(exportSvg(p,{...view,actorWarnings:!actorWarnings},style,lines));
        for (const [tree,show] of [[rendered,actorWarnings],[exported,!actorWarnings]]) {
          const warnings = nodes(tree,n=>n.attrs["data-actor-warning"]);
          assert.equal(warnings.length,show?2:0);
          warnings.forEach(n=>{
            assert.equal(n.tag,"g");
            assert.match(n.attrs["aria-label"],/Aktörsvarning: X/);
            assert.doesNotMatch(n.attrs["aria-label"],/https?:\/\//);
            assert.equal(n.children.length,2);
            assert.equal(n.children[0].tag,"title");
            assert.match(n.children[0].textContent,/Aktörsvarning: X/);
            assert.equal(n.children[1].tag,"text");
            assert.equal(n.children[1].textContent,"◆");
          });
          assert.equal(nodes(tree,n=>n.attrs["marker-end"] && n.attrs.stroke==="#f1745c").length,Number(lines));
          assert.deepEqual(nodes(tree,n=>n.attrs["data-number"]).map(n=>n.children[1].attrs),groups);
        }
        assert.equal(view.actorWarnings,actorWarnings);
      }
    }
    assert.equal(JSON.stringify(p),before);
  } finally {
    if (oldDoc===undefined) delete globalThis.document; else globalThis.document=oldDoc;
    if (oldSerializer===undefined) delete globalThis.XMLSerializer; else globalThis.XMLSerializer=oldSerializer;
  }
});
