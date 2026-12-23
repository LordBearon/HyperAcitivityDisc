// Adapted from Statusljus 17d6646 (themes, color, relations-and-style).
// ID, name, type, scene, card, ink, accent, status colors, corners, frame, border, muted.
const presets = [
  ["obsidian-gold","Obsidian Direktionsrum","Segoe UI","#0B0D11","#151A23","#F3F5F9","#D8B46A","#2ED47A","#F2B84B","#F05454","rounded","none","#2F394B","#A7B2C3"],
  ["spearhead-tactical","Taktisk Spearhead","Bahnschrift","#101411","#181E1A","#F6F8F6","#F59E0B","#4ADE80","#FBBF24","#F87171","sharp","tactical","#364339","#B5C2B7"],
  ["cyber-yellow","Signal Blueprint","Consolas","#F3E600","#101215","#F9FAFB","#0B0D10","#22E568","#FACC15","#FF4D4D","chamfer","hud","#090A0C","#D1D5DB"],
  ["night-ops","Night Ops Trajectory","Trebuchet MS","#081014","#101E25","#EEF7FA","#EAB308","#22C55E","#FACC15","#F43F5E","rounded","hud","#233D4A","#9AB8C4"],
  ["escalation-phase","Eskalering Kolumn","Bahnschrift","#151318","#211E27","#F6F3EC","#EDE6D6","#2DD4BF","#FACC15","#FB7185","rounded","tactical","#3E3847","#C2BBB0"],
  ["nordic-editorial","Nordisk Redaktionell","Georgia","#F4F1EA","#FFFFFF","#15181E","#9A5822","#15803D","#B45309","#B91C1C","sharp","editorial","#D5CEC0","#4E5561"],
  ["transparent-dark-text","Transparent Mörk text","Segoe UI","#FFFFFF","#FFFFFF","#0F172A","#9A6728","#15803D","#CA8A04","#DC2626","rounded","none","#CBD5E1","#475569"],
  ["transparent-light-text","Transparent Ljus text","Segoe UI","#0B0D11","#151A23","#F8FAFC","#D8B46A","#2ED47A","#F2B84B","#F05454","rounded","none","#3B475E","#CBD5E1"],
  ["swiss","Swiss","Segoe UI","#FFFFFF","#FFFFFF","#111111","#E30613","#15803D","#A35205","#C21729","sharp","none","#111111","#5A5A5A"],
  ["neubrutalism","Neubrutalism","Segoe UI","#FFF3D6","#FFFFFF","#16130E","#DE3D13","#177344","#A15B00","#BB2737","rounded","none","#16130E","#5D5643"],
  ["synthwave","Synthwave","Trebuchet MS","#170B31","#241349","#FDEFFF","#FF2E88","#55E6B0","#FFC400","#FF687D","rounded","none","#7550A0","#BCA9DE"],
  ["wabi-sabi","Wabi-sabi","Georgia","#E9E1D1","#F5F0E4","#33302A","#B0512B","#426649","#8C5D13","#9E392E","rounded","none","#C6B99E","#635B4E"],
  ["avesta-kommun","Avesta kommun","Arial","#FFFFFF","#F6F8F9","#1A1A1A","#006871","#006871","#945B00","#99042E","sharp","top-band","#B9C8CE","#46535A"],
  ["comic-arcade","Seriearkad","Arial","#BEB0FA","#FFF8E9","#181426","#FFCF28","#0A785B","#A14A00","#C21656","rounded","none","#181426","#4B425E"]
];

export const bases = [["had","HyperActivityDisc"],...presets.map(([id,name])=>[id,name])];
export const parts = {
  scene:["bg","band","transparent","frame","pattern","intensity"],
  surface:["radius","gap","outline","grid"],
  type:["family","weight","ink","muted"],
  tracks:["colors"],
  accent:["accent"],
  warning:["warning","symbol"]
};
export const choices = {
  family:["Segoe UI","Arial","Georgia","Consolas","Bahnschrift","Trebuchet MS"],
  frame:["none","editorial","hud","top-band","tactical"],
  pattern:["none","dots","burst","mix"],
  intensity:["soft","normal","max"],
  symbol:["◆","▲","●","!"]
};
export const limits = {radius:[0,14],gap:[1,7],outline:[0,5],weight:[400,800]};
const isColor = value=>typeof value==="string" && /^#[0-9a-f]{6}$/i.test(value);
const record = value=>value!==null && typeof value==="object" && !Array.isArray(value);

export function validStyle(value) {
  if (!record(value) || !bases.some(([id])=>id===value.base) ||
      Object.keys(value).some(k=>k!=="base" && k!=="overrides") || !record(value.overrides)) return false;
  return Object.entries(value.overrides).every(([key,v])=>{
    if (!Object.values(parts).some(keys=>keys.includes(key))) return false;
    if (key==="colors") return Array.isArray(v) && v.length>=1 && v.length<=10 && v.every(isColor);
    if (key==="transparent") return typeof v==="boolean";
    if (choices[key]) return choices[key].includes(v);
    if (limits[key]) return Number.isInteger(v) && v>=limits[key][0] && v<=limits[key][1];
    return isColor(v);
  });
}

function luminance(hex) {
  const [r,g,b] = hex.slice(1).match(/../g).map(pair=>{
    const v = parseInt(pair,16)/255;
    return v<=.04045 ? v/12.92 : ((v+.055)/1.055)**2.4;
  });
  return .2126*r+.7152*g+.0722*b;
}
export function contrast(a,b) {
  const x = luminance(a)+.05, y = luminance(b)+.05;
  return Math.max(x/y,y/x);
}
export function readable(bg,preferred) {
  if (preferred && contrast(bg,preferred)>=4.5) return preferred;
  return contrast(bg,"#ffffff")>contrast(bg,"#000000") ? "#ffffff" : "#000000";
}

export function profile(id,standard) {
  if (id==="had") return {...standard,outline:0,frame:"none",transparent:false,pattern:"none",
    intensity:"normal",weight:400,warning:standard.ink,symbol:"◆"};
  const [, ,family,bg,band,ink,accent,green,yellow,red,corner,frame,grid,muted] = presets.find(row=>row[0]===id);
  const arcade = id==="comic-arcade", bold = id==="neubrutalism";
  const tones = arcade ? [accent,"#5BE6F4","#FF98BF",green,red] :
    [accent,green===accent?ink:green,yellow,red,muted];
  // Five companion tones keep ten tracks distinct in the original palette.
  const colors = tones.concat(tones.map(hex=>{
    const target = luminance(hex)>.4 ? 0 : 255;
    return "#"+hex.slice(1).match(/../g).map(pair=>
      Math.round(parseInt(pair,16)*.62+target*.38).toString(16).padStart(2,"0")).join("");
  }));
  return {family,bg,band,ink,accent,grid,muted,colors,frame,warning:red,
    symbol:arcade?"!":frame==="tactical"?"▲":"◆",transparent:id.startsWith("transparent-"),
    pattern:arcade?"mix":"none",intensity:"normal",weight:arcade||bold?700:400,
    radius:corner==="sharp"?0:corner==="chamfer"||bold?3:id==="wabi-sabi"?14:10,
    outline:arcade||bold?3:corner==="sharp"?1:0,gap:arcade||bold?6:4};
}

// Capture values, not a live link to another preset. Omit them to inherit the base again.
export function withPart(style,part,source) {
  const overrides = {...style.overrides};
  for (const key of parts[part]) {
    if (source) overrides[key] = structuredClone(source[key]);
    else delete overrides[key];
  }
  return {base:style.base,overrides};
}
