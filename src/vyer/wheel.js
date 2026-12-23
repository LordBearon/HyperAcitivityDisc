import { draggable } from "./drag.js";
import { actorWarningDetails, actorWarningMarker, actorWarningLegend, connectors } from "./links.js";
// Annual wheel renderer shared with standalone exports.
import { layout, plot, svg, weekLabel, months } from "./layout.js";

// Tangent fillets meet the radial date edges inside the sector.
// Clamp against the inner arc so even a one-day interval keeps its two edges.
export function roundedSector(point,r,start,end,width,radius) {
  const inner = r-width/2, outer = r+width/2;
  const half = Math.PI*(end-start);
  const corner = Math.min(radius,width/2,inner*Math.sin(Math.min(half,Math.PI/2)));
  const angle = (distance)=>Math.asin(corner/distance)/(2*Math.PI);
  const a = angle(outer-corner), b = angle(inner+corner);
  const edge = Math.sqrt(outer*(outer-2*corner));
  const base = Math.sqrt(inner*(inner+2*corner));
  const turn = " A "+corner+" "+corner+" 0 0 1 ";
  const sweep = (size,inset,clockwise)=>" A "+size+" "+size+" 0 "+
    (end-start-2*inset>.5?1:0)+" "+clockwise+" ";
  return "M "+point(edge,start)+turn+point(outer,start+a)+
    sweep(outer,a,1)+point(outer,end-a)+turn+point(edge,end)+
    " L "+point(base,end)+turn+point(inner,end-b)+
    sweep(inner,b,0)+point(inner,start+b)+turn+point(base,start)+" Z";
}

