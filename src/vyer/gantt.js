import { draggable } from "./drag.js";
import { actorWarningDetails, actorWarningMarker, actorWarningLegend, connectors } from "./links.js";
// One horizontal time scale for all tracks, with an independent row per overlap.
import { layout, plot, svg, weekLabel } from "./layout.js";

export function gantt(plan,view,style,edit,commit) {
  const data = layout(plan,view);
  const warnings = actorWarningDetails(plan,view.actorWarnings,data.period);
  const left = 175, width = view.showWeeks ? Math.max(1100,data.count*6) : 1100, step = 50;
  const x = t=>left+t*width;
  const header = view.showWeeks ? 83 : 55;
  const y = row=>header+(row+.5)*step;
  const height = header+5+Math.max(3,data.rows)*step;
  const chart = plot(left+width+25,height,style,"gantt-dots");
  chart.style.minWidth = view.showWeeks ? (left+width+25)+"px" : "1060px";
  chart.style.width = "100%";
  for (const track of data.tracks) {
    const top = header+track.first*step;
    const label = svg("text",{x:15,y:top+30,fill:style.bandInk ?? style.ink,"text-anchor":"start"},track.track.name);
    chart.append(svg("rect",{x:0,y:top,width:left+width,height:track.size*step-style.gap,rx:style.radius,fill:style.band}),label);
    if (track.track.name.length>16) {
      label.setAttribute("textLength",150);
      label.setAttribute("lengthAdjust","spacingAndGlyphs");
    }
  }
  if (view.span==="24") {
    const split = data.ticks[12].start;
    chart.append(svg("text",{x:x(split/2),y:15},data.period.startDate.slice(0,4)),
      svg("text",{x:x((1+split)/2),y:15},data.period.endDate.slice(0,4)),
      svg("line",{x1:x(split),x2:x(split),y1:2,y2:height,stroke:style.accent,"stroke-width":2}));
  }
  if (view.showWeeks) {
    chart.append(svg("rect",{x:left,y:40,width,height:26,fill:style.band}),
      svg("text",{x:left/2,y:59,fill:style.bandMuted ?? style.muted},"Vecka"));
    for (const week of data.weeks) {
      const start = x(week.start);
      chart.append(svg("line",{x1:start,x2:start,y1:66,y2:73,stroke:style.muted}),
        weekLabel(week,x((week.start+week.end)/2),59,style));
    }
  }
  for (const tick of data.ticks) {
    chart.append(svg("line",{x1:x(tick.start),y1:header-5,x2:x(tick.start),y2:height,stroke:style.grid,"stroke-width":.8}),
      svg("text",{x:x((tick.start+tick.end)/2),y:33},tick.name));
  }
  if (data.today>=0 && data.today<1) {
    chart.append(svg("line",{x1:x(data.today),x2:x(data.today),y1:header-15,y2:height,stroke:style.today ?? "#ff7b71","stroke-width":2}));
  }
  if (!data.visible.length) chart.append(svg("text",{x:x(.5),y:header+55},"Inga aktiviteter under vald period"));
  if (data.visible.some(({a})=>warnings.has(a.id))) chart.append(actorWarningLegend(left/2,33,style));
  for (const t of data.tracks) for (const item of t.items) {
    const color = style.colors[t.index%style.colors.length];
    const g = svg("g",{"data-number":item.number});
    const w = (item.end-item.start)*width;
    const cy = y(item.row);
    const numberInk = style.numberInk?.(color) ?? "#12161f";
    const edge = style.edge?.(color);
    const border = style.custom ? Math.min(w/3,Math.max(style.outline,edge!==style.grid ? 1 : 0)) : 0;
    const short = w < 24;
    const cx = x(item.start)+(short ? Math.min(w+14,24) : 12);
    g.append(svg("title",{},item.a.title+" · "+t.track.name),
      svg("rect",{x:x(item.start),y:cy-13,width:w,height:26,rx:Math.min(style.radius,w/2),ry:style.radius,fill:color,stroke:edge ?? "none","stroke-width":border}),
      svg("circle",{cx,cy,r:11,fill:short?style.bg:color,stroke:color,"stroke-width":short?2:0}),
      svg("text",{x:cx,y:cy+5,fill:short?style.ink:numberInk,"font-weight":700},item.number));
    if (w>item.a.title.length*10+40) g.append(svg("text",{x:x(item.start)+30,y:cy+5,
      "text-anchor":"start",fill:numberInk},item.a.title));
    if (warnings.has(item.a.id)) g.append(actorWarningMarker(x(item.start)+12,cy-25,warnings.get(item.a.id),style));
    g.onclick = ()=>edit(item.a);
    if (commit) draggable(g,item,t,data,(row,t)=>[x(t),y(row)],
      p=>({time:(p.x-left)/width,row:(p.y-header)/step}),commit,false);
    chart.append(g);
  }
  if (view.lines) connectors(chart,plan,data,style,(row,t)=>[x(t),y(row)]);
  return chart;
}
