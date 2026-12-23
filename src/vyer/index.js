import { profile, readable, contrast } from "../plan/styles.js";
/**
 * View module entry point for HyperActivityDisc (ARK-001, ARK-005, BES-028).
 * Owns offline-safe theme modes, Office-compatible font stacks, and view rendering.
 */

export const DEFAULT_THEME = "dark";
export const THEME_MODES = Object.freeze(["dark", "light"]);

export const FONT_BANK = Object.freeze([
  {
    id: "system-sans",
    label: "System Sans (Calibri / Segoe UI)",
    stack: '"Segoe UI", Calibri, Arial, Helvetica, sans-serif',
  },
  {
    id: "arial",
    label: "Arial / Helvetica",
    stack: 'Arial, Helvetica, "Liberation Sans", sans-serif',
  },
  {
    id: "georgia",
    label: "Georgia / Cambria",
    stack: 'Georgia, Cambria, "Times New Roman", serif',
  },
  {
    id: "consolas",
    label: "Consolas / Monospace",
    stack: 'Consolas, "Courier New", monospace',
  },
]);

export const palettes = new Map([
  ["default", ["Norrsken","#ac9aff","#5bdabb","#ffa47c","#8ccaff","#ff91c1","#ffc969","#79e395","#b6c4df","#e8a4ff","#69dce8"]],
  ["coast", ["Kust","#49d8cb","#89bfff","#a9da84","#ffcc82","#e88b8b"]],
  ["sunset", ["Solnedgång","#ff9f80","#fec971","#ff92b7","#dd94ff","#98aaff"]]
]);

export function el(tag, props, ...children) {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...children);
  return node;
}

export function button(text, onclick, className = "", title = text) {
  return el("button", {type:"button", onclick, className, title}, text);
}

export function select(title, entries, value, change) {
  const field = el("select", {title, ariaLabel:title},
    ...entries.map(([key,label]) => el("option", {value:key}, label)));
  field.value = value;
  field.onchange = () => change(field.value);
  return field;
}

export function standardStyle(presentation) {
  const dark = presentation.themeMode === "dark";
  const [, ...colors] = palettes.get(presentation.paletteId) || palettes.get("default");
  const entry = FONT_BANK.find(f=>f.id===presentation.fontId) || FONT_BANK[0];
  return {radius:10, gap:4, colors, family:entry.stack.split(",")[0].replaceAll('"',""),
    bg:dark ? "#12161f" : "#fafbfe", ink:dark ? "#eef1fa" : "#1c2638",
    muted:dark ? "#a3aec5" : "#465671", grid:dark ? "#323b50" : "#d5dbe6",
    band:dark ? "#1c2332" : "#edf1f8", accent:dark ? "#b3a2ff" : "#6342c9"};
}

export function appearance(presentation) {
  const standard = standardStyle(presentation);
  const {base="had",overrides={}} = presentation.style || {};
  const raw = {...profile(base,standard),...overrides};
  const {bg,band,ink,family,accent,warning,transparent,intensity} = raw;
  const custom = base!=="had" || Object.keys(overrides).length>0;
  const font = FONT_BANK.find(f=>f.stack.replaceAll('"',"").startsWith(family+","))?.stack ||
    '"'+family+'", Arial, sans-serif';
  const [stroke,shadow,opacity] = {soft:[2,3,.1],normal:[3,6,.2],max:[5,9,.31]}[intensity];
  const stageInk = readable(bg,ink);
  const bandInk = readable(band,ink);
  const alert = custom ? readable(bg,warning) : ink;
  const lineInk = custom ? readable(band,ink) : ink;
  return {...raw,custom,font,stroke,shadow,opacity,ink:stageInk,bandInk,
    muted:readable(bg,raw.muted),bandMuted:readable(band,raw.muted),
    background:transparent?"none":bg,accentInk:readable(accent),weekInk:readable(band,accent),
    marker:alert,cardMarker:custom?readable(band,warning):bandInk,lineInk,dependency:custom?readable(band,warning):"#f1745c",
    today:custom?readable(band,accent):"#ff7b71",
    numberInk:color=>readable(color,"#12161f"),
    edge:color=>contrast(color,band)<1.5 ? readable(color) : raw.grid};
}
