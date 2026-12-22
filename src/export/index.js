import { wheel } from "../vyer/wheel.js";
import { layout, svg } from "../vyer/layout.js";

// Reuse the plotted geometry and append a printable, numbered key.
export function exportWheel(plan,view,style,lines) {
  const snapshot = {...view,lines,month:0,mode:"Årshjul"};
  const chart = wheel(plan,snapshot,style);
  const {visible} = layout(plan,snapshot);
  const size = chart.viewBox.baseVal.width;
  const rows = visible.map(({a,number})=>({
    label:number+"   "+a.title,
    detail:a.startDate+" – "+a.endDate+" · "+plan.tracks.filter(t=>a.trackIds.includes(t.id)).map(t=>t.name).join(", ")
  }));
  const measure = document.createElement("canvas").getContext("2d");
  measure.font = "16px "+style.font;
  const col = Math.max(330,...rows.flatMap(r=>[r.label,r.detail]).map(s=>measure.measureText(s).width+44));
  const per = Math.max(20,Math.floor(size/42));
  const width = Math.max(size+col*Math.ceil(rows.length/per),measure.measureText(plan.meta.title).width*2+60);
  const height = Math.max(size,Math.min(rows.length,per)*42)+64;
  const page = svg("svg",{width,height,viewBox:"0 0 "+width+" "+height,
    "font-family":style.font,"font-size":16,fill:style.ink});
  chart.removeAttribute("style");
  for (const [key,value] of Object.entries({width:size,height:size,y:50})) chart.setAttribute(key,value);
  page.append(svg("rect",{width,height,fill:style.bg}),
    svg("text",{x:24,y:35,"font-size":23,"font-weight":700},plan.meta.title || "Min plan"),chart);
  rows.forEach(({label,detail},i)=>{
    const x = size+14+Math.floor(i/per)*col, y = 70+i%per*42;
    page.append(svg("text",{x,y},label),svg("text",{x,y:y+17,"font-size":13,fill:style.muted},detail));
  });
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
