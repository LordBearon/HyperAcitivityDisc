import { wheel } from "../vyer/wheel.js";
import { gantt } from "../vyer/gantt.js";
import { layout, months, svg } from "../vyer/layout.js";

function measureTextWidth(style) {
  const ctx = document.createElement("canvas").getContext("2d");
  ctx.font = "16px " + style.font;
  return text => ctx.measureText(text).width;
}

function listNames(list, ids) {
  return (list || []).filter(item => (ids || []).includes(item.id)).map(item => item.name).join(", ");
}

function viewBoxSize(chart) {
  const raw = chart.getAttribute?.("viewBox") || chart.attrs?.viewBox;
  if (typeof raw === "string") {
    const parts = raw.trim().split(/\s+/).map(Number);
    if (parts.length === 4 && parts.every(Number.isFinite)) return { width: parts[2], height: parts[3] };
  }
  const box = chart.viewBox?.baseVal || {};
  return { width: Number(box.width) || 0, height: Number(box.height) || Number(box.width) || 0 };
}

export function ganttPeriodLabel(view, period) {
  if (view.span === "month") return (months[(view.ganttMonth || 1) - 1] || months[0]) + " " + view.year;
  if (view.span === "quarter") return "Kvartal " + (view.ganttQuarter || 1) + " " + view.year;
  if (view.span === "24") {
    const first = period ? Number(period.startDate.slice(0, 4)) : Math.min(view.year, 9998);
    return "24 månader " + first + "–" + (first + 1);
  }
  return "Helår " + view.year;
}

export function wheelPeriodLabel(view) {
  const label = view.month ? months[view.month-1] : view.quarter ? "Kvartal "+view.quarter : "Helår";
  return label+" "+view.year;
}

// Reuse the plotted geometry and append a printable, numbered key.
export function exportWheel(plan,view,style,lines) {
  if (view.compare) throw new Error("Välj ett år för export av årshjulet.");
  const snapshot = {...view,lines,actorFocus:"",mode:"Årshjul"};
  const chart = wheel(plan,snapshot,style);
  const {visible,tracks} = layout(plan,snapshot);
  const size = viewBoxSize(chart).width;
  const rows = visible.map(({a,number})=>({
    label:number+"   "+a.title,
    detail:[a.startDate+" – "+a.endDate,listNames(plan.tracks,a.trackIds),
      listNames(plan.actors,a.actorIds)].filter(Boolean).join(" · ")
  }));
  const widthOf = measureTextWidth(style);
  const col = Math.max(330,...rows.flatMap(r=>[r.label,r.detail]).map(s=>widthOf(s)+44));
  const per = Math.max(20,Math.floor(size/42));
  const actorOrder = snapshot.byActor
    ? "Aktörsspår utifrån och in · "+tracks.map(t=>t.track.name).join(" · ") : "";
  const chartY = actorOrder ? 72 : 50;
  const width = Math.max(size+col*Math.ceil(rows.length/per),widthOf(plan.meta.title || "")*2+60,
    widthOf(actorOrder)+48);
  const height = Math.max(size,Math.min(rows.length,per)*42)+chartY+14;
  const page = svg("svg",{width,height,viewBox:"0 0 "+width+" "+height,
    "font-family":style.font,"font-size":16,fill:style.ink});
  chart.removeAttribute("style");
  for (const [key,value] of Object.entries({width:size,height:size,y:chartY})) chart.setAttribute(key,value);
  page.append(svg("rect",{width,height,fill:style.background ?? style.bg}),
    svg("text",{x:24,y:35,"font-size":23,"font-weight":700},plan.meta.title || "Min plan"));
  if (actorOrder) page.append(svg("text",{x:24,y:57,fill:style.muted},actorOrder));
  page.append(chart);
  rows.forEach(({label,detail},i)=>{
    const x = size+14+Math.floor(i/per)*col, y = chartY+20+i%per*42;
    page.append(svg("text",{x,y},label),svg("text",{x,y:y+17,"font-size":13,fill:style.muted},detail));
  });
  return new XMLSerializer().serializeToString(page);
}

