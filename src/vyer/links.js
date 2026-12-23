// Direction and advisory warnings shared by both projections.
import { svg } from "./layout.js";
import { hasDependencyDateWarning } from "../plan/dates.js";

export function connectors(chart,plan,data,style,point) {
  const anchors = new Map();
  for (const t of data.tracks) for (const item of t.items) {
    if (!anchors.has(item.a.id)) anchors.set(item.a.id,item);
  }
  const marker = svg("marker",{id:"arrow",markerWidth:7,markerHeight:7,
    orient:"auto",refX:6,refY:3});
  marker.append(svg("path",{d:"M0 0 L6 3 L0 6 Z",fill:style.ink}));
  chart.append(marker);
  for (const dep of plan.dependencies) {
    const a = anchors.get(dep.fromId), b = anchors.get(dep.toId);
    if (!a || !b || a.clippedAfter || b.clippedBefore) continue;
    const [x,y] = point(a.row,a.end);
    const [u,v] = point(b.row,b.start);
    const line = svg("path",{d:"M"+x+","+y+" Q"+(x+u)/2+","+(Math.min(y,v)-32)+" "+u+","+v,
      "stroke-dasharray":"5 4","stroke-width":2,fill:"none","marker-end":"url(#arrow)",
      stroke:hasDependencyDateWarning(a.a,b.a)?"#f1745c":style.ink,"pointer-events":"none"});
    chart.append(line);
  }
}

export function relationships(plan,a) {
  return plan.dependencies.filter(d=>d.fromId===a.id || d.toId===a.id).map(d=>{
    const from = plan.activities.find(x=>x.id===d.fromId);
    const to = plan.activities.find(x=>x.id===d.toId);
    return from.title+" → "+to.title+(hasDependencyDateWarning(from,to)?" ⚠ Datumavvikelse":"");
  });
}
