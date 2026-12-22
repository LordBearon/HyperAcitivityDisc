// Shared projection. Keep original IDs, indices and dates when clipping.
import { getMonthPeriod, getQuarterPeriod, getYearPeriod, clipIntervalToPeriod, toEpochDay, inclusiveDayCount } from "../plan/dates.js";

export const months = "Jan Feb Mar Apr Maj Jun Jul Aug Sep Okt Nov Dec".split(" ");

export function layout(plan,view) {
  const {year,month,quarter,mode} = view;
  const period = mode==="Gantt" ? getYearPeriod(year) : month ? getMonthPeriod(year,month) :
    quarter ? getQuarterPeriod(year,quarter) : getYearPeriod(year);
  const count = inclusiveDayCount(period.startDate,period.endDate);
  const position = date => (toEpochDay(date)-toEpochDay(period.startDate))/count;
  const ticks = months.flatMap((name,i)=>{
    const part = getMonthPeriod(year,i+1);
    return part.startDate < period.startDate || part.startDate > period.endDate ? [] :
      [{name,month:i+1,start:position(part.startDate),end:position(part.endDate)+1/count}];
  });
  const visible = plan.activities.flatMap((a,i)=>{
    const clip = clipIntervalToPeriod(a,period);
    return clip ? [{a,number:i+1,start:position(clip.clippedStart),end:position(clip.clippedEnd)+1/count,...clip}] : [];
  });
  let rows = 0;
  const tracks = plan.tracks.map((track,index)=>({track,index})).sort((a,b)=>a.track.order-b.track.order);
  for (const t of tracks) {
    t.first = rows;
    const ends = [];
    const firstCenters = [];
    t.items = visible.filter(x=>x.a.trackIds.includes(t.track.id)).sort((a,b)=>a.start-b.start)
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
    rows += t.size;
  }
  return {period,count,position,ticks,tracks,visible,rows,today:position(view.today)};
}

export function svg(tag,attrs={},text) {
  const node = document.createElementNS("http://www.w3.org/2000/svg",tag);
  for (const [key,value] of Object.entries(attrs)) node.setAttribute(key,value);
  if (text!==undefined) node.textContent = text;
  return node;
}

export function plot(width,height,style) {
  const node = svg("svg",{viewBox:"0 0 "+width+" "+height,"font-family":style.font,
    "font-size":15,"text-anchor":"middle",fill:style.ink});
  node.append(svg("rect",{width,height,fill:style.bg}));
  return node;
}
