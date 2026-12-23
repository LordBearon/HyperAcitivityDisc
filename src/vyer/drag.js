// Translate pointer motion into a preview. Only pointerup can commit.
import { addDays, toEpochDay } from "../plan/dates.js";
import { svg } from "./layout.js";
import { put } from "../plan/editor.js";

export function moved(a,part,days,source,target) {
  const startDate = part==="end" ? a.startDate : addDays(a.startDate,days);
  const endDate = part==="start" ? a.endDate : addDays(a.endDate,days);
  if (endDate<startDate) return null;
  const trackIds = a.trackIds.map(id=>part==="move" && id===source ? target : id);
  if (new Set(trackIds).size!==trackIds.length) return null;
  return {...a,startDate,endDate,trackIds};
}

// Anchor the grabbed day, not the start of a potentially clipped interval.
// atan2 changes sign in June. Its two values differ by exactly one turn.
export function yearShift(origin,grip,current,time,part="move") {
  const at = (angle,count)=>(angle<0 ? angle+1 : angle)*count;
  const initial = at(grip,origin.count);
  // Handle coordinates are boundaries. The right boundary belongs to the preceding day.
  const offset = part==="end" ? 1 : part==="start" ? 0 : initial-Math.floor(initial+1e-5);
  const day = (position,count)=>Math.max(0,Math.min(count-1,Math.round(position-offset)));
  const from = day(part==="end" && initial<.5 ? origin.count : initial,origin.count);
  const to = day(at(time,current.count),current.count);
  return toEpochDay(current.period.startDate)-toEpochDay(origin.period.startDate)+to-from;
}

function yearPreview(annual,origin,item,part,t,grip,move) {
  const source = t.track.id;
  const anchor = part==="move" ? grip : item[part];
  let timer, animation, last, previous = anchor>.5 ? anchor-1 : anchor, crossed = 0;
  const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
  function reset() {
    clearTimeout(timer);
    timer = null;
    animation?.cancel();
    annual.surface.glow.setAttribute("opacity",0);
    crossed = 0;
  }
  function update(e) {
    last = e;
    const {chart,project,data,year,overlay,glow,preview} = annual.surface;
    const point = new DOMPoint(e.clientX,e.clientY).matrixTransform(chart.getScreenCTM().inverse());
    // Undo the vertical separation of the two handles when projecting an endpoint.
    if (part!=="move") point.y += part==="start" ? 7 : -7;
    const {time,row} = project(point);
    const lane = data.tracks.find(x=>row>=x.first && row<x.first+x.size);
    const target = part==="move" ? lane : data.tracks.find(x=>x.track.id===source);
    const direction = previous<0 || (previous===0 && part==="end") ? 1 : -1;
    previous = time;
    if (!overlay.isConnected) chart.append(overlay);
    if (!lane || Math.abs(time)>5/data.count) reset();
    else if (!timer && !crossed && year+direction>=1 && year+direction<=9999) {
      glow.setAttribute("opacity",.65);
      if (!reduced) animation = glow.animate([
        {opacity:.2,filter:"drop-shadow(0 0 1px currentColor)"},
        {opacity:1,filter:"drop-shadow(0 0 8px currentColor)"}
      ],2000);
      timer = setTimeout(()=>{
        reset();
        crossed = direction;
        annual.turn(year+direction);
        move(last);
      },2000);
    }
    // Just after a turn, stay on the arriving edge until the pointer crosses it.
    let snap = time;
    if (crossed>0 && time<0) snap = 0;
    if (crossed<0 && time>=0 || !crossed && time===0 && direction>0 && part==="end") {
      snap = -.25/data.count;
    }
    let activity = null;
    if (lane) {
      try {
        activity = moved(item.a,part,yearShift(origin,anchor,data,snap,part),source,target.track.id);
      } catch { /* Outside the plan's four-digit date range. */ }
    }
    const targetRow = part==="move" ? Math.floor(row) : target.first+Math.min(target.size-1,item.row-t.first);
    preview(activity,targetRow);
    return {activity,track:target?.track};
  }
  return {update,finish(valid) {
    reset();
    annual.surface.overlay.remove();
    annual.finish(valid && annual.surface.year);
  }};
}