export function wheel(plan,view,style,edit,show,commit,dragView) {
  const data = layout(plan,view);
  const warnings = actorWarningDetails(plan,view.actorWarnings,data.period);
  const {rows,ticks,tracks,today} = data;
  const lanes = rows || 4;
  const step = Math.max(24,240/lanes);
  const outer = 128+step*lanes;
  const c = outer+(view.showWeeks ? 112 : 72);
  const chart = plot(c*2,c*2,style,"wheel-dots-"+view.year);
  chart.classList.add("wheel");
  if (rows>10 && show) {
    chart.dataset.dense = "true";
    if (!view.overview) chart.style.width = chart.style.height = c*2+"px";
  }
  const point = (r,t)=>[c+r*Math.sin(2*Math.PI*t),c-r*Math.cos(2*Math.PI*t)];
  function sector(r,start,end,color,width,radius=style.radius) {
    return svg("path",{d:roundedSector(point,r,start,end,width,radius),fill:color});
  }
  function arc(r,start,end,color,width) {
    const mid = (start+end)/2;
    const curve = " A "+r+" "+r+" 0 0 1 ";
    return svg("path",{d:"M "+point(r,start)+curve+point(r,mid)+curve+point(r,end),
      stroke:color,"stroke-width":width,fill:"none"});
  }
  function spoke(t,inner,edge,stroke,width=1) {
    const [x1,y1] = point(inner,t);
    const [x2,y2] = point(edge,t);
    chart.append(svg("line",{x1,y1,x2,y2,stroke,"stroke-width":width}));
  }
  const radius = row => outer-(row+.5)*step;
  const gap = style.gap/(4*Math.PI*outer);
  const laneColors = tracks.flatMap(t=>Array(t.size).fill(style.colors[t.index%style.colors.length]));
  for (const tick of ticks) {
    const {start,end,month,name} = tick;
    const color = style.colors[Math.floor((month-1)/3)%style.colors.length];
    const left = start+gap, right = end-gap;
    const cap = sector(outer+37,left,right,color,42);
    cap.setAttribute("fill-opacity",.16);
    cap.setAttribute("data-month",month);
    chart.append(cap,sector(outer+9,left,right,color,5,2.5));
    for (let lane=0;lane<lanes;lane++) {
      const cell = sector(radius(lane),left,right,style.band,step-style.gap,Math.min(6,style.radius));
      chart.append(cell);
      if (laneColors[lane]) {
        const tint = sector(radius(lane),left,right,laneColors[lane],step-style.gap,Math.min(6,style.radius));
        tint.setAttribute("fill-opacity",.08);
        chart.append(tint);
      }
    }
    for (let n=1;n<Math.round((end-start)*data.count);n++) {
      spoke(start+n/data.count,outer-4,outer,style.muted);
    }
    const [x,y] = point(outer+38,(start+end)/2);
    const label = svg("text",{x,y:y+6,"font-weight":600,"font-size":22},name);
    if (show && ticks.length>1) {
      label.setAttribute("class","month");
      label.setAttribute("tabindex","0");
      label.setAttribute("role","button");
      label.onclick = ()=>show({month});
      label.onkeydown = e=>{ if (e.key==="Enter" || e.key===" ") show({month}); };
    }
    chart.append(label);
  }
  if (view.showWeeks) {
    const ring = outer+86;
    chart.classList.add("week-wheel");
    chart.append(arc(ring,0,1,style.band,32));
    for (const week of data.weeks) {
      // Keep short edge weeks apart where December meets January.
      const mid = Math.max(.004,Math.min(.996,(week.start+week.end)/2));
      const [x,y] = point(ring,mid);
      spoke(week.start,ring-16,ring-10,style.muted);
      chart.append(weekLabel(week,x,y+5,style));
    }
  }
  if (today>=0 && today<1) {
    spoke(today,118,outer+14,style.today ?? "#ff7b71",2);
    const [cx,cy] = point(outer+14,today);
    chart.append(svg("circle",{cx,cy,r:5,fill:style.today ?? "#ff7b71"}));
  }
  const period = view.month ? months[view.month-1] : view.quarter ? "Kvartal "+view.quarter : "Helår";
  chart.append(svg("text",{x:c,y:c-35,fill:style.muted,"letter-spacing":3},period.toUpperCase()),
    svg("text",{x:c,y:c+18,"font-size":50,"font-weight":700},view.year),
    svg("text",{x:c,y:c+50,fill:style.muted},data.visible.length+" aktiviteter"));
  if (data.visible.some(({a})=>warnings.has(a.id))) chart.append(actorWarningLegend(c,c+76,style));
  const actors = view.byActor && view.mode!=="Gantt";
  const bridges = [];
  if (actors) {
    for (let trackIndex=1;trackIndex<tracks.length;trackIndex++) {
      const t = tracks[trackIndex];
      const previous = tracks[trackIndex-1];
      const dimmed = view.actorFocus && view.actorFocus!==t.track.id && view.actorFocus!==previous.track.id;
      const pairs = t.items.map(item => ({
        item, other:previous.items.find(x=>x.a.id===item.a.id)
      })).filter(pair=>pair.other);
      const parallelCount = pairs.filter(({item,other})=>item.row-other.row !== 1).length;
      const leftSlots = Math.ceil(parallelCount/2);
      const rightSlots = parallelCount-leftSlots;
      let connectorIndex = 0;
      for (const {item,other} of pairs) {
        // With parallel activities, a full-width band would hide unrelated lanes.
        // Place a narrow connector inside each shared interval away from the center badge.
        if (item.row-other.row !== 1) {
          const slot = connectorIndex++;
          const offset = slot<leftSlots
            ? 0.16+(0.22*(slot+1))/(leftSlots+1)
            : 0.62+(0.22*(slot-leftSlots+1))/(rightSlots+1);
          const u = item.start+(item.end-item.start)*offset;
          const [x1,y1] = point(radius(other.row),u);
          const [x2,y2] = point(radius(item.row),u);
          const attrs = {x1,y1,x2,y2,"pointer-events":"none",...(dimmed?{opacity:.35}:{})};
          bridges.push(svg("line",{...attrs,stroke:style.bg,"stroke-width":5}),
            svg("line",{...attrs,class:"shared-arc","data-shared-id":item.a.id,
              stroke:style.accent,"stroke-width":2}));
          continue;
        }
        const bridge = arc((radius(item.row)+radius(other.row))/2,item.start,item.end,
          style.accent,step);
        bridge.setAttribute("class","shared-arc");
        bridge.setAttribute("data-shared-id",item.a.id);
        if (dimmed) bridge.setAttribute("opacity",.35);
        if (edit) bridge.onclick = ()=>edit(item.a);
        chart.append(bridge);
      }
    }
  }
  const project = p=>({time:Math.atan2(p.x-c,c-p.y)/(2*Math.PI),
    row:(outer-Math.hypot(p.x-c,p.y-c))/step});
  const annual = !view.month && !view.quarter && !actors && dragView;
  if (annual) {
    const overlay = svg("g",{"pointer-events":"none"});
    const glow = svg("line",{x1:c,y1:c-outer-10,x2:c,y2:c-128,stroke:style.accent,color:style.accent,
      "stroke-width":5,"stroke-linecap":"round",opacity:0});
    overlay.append(glow);
    annual.surface = {chart,project,data,year:view.year,overlay,glow,
      preview(activity,row) {
        overlay.replaceChildren(glow);
        if (!activity) return;
        const start = Math.max(0,data.position(activity.startDate));
        const end = Math.min(1,data.position(activity.endDate)+1/data.count);
        if (end<=start) return;
        const ghost = sector(radius(row),start,end,style.accent,Math.min(38,step-style.gap-2));
        ghost.setAttribute("class","drag-ghost");
        ghost.setAttribute("fill-opacity",.72);
        ghost.setAttribute("stroke",style.ink);
        ghost.setAttribute("stroke-width",2);
        overlay.append(ghost);
      }};
  }
  const numberCenters = tracks.flatMap(t=>t.items.map(item=>
    point(radius(item.row),(item.start+item.end)/2)));
  const warningCenters = [];
  for (const t of tracks) for (const item of t.items) {
    const r = radius(item.row);
    const color = style.colors[t.index%style.colors.length];
    const g = svg("g",{"data-number":item.number});
    if (actors) {
      g.setAttribute("data-actor",t.track.name);
      if (view.actorFocus && view.actorFocus!==t.track.id) g.setAttribute("opacity",.35);
    }
    const width = Math.min(38,step-style.gap-2);
    const body = sector(r,item.start,item.end,color,width);
    if (style.custom) {
      body.setAttribute("stroke",style.edge(color));
      body.setAttribute("stroke-width",Math.min(2*Math.PI*r*(item.end-item.start)/3,
        Math.max(style.outline,style.edge(color)!==style.grid ? 1 : 0)));
    }
    const badge = Math.min(14,step/2-1);
    const short = (item.end-item.start)*2*Math.PI*r < 2*badge;
    g.append(svg("title",{},item.a.title+" · "+t.track.name));
    // Preserve the full original drag target even at the rounded corners.
    if (commit && !actors) g.append(arc(r,item.start,item.end,"transparent",Math.min(38,step-5)));
    const [x,y] = point(r,(item.start+item.end)/2);
    g.append(body,
      svg("circle",{cx:x,cy:y,r:badge,fill:short?style.bg:"none",stroke:color,"stroke-width":short?2:0}),
      svg("text",{x,y:y+Math.min(7,step*.2),fill:short?style.ink:(style.numberInk?.(color) ?? "#12161f"),"font-weight":700,"font-size":Math.min(21,step*.62)},item.number));
    if (warnings.has(item.a.id)) {
      // Keep warning symbols along the same lane, clear of nearby numeric badges.
      const center = (item.start+item.end)/2;
      const candidates = [30,-30,42,-42,54,-54].map(offset=>point(r,center+offset/(2*Math.PI*r)));
      const clearance = ([cx,cy],centers)=>Math.min(...centers
        .map(([nx,ny])=>Math.max(Math.abs(cx-nx)-22,Math.abs(cy-ny)-27)));
      const free = candidates.filter(p=>clearance(p,numberCenters)>=0);
      const [wx,wy] = free.find(p=>clearance(p,warningCenters)>=0) || free[0] ||
        candidates.reduce((best,p)=>clearance(p,numberCenters)>clearance(best,numberCenters)?p:best);
      warningCenters.push([wx,wy]);
      g.append(actorWarningMarker(wx,wy+5,warnings.get(item.a.id),style));
    }
    if (edit) g.onclick = ()=>edit(item.a);
    if (commit && !actors) draggable(g,item,t,data,(row,t)=>point(radius(row),t),
      project,commit,true,annual);
    chart.append(g);
  }
  chart.append(...bridges);
  if (view.lines) connectors(chart,plan,data,style,(row,t)=>point(radius(row),t));
  return chart;
}
