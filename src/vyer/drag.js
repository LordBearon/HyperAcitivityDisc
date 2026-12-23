// Translate pointer motion into a preview. Only pointerup can commit.
import { addDays } from "../plan/dates.js";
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

export function draggable(g,item,t,data,point,project,commit,circular) {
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
    let delta = 0;
    const tip = document.createElement("div");
    tip.className = "tooltip";
    let preview, dragging = false;
    g.setPointerCapture(pointerId);
    function move(e) {
      if (!dragging && Math.hypot(e.clientX-clientX,e.clientY-clientY)<4) return;
      dragging = true;
      const pos = read(e);
      // Unwrap each pointer step at the seam, preserving complete turns.
      const step = pos.time-previous;
      delta += circular ? step-Math.round(step) : step;
      previous = pos.time;
      const target = data.tracks.find(x=>pos.row>=x.first && pos.row<x.first+x.size) || t;
      try {
        preview = moved(item.a,part,Math.round(delta*data.count),t.track.id,target.track.id);
      } catch { preview = null; }
      tip.textContent = preview ? preview.startDate+" – "+preview.endDate+" · "+
        (part==="move"?target:t).track.name : "Ogiltig flytt";
      tip.style.left = Math.max(0,Math.min(innerWidth-300,e.clientX+12))+"px";
      tip.style.top = Math.max(0,e.clientY-45)+"px";
      document.body.append(tip);
    }
    function cancel() {
      tip.remove();
      window.removeEventListener("keydown",key);
      window.removeEventListener("blur",cancel);
      g.onpointermove = g.onpointerup = g.onlostpointercapture = null;
      if (dragging) {
        const suppress = e=>{ e.stopImmediatePropagation(); clear(); };
        const clear = ()=>{ g.removeEventListener("click",suppress,true); window.removeEventListener("pointerdown",clear,true); };
        g.addEventListener("click",suppress,true);
        window.addEventListener("pointerdown",clear,true);
      }
    }
    function key(e) { if (e.key==="Escape") cancel(); }
    g.onpointermove = move;
    g.onpointerup = e=>{
      move(e);
      cancel();
      if (preview) commit(d=>put(d.activities,preview));
    };
    g.onlostpointercapture = cancel;
    window.addEventListener("keydown",key);
    window.addEventListener("blur",cancel);
  };
}
