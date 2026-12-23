// Direction and advisory warnings shared by both projections.
import { svg } from "./layout.js";
import { findActorConcurrencyWarnings, hasDependencyDateWarning } from "../plan/dates.js";

export function connectors(chart,plan,data,style,point) {
  const anchors = new Map();
  for (const t of data.tracks) for (const item of t.items) {
    if (!anchors.has(item.a.id)) anchors.set(item.a.id,item);
  }
  const marker = svg("marker",{id:"arrow",markerWidth:7,markerHeight:7,
    orient:"auto",refX:6,refY:3});
  marker.append(svg("path",{d:"M0 0 L6 3 L0 6 Z",fill:style.lineInk ?? style.ink}));
  chart.append(marker);
  for (const dep of plan.dependencies) {
    const a = anchors.get(dep.fromId), b = anchors.get(dep.toId);
    if (!a || !b || a.clippedAfter || b.clippedBefore) continue;
    const [x,y] = point(a.row,a.end);
    const [u,v] = point(b.row,b.start);
    const line = svg("path",{d:"M"+x+","+y+" Q"+(x+u)/2+","+(Math.min(y,v)-32)+" "+u+","+v,
      "stroke-dasharray":"5 4","stroke-width":2,fill:"none","marker-end":"url(#arrow)",
      stroke:hasDependencyDateWarning(a.a,b.a)?(style.dependency ?? "#f1745c"):(style.lineInk ?? style.ink),"pointer-events":"none"});
    // Bind hit targets only in the live view. Keep serialized graphics passive.
    line.dependency = dep;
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

// The display preference never changes plan dates, dependencies or actor assignments.
export function actorWarningDetails(plan, enabled, period = null) {
  const details = new Map();
  if (!enabled) return details;
  const actors = new Map((plan.actors || []).map(a=>[a.id,a.name]));
  const activities = new Map(plan.activities.map(a=>[a.id,a.title]));
  for (const w of findActorConcurrencyWarnings(plan.activities)) {
    if (period && (w.overlapEnd<period.startDate || w.overlapStart>period.endDate)) continue;
    const names = w.sharedActorIds.map(id=>actors.get(id)).join(", ");
    const dates = w.overlapStart===w.overlapEnd ? w.overlapStart : w.overlapStart+" – "+w.overlapEnd;
    for (const [id,other] of [[w.activityAId,w.activityBId],[w.activityBId,w.activityAId]]) {
      if (!details.has(id)) details.set(id,[]);
      details.get(id).push("Aktörsvarning: "+names+" · "+activities.get(other)+" · "+dates);
    }
  }
  return details;
}

export function actorWarningMarker(x,y,details,style) {
  const label = details.map(d=>d.split(" · ")[0]).join("; ");
  const marker = svg("g",{"data-actor-warning":"true","aria-label":label,"pointer-events":"none"});
  marker.append(
    svg("desc",{},details.join("; ")),
    svg("text",{x,y,"font-size":15,"font-weight":700,fill:style.marker ?? style.ink,
      stroke:style.bg,"stroke-width":3,"paint-order":"stroke"},style.symbol ?? "◆")
  );
  return marker;
}

export function actorWarningLegend(x,y,style) {
  return svg("text",{x,y,fill:style.marker ?? style.ink,"font-size":13},(style.symbol ?? "◆")+" Aktörsvarning");
}