export function draggable(g,item,t,data,point,project,commit,circular,annual) {
  for (const part of ["start","end"]) {
    if (part==="start"?item.clippedBefore:item.clippedAfter) continue;
    const [cx,cy] = point(item.row,item[part]);
    g.append(svg("circle",{cx,cy:cy+(part==="start"?-7:7),r:6,fill:"#fff",stroke:"#202534",
      "data-handle":part}));
  }
  g.onpointerdown = event=>{
    if (event.button!==0 || !event.isPrimary) return;
    const {pointerId,clientX,clientY} = event;
    const part = event.target.dataset.handle || "move";
    const inverse = g.ownerSVGElement.getScreenCTM().inverse();
    const read = e=>project(new DOMPoint(e.clientX,e.clientY).matrixTransform(inverse));
    let previous = read(event).time;
    const host = annual ? annual.canvas : g;
    const year = annual && yearPreview(annual,data,item,part,t,previous,move);
    if (annual) annual.start(cancel);
    let delta = 0;
    const tip = document.createElement("div");
    tip.className = "tooltip";
    let preview, dragging = false;
    g.setPointerCapture(pointerId);
    function move(e) {
      if (e.pointerId!==pointerId) return;
      if (!dragging && Math.hypot(e.clientX-clientX,e.clientY-clientY)<4) return;
      if (!dragging && annual && e.type==="pointermove") host.setPointerCapture(pointerId);
      dragging = true;
      let track;
      if (year) {
        ({activity:preview,track} = year.update(e));
      } else {
        const pos = read(e);
        const step = pos.time-previous;
        delta += circular ? step-Math.round(step) : step;
        previous = pos.time;
        const target = data.tracks.find(x=>pos.row>=x.first && pos.row<x.first+x.size) || t;
        try {
          preview = moved(item.a,part,Math.round(delta*data.count),t.track.id,target.track.id);
        } catch { preview = null; }
        track = (part==="move"?target:t).track;
      }
      tip.textContent = preview ? preview.startDate+" – "+preview.endDate+" · "+track.name : "Ogiltig flytt";
      tip.style.left = Math.max(0,Math.min(innerWidth-300,e.clientX+12))+"px";
      tip.style.top = Math.max(0,e.clientY-45)+"px";
      document.body.append(tip);
    }
    function cancel() { finish(false); }
    function finish(valid) {
      tip.remove();
      window.removeEventListener("keydown",key);
      window.removeEventListener("blur",cancel);
      host.onpointermove = host.onpointerup = host.onlostpointercapture = host.onpointercancel = null;
      if (host.hasPointerCapture(pointerId)) host.releasePointerCapture(pointerId);
      year?.finish(valid);
      if (dragging) {
        const suppress = e=>{ e.stopImmediatePropagation(); clear(); };
        const clear = ()=>{ g.removeEventListener("click",suppress,true); window.removeEventListener("pointerdown",clear,true); };
        g.addEventListener("click",suppress,true);
        window.addEventListener("pointerdown",clear,true);
      }
    }
    function key(e) { if (e.key==="Escape") cancel(); }
    host.onpointermove = move;
    host.onpointerup = e=>{
      if (e.pointerId!==pointerId) return;
      move(e);
      finish(Boolean(preview));
      if (preview) commit(d=>put(d.activities,preview));
    };
    host.onpointercancel = e=>{ if (e.pointerId===pointerId) cancel(); };
    host.onlostpointercapture = e=>{
      if (e.pointerId===pointerId && !host.hasPointerCapture(pointerId)) cancel();
    };
    window.addEventListener("keydown",key);
    window.addEventListener("blur",cancel);
  };
}