// Reuse the Gantt SVG geometry for the locked period and append a numbered key with dates, tracks and actors.
export function exportGantt(plan, view, style, lines) {
  const snapshot = { ...view, lines, mode: "Gantt" };
  const chart = gantt(plan, snapshot, style);
  const { period, visible } = layout(plan, snapshot);
  const { width: chartWidth, height: chartHeight } = viewBoxSize(chart);
  const heading = (plan.meta.title || "Min plan") + " · Gantt · " + ganttPeriodLabel(snapshot, period);
  const rows = visible.map(({ a, number }) => {
    const details = [a.startDate + " – " + a.endDate, listNames(plan.tracks, a.trackIds),
      listNames(plan.actors, a.actorIds)].filter(Boolean).join(" · ");
    return { label: number + "   " + a.title, detail: details };
  });
  const widthOf = measureTextWidth(style);
  const colWidth = Math.max(360, ...rows.flatMap(r => [r.label, r.detail]).map(s => widthOf(s) + 44));
  const width = Math.max(chartWidth, widthOf(heading) * 1.45 + 48, colWidth + 48);
  const cols = Math.max(1, Math.floor((width - 48) / colWidth));
  const keyRows = rows.length ? Math.ceil(rows.length / cols) : 0;
  const chartY = 56;
  const keyStartY = chartY + chartHeight + 34;
  const height = rows.length ? keyStartY + keyRows * 42 + 16 : chartY + chartHeight + 20;
  const page = svg("svg", {
    width, height, viewBox: "0 0 " + width + " " + height,
    "font-family": style.font, "font-size": 16, fill: style.ink,
  });
  chart.removeAttribute("style");
  for (const [key, value] of Object.entries({ x: 0, y: chartY, width: chartWidth, height: chartHeight })) {
    chart.setAttribute(key, value);
  }
  page.append(
    svg("rect", { width, height, fill: style.background ?? style.bg }),
    svg("text", { x: 24, y: 36, "font-size": 22, "font-weight": 700 }, heading),
    chart,
  );
  rows.forEach(({ label, detail }, i) => {
    const x = 24 + (i % cols) * colWidth;
    const y = keyStartY + Math.floor(i / cols) * 42;
    page.append(
      svg("text", { x, y }, label),
      svg("text", { x, y: y + 17, "font-size": 13, fill: style.muted }, detail),
    );
  });
  return new XMLSerializer().serializeToString(page);
}

// The activity table is a whole-plan presentation, independent of any plotted period,
// actor focus, collapsed hierarchy or multiple visual occurrences of an activity.
export function exportTable(plan, style) {
  const numbers = new Map(plan.activities.map((a, i) => [a.id, i + 1]));
  const headings = ["Nr", "Aktivitet", "Start", "Slut", "Spår", "Aktörer", "Del av"];
  const rows = plan.activities.map(a => ({
    id: a.id,
    cells: [
      String(numbers.get(a.id)), a.title, a.startDate, a.endDate,
      listNames(plan.tracks, a.trackIds), listNames(plan.actors, a.actorIds),
      a.parentId ? String(numbers.get(a.parentId)) : "",
    ],
  }));
  const measure = measureTextWidth(style);
  const widths = headings.map((heading, i) =>
    Math.ceil(Math.max(measure(heading) * 1.2, ...rows.map(row => measure(row.cells[i]))) + 32));
  const tableWidth = widths.reduce((sum, w) => sum + w, 0);
  const heading = (plan.meta.title || "Min plan") + " · Aktivitetstabell";
  const subtitle = "Hela planen · " + rows.length + " aktiviteter";
  const width = Math.max(tableWidth, measure(heading) * 1.6, measure(subtitle)) + 48;
  const headerY = 88, rowHeight = 38;
  const height = headerY + (1 + Math.max(rows.length, 1)) * rowHeight + 24;
  const page = svg("svg", { width, height, viewBox: "0 0 " + width + " " + height,
    "font-family": style.font, "font-size": 16, fill: style.ink });
  page.append(
    svg("rect", { width, height, fill: style.background ?? style.bg }),
    svg("text", { x: 24, y: 35, "font-size": 22, "font-weight": 700 }, heading),
    svg("text", { x: 24, y: 62, fill: style.muted }, subtitle),
  );
  function appendRow(cells, index, id) {
    const y = headerY + index * rowHeight;
    const group = svg("g", id === undefined ? {} : { "data-activity-id": id });
    group.append(svg("rect", { x: 24, y, width: tableWidth, height: rowHeight,
      fill: index % 2 === 0 ? style.band : style.bg, stroke: style.grid }));
    let x = 24;
    cells.forEach((value, i) => {
      if (i > 0) group.append(svg("line", { x1: x, y1: y, x2: x, y2: y + rowHeight, stroke: style.grid }));
      group.append(svg("text", { x: x + 16, y: y + 25, fill:index%2===0 ? style.bandInk : style.ink, "font-weight": index === 0 ? 700 : 400 }, value));
      x += widths[i];
    });
    page.append(group);
  }
  appendRow(headings, 0);
  rows.forEach((row, i) => appendRow(row.cells, i + 1, row.id));
  if (!rows.length) page.append(svg("text", { x: 40, y: headerY + rowHeight + 25 }, "Inga aktiviteter"));
  return new XMLSerializer().serializeToString(page);
}

/**
 * Export module entry point for HyperActivityDisc (ARK-001, ARK-005, BES-024).
 * All export pipelines run 100% locally without network access.
 */

export const EXPORT_FORMATS = Object.freeze(["svg", "pptx"]);

export function getExportCapabilities() {
  return {
    offlineOnly: true,
    formats: [...EXPORT_FORMATS],
  };
}

