import { bases, choices, limits, profile, withPart, parts } from "../plan/styles.js";
import { button, el, select, standardStyle } from "./index.js";

const sections = [["scene","Scen"],["surface","Aktivitetsytor"],["type","Typografi"],
  ["tracks","Spårfärger"],["accent","Accent"],["warning","Varningar"]];
const labels = {
  bg:"Bakgrund",band:"Spåryta",transparent:"Transparent diagramuttag",frame:"Inramning",
  pattern:"Mönster",intensity:"Grafisk tyngd",radius:"Hörnradie",gap:"Mellanrum",
  outline:"Kantbredd",grid:"Linjer och kanter",family:"Typsnitt",weight:"Textvikt",
  ink:"Text",muted:"Sekundär text",accent:"Accentfärg",warning:"Varningsfärg",symbol:"Symbol"
};
const names = {none:"Ingen",editorial:"Redaktionell",hud:"Hörn",tactical:"Taktisk",
  "top-band":"Övre band",dots:"Prickraster",burst:"Solstrålar",mix:"Sol och raster",
  soft:"Lätt",normal:"Normal",max:"Kraftig"};

export function openStudio(presentation,preview,apply) {
  const standard = standardStyle(presentation);
  let draft = structuredClone(presentation.style || {base:"had",overrides:{}});
  let part = "scene";
  let accepted = false;
  const dialog = el("dialog",{className:"studio",ariaLabel:"Stilverkstad"});
  const values = ()=>({...profile(draft.base,standard),...draft.overrides});
  const update = ()=>preview({...presentation,style:draft});
  const field = (text,input)=>el("label",{},text,input);
  const section = el("div",{className:"studio-fields"});
  const swatches = el("div",{className:"studio-swatches",ariaHidden:"true"});
  function paint() {
    swatches.replaceChildren(...values().colors.map(color=>{
      const swatch = el("span",{});
      swatch.style.backgroundColor = color;
      return swatch;
    }));
    update();
  }
  function control(key,value,title,change) {
    if (choices[key]) return select(title,choices[key].map(v=>[v,names[v] || v]),value,change);
    if (key==="transparent") return el("input",{type:"checkbox",checked:value,onchange:e=>change(e.target.checked)});
    if (limits[key]) {
      const [min,max] = limits[key];
      const output = el("output",{},String(value));
      return el("div",{className:"row"},el("input",{type:"range",ariaLabel:title,min,max,
        value,step:key==="weight"?100:1,oninput:e=>{
          output.textContent = e.target.value;
          change(Number(e.target.value));
        }}),output);
    }
    return el("input",{type:"color",ariaLabel:title,value,oninput:e=>change(e.target.value)});
  }
  function showFields() {
    const current = values();
    section.replaceChildren();
    for (const key of parts[part]) {
      if (key==="colors") {
        const grid = el("div",{className:"track-colors"});
        current.colors.forEach((color,i)=>{
          const label = "Spår "+(i+1);
          grid.append(field(label,control(key,color,label,value=>{
            const colors = [...values().colors];
            colors[i] = value;
            draft.overrides.colors = colors;
            paint();
          })));
        });
        section.append(grid);
      } else {
        section.append(field(labels[key],control(key,current[key],labels[key],value=>{
          draft.overrides[key] = value;
          paint();
        })));
      }
    }
  }
  function reset(base) {
    draft = {base,overrides:{}};
    showFields();
    paint();
  }
  const source = select("Låna från",bases,"had",()=>{});
  const borrow = button("Låna del",()=>{
    draft = withPart(draft,part,profile(source.value,standard));
    showFields();
    paint();
  });
  const undo = button("Återställ del",()=>{
    draft = withPart(draft,part);
    showFields();
    paint();
  });
  dialog.append(el("h2",{},"Stilverkstad"),
    field("Basstil",select("Basstil",bases,draft.base,reset)),swatches,
    field("Stildel",select("Stildel",sections,part,value=>{part=value;showFields();})),
    el("div",{className:"studio-source"},field("Låna från",source),borrow),
    section,el("small",{},"Textkontrast anpassas automatiskt. Stilen sparas med planfilen. Transparenta diagram visas här mot vald bakgrund."),
    el("div",{className:"row"},undo,button("Återställ basstil",()=>reset(draft.base))),
    el("div",{className:"row studio-actions"},button("Avbryt",()=>dialog.close()),
      button("Använd stil",()=>{
        apply(draft.base==="had" && !Object.keys(draft.overrides).length ? null : draft);
        accepted = true;
        dialog.close();
      },"primary")));
  dialog.onclose = ()=>{
    dialog.remove();
    if (!accepted) preview(presentation);
    document.querySelector(".studio-open").focus();
  };
  document.body.append(dialog);
  showFields();
  paint();
  dialog.showModal();
}
