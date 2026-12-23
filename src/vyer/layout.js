// Shared projection. Keep original IDs, indices and dates when clipping.
import { isoWeeks, get24MonthPeriod, getMonthPeriod, getQuarterPeriod, getYearPeriod, clipIntervalToPeriod, toEpochDay, inclusiveDayCount } from "../plan/dates.js";

export const months = "Jan Feb Mar Apr Maj Jun Jul Aug Sep Okt Nov Dec".split(" ");

export function layout(plan,view) {
  const {year,month,quarter,mode} = view;
  const gantt = mode==="Gantt";
  const twoYears = gantt && view.span==="24";
  const firstYear = twoYears ? Math.min(year,9998) : year;
  const m = gantt ? view.span==="month" && view.ganttMonth : month;
  const q = gantt ? view.span==="quarter" && view.ganttQuarter : quarter;
  const period = twoYears ? get24MonthPeriod(firstYear) : m ? getMonthPeriod(year,m) :
    q ? getQuarterPeriod(year,q) : getYearPeriod(year);
  const count = inclusiveDayCount(period.startDate,period.endDate);
  const position = date => (toEpochDay(date)-toEpochDay(period.startDate))/count;
  const ticks = gantt && m ? Array.from({length:count},(_,i)=>({
    name:String(i+1),start:i/count,end:(i+1)/count
  })) : (twoYears ? months.concat(months) : months).flatMap((name,index)=>{
    const i = index%12;
    const part = getMonthPeriod(firstYear+Math.floor(index/12),i+1);
    return part.startDate < period.startDate || part.startDate > period.endDate ? [] :
      [{name,month:i+1,start:position(part.startDate),end:position(part.endDate)+1/count}];
  });
  const visible = plan.activities.flatMap((a,i)=>{
    if (a.parentId && view.collapsed?.has(a.parentId)) return [];
    const clip = clipIntervalToPeriod(a,period);
    return clip ? [{a,number:i+1,start:position(clip.clippedStart),end:position(clip.clippedEnd)+1/count,...clip}] : [];
  });
  let rows = 0;
  const byActor = view.byActor && mode!=="Gantt";
  const source = byActor ? [...plan.actors, ...(visible.some(x=>!x.a.actorIds.length)
    ? [{id:null,name:"Utan aktör"}] : [])] : plan.tracks;
  const tracks = source.map((track,index)=>({track,index})).sort((a,b)=>a.track.order-b.track.order);
  for (const t of tracks) {
    t.first = rows;
    const ends = [];
    const firstCenters = [];
    t.items = visible.filter(({a})=>byActor
      ? (t.track.id===null ? !a.actorIds.length : a.actorIds.includes(t.track.id))
      : a.trackIds.includes(t.track.id)).sort((a,b)=>a.start-b.start)
      .map(x=>{
        // Reserve room for numeric references even for single-day arcs.
        const center = (x.start+x.end)/2;
        const circular = mode!=="Gantt";
        let lane = ends.findIndex((end,i)=>end<=x.start+1e-10 &&
          (!circular || center-firstCenters[i]<=.96));
        if (lane<0) lane = ends.length;
        firstCenters[lane] ??= center;
        ends[lane] = Math.max(x.end,x.start+0.035);
        return {...x,row:rows+lane};
      });
    t.size = Math.max(1,ends.length);
    if (byActor && t.size>1) {
      // Place shared lanes along their common boundary without moving the actors.
      const rank = Array(t.size).fill(0);
      for (const item of t.items) {
        const ids = item.a.actorIds;
        if (ids.includes(source[t.index-1]?.id)) rank[item.row-rows]--;
        if (ids.includes(source[t.index+1]?.id)) rank[item.row-rows]++;
      }
      const order = rank.map((_,i)=>i).sort((a,b)=>rank[a]-rank[b]);
      for (const item of t.items) item.row = rows+order.indexOf(item.row-rows);
    }
    rows += t.size;
  }
  const weeks = view.showWeeks ? isoWeeks(period).map(week=>({
    ...week,start:position(week.startDate),end:position(week.endDate)+1/count
  })) : [];
  return {period,count,position,ticks,weeks,tracks,visible,rows,today:position(view.today)};
}

export function svg(tag,attrs={},text) {
  const node = document.createElementNS("http://www.w3.org/2000/svg",tag);
  for (const [key,value] of Object.entries(attrs)) node.setAttribute(key,value);
  if (text!==undefined) node.textContent = text;
  return node;
}

function decorate(node,width,height,style,id) {
  const {frame,pattern,accent,ink,opacity,stroke} = style;
  if (pattern==="burst" || pattern==="mix") {
    const rays = svg("svg",{width,height,overflow:"hidden",fill:accent,opacity,"pointer-events":"none"});
    for (let angle=0;angle<360;angle+=15) {
      rays.append(svg("path",{d:"M0 0 L"+width+" 0 "+width+" "+height*.12+" Z",
        transform:"translate("+width/2+" "+height/2+") rotate("+angle+")"}));
    }
    node.append(rays);
  }
  if (pattern==="dots" || pattern==="mix") {
    const tile = svg("pattern",{id,width:14,height:14,patternUnits:"userSpaceOnUse"});
    tile.append(svg("circle",{cx:7,cy:7,r:stroke/2,fill:ink}));
    node.append(tile,svg("rect",{width,height,opacity,fill:"url(#"+id+")","pointer-events":"none"}));
  }
  if (frame==="none") return;
  const color = frame==="editorial" ? ink : accent;
  const line = (x1,y1,x2,y2,size)=>node.append(svg("line",{x1,y1,x2,y2,stroke:color,"stroke-width":size}));
  if (frame==="top-band") line(0,3,width,3,6);
  else if (frame==="tactical") {
    line(4,4,width*.22,4,6);
    line(width*.78,height-4,width-4,height-4,6);
  } else if (frame==="hud") {
    for (const x of [4,width-4]) for (const y of [4,height-4]) {
      line(x,y,x+(x===4?28:-28),y,3);
      line(x,y,x,y+(y===4?28:-28),3);
    }
  } else {
    line(6,3,width-6,3,1);
    line(6,height-3,width-6,height-3,1);
  }
}

export function plot(width,height,style,id) {
  const node = svg("svg",{viewBox:"0 0 "+width+" "+height,"font-family":style.font,
    "font-size":15,"font-weight":style.weight || 400,"text-anchor":"middle",fill:style.ink});
  node.append(svg("rect",{width,height,fill:style.background ?? style.bg}));
  if (style.custom) decorate(node,width,height,style,id);
  return node;
}

export function weekLabel(week,x,y,style) {
  const group = svg("g",{"data-week":week.key});
  group.append(svg("title",{},week.key+" · "+week.startDate+" – "+week.endDate),
    svg("text",{x,y,fill:style.weekInk ?? style.accent,"font-size":16,"font-weight":600},week.number));
  return group;
}
