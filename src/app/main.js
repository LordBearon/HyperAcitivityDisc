import { bases } from "../plan/styles.js";
import { openStudio } from "../vyer/studio.js";
import { activityMatches, focusControls, presentation } from "../vyer/focus.js";
import { actorWarningDetails, relationships } from "../vyer/links.js";
import { actorModes, editActivity, editActorSettings, editName, priorities } from "../vyer/editor.js";
import { wheel } from "../vyer/wheel.js";
import { months } from "../vyer/layout.js";
import { gantt } from "../vyer/gantt.js";
import { exportGantt, exportTable, exportWheel, wheelPeriodLabel, ganttPeriodLabel } from "../export/index.js";
import { exportPptx } from "../export/pptx.js";
// Composition root. Only the session owns the current plan and view selection.
import { createEmptyPlan, getActorSettings, serializePlan } from "../plan/schema.js";
import { getLocalTodayIso } from "../plan/dates.js";
import { editPlan } from "../plan/editor.js";
import { el, button, select, appearance, FONT_BANK, palettes } from "../vyer/index.js";
import {
  createSessionStorageState,
  deleteLocalCopy,
  disableLocalAutoSave,
  download,
  enableLocalAutoSave,
  hasLocalCopy,
  readLocalCopy,
  replacement,
  writeLocalCopy,
} from "../lagring/index.js";

function staticImage(svg,alt) {
  return el("img",{alt,src:"data:image/svg+xml;charset=utf-8,"+encodeURIComponent(svg)});
}

// Preview uses the exact SVG, native table chunks and EMU bounds being written.
function slidePreview(slide,style) {
  const {heading,subtitle,width,height,margin,rect,svgText} = slide;
  const page = el("div",{className:"slide"});
  Object.assign(page.style,{aspectRatio:width+"/"+height,background:style.bg,color:style.ink,fontFamily:style.font});
  const title = el("div",{className:"slide-title"},el("strong",{},heading),el("div",{},subtitle));
  title.style.left = margin/width*100+"%";
  let content;
  if (svgText) content = staticImage(svgText,heading);
  else {
    content = el("table",{});
    for (const [i,cells] of [slide.headings,...slide.rows].entries()) {
      const row = el("tr",{});
      if (i%2===0) Object.assign(row.style,{background:style.band,color:style.bandInk || style.ink});
      cells.forEach((value,j)=>{
        const cell = el(i?"td":"th",{},value);
        cell.style.width = slide.colWidths[j]/rect.cx*100+"%";
        row.append(cell);
      });
      content.append(row);
    }
  }
  Object.assign(content.style,{position:"absolute",left:rect.x/width*100+"%",top:rect.y/height*100+"%",
    width:rect.cx/width*100+"%",height:rect.cy/height*100+"%"});
  page.append(title,content);
  return page;
}

export function mountApp(root) {
  const today = getLocalTodayIso();
  let plan = createEmptyPlan();
  let filters = {};
  let stage = {mode:"single"};
  let downloadPending = false;
  const storage = createSessionStorageState();
  let localOffer = hasLocalCopy().exists;
  let statusNote = "";
  const view = {showWeeks:false,collapsed:new Set(),span:"year",ganttMonth:1,ganttQuarter:1,year:Number(today.slice(0,4)), today, mode:"Årshjul", quarter:0, month:0, lines:true, actorWarnings:true};
  root.setAttribute("data-app","hyperactivitydisc");
  root.setAttribute("data-theme",plan.presentation.themeMode);
  root.textContent = "HyperActivityDisc · lokal lagring: av";

  function refreshDay() {
    const current = getLocalTodayIso();
    if (current!==view.today && !root.querySelector("dialog, :active")) show({today:current});
  }
  windowGuard();
  function windowGuard() {
    if (typeof window === "undefined") return;
    window.addEventListener("focus",refreshDay);
    document.addEventListener("visibilitychange",refreshDay);
    setInterval(refreshDay,10000);
    window.addEventListener("beforeunload",event=>{
      if (storage.hasUnsavedChanges) { event.preventDefault(); event.returnValue = true; }
    });
  }

  function openFile() {
    const input = el("input",{type:"file",accept:".json,application/json"});
    const original = plan;
    input.onchange = async () => {
      if (!input.files.length) return;
      try {
        const text = await input.files[0].text();
        if (plan !== original || root.querySelector("dialog")) return alert("Planen ändrades. Öppna filen igen.");
        const next = replacement(text,storage.hasUnsavedChanges,()=>confirm("Ersätt planen och förlora osparade ändringar?"));
        if (!next) return;
        plan = next;
        filters = {};
        stage = {mode:"single"};
        view.collapsed.clear();
        view.showWeeks = false;
        view.compare = false;
        view.span = "year";
        view.byActor = false;
        view.actorFocus = "";
        downloadPending = false;
        disableLocalAutoSave(storage);
        storage.knownRecord = undefined;
        storage.hasUnsavedChanges = false;
        storage.issue = "";
        localOffer = false;
        statusNote = "";
        show({year:Number((plan.activities[0]?.startDate || today).slice(0,4)),month:0,quarter:0});
      } catch (e) { alert(e.message); }
    };
    input.click();
  }

  function commit(change) {
    const previous = new Map(plan.activities.map(a=>[a.id,a.parentId]));
    plan = editPlan(plan, change);
    if (stage.selected?.link && !plan.dependencies.some(d=>d.id===stage.selected.link)) {
      stage.selected = null;
    }
    for (const a of plan.activities) {
      if (a.parentId && previous.get(a.id)!==a.parentId) view.collapsed.delete(a.parentId);
    }
    downloadPending = false;
    storage.hasUnsavedChanges = true;
    statusNote = "";
    if (storage.localAutoSaveEnabled) {
      const res = writeLocalCopy(storage, plan);
      if (!res.ok) {
        statusNote = res.issue === "conflict"
          ? "Konflikt i lokal kopia · Osparade ändringar (använd Spara JSON)"
          : "Lokal lagring otillgänglig · Osparade ändringar (använd Spara JSON)";
      }
    }
    render();
  }

  function show(settings) {
    Object.assign(view,settings);
    render();
  }

  let cancelDrag;
  function render(p = plan.presentation) {
    cancelDrag?.();
    view.today = getLocalTodayIso();
    const style = appearance(p);
    document.documentElement.dataset.theme = p.themeMode;
    root.dataset.theme = p.themeMode;
    root.style.fontFamily = style.font;
    const set = (key,value) => commit(d => { d.presentation[key] = value; });
    const dark = p.themeMode === "dark";
    const actions = el("div",{className:"row actions"});
    actions.append(button("Öppna JSON",openFile),button("Spara JSON",()=>{
      download(serializePlan(plan),"application/json","plan.json");
      // Browser downloads have no reliable completion event.
      downloadPending = storage.hasUnsavedChanges;
      render();
    }));
    const canExportWheel = view.mode==="Årshjul" && !view.compare;
    const canExportGantt = view.mode==="Gantt";
    const heading = canExportGantt ? "Gantt · "+ganttPeriodLabel(view) : "Årshjul · "+wheelPeriodLabel(view);
    const filename = canExportGantt ? "gantt.svg" : "årshjul.svg";
    const diagram = (lines,warnings)=>(canExportGantt ? exportGantt : exportWheel)(
      plan,{...view,actorWarnings:warnings},style,lines);
    function svgDialog(heading, filename, buildSvg, showDiagramOptions) {
      const dialog = el("dialog",{});
      const lines = el("input",{type:"checkbox",checked:view.lines});
      const actorWarnings = el("input",{type:"checkbox",checked:view.actorWarnings});
      const preview = el("div",{className:"svg-preview"});
      let image;
      dialog.className = "export-dialog";
      function update() {
        image = buildSvg(lines.checked,actorWarnings.checked);
        preview.replaceChildren(staticImage(image,heading));
      }
      dialog.onchange = update;
      update();
      dialog.append(el("h2",{},heading),preview);
      if (showDiagramOptions) dialog.append(
        el("label",{className:"row"},lines,"Visa samband i bilden"),
        el("label",{className:"row"},actorWarnings,"Visa aktörsvarningar i bilden"));
      dialog.append(el("div",{className:"row"},button("Avbryt",()=>dialog.close()),button("Hämta SVG",()=>{
        download(image,"image/svg+xml",filename);
        dialog.close();
      },"primary")));
      dialog.onclose = ()=>dialog.remove();
      root.append(dialog);
      dialog.showModal();
    }
    if (canExportWheel || canExportGantt) actions.append(button("Exportera SVG",()=>
      svgDialog(heading,filename,diagram,true)));
    actions.append(button("Exportera tabell (SVG)",()=>{
      const snapshot = plan;
      svgDialog("Aktivitetstabell · Hela planen", "aktivitetstabell.svg",
        ()=>exportTable(snapshot,style), false);
    }));
    actions.append(button("Exportera PowerPoint",()=>{
      const snapshot = plan;
      const dialog = el("dialog",{});
      const incWheel = el("input",{type:"checkbox",checked:!view.compare,disabled:view.compare});
      const incGantt = el("input",{type:"checkbox",checked:true});
      const incTable = el("input",{type:"checkbox",checked:true});
      const lines = el("input",{type:"checkbox",checked:view.lines});
      const actorWarnings = el("input",{type:"checkbox",checked:view.actorWarnings});
      const err = el("output",{role:"alert"});
      const deck = el("div",{className:"deck"});
      let bytes;
      dialog.className = "export-dialog";
      function update() {
        deck.replaceChildren();
        bytes = null;
        err.textContent = "";
        try {
          bytes = exportPptx(snapshot,view,style,{
            includeWheel:incWheel.checked,includeGantt:incGantt.checked,includeTable:incTable.checked,
            lines:lines.checked,actorWarnings:actorWarnings.checked,
            preview:slide=>deck.append(slidePreview(slide,style))
          });
        } catch (e) { err.textContent = e.message; }
      }
      dialog.onchange = update;
      update();
      dialog.append(
        el("h2",{},"Exportera PowerPoint (.pptx)"),
        el("label",{className:"row"},incWheel,view.compare?"Årshjul kräver ett år. Avsluta jämförelsen först.":"Inkludera årshjul"),
        el("label",{className:"row"},incGantt,"Inkludera Gantt"),
        el("label",{className:"row"},incTable,"Inkludera redigerbar aktivitetstabell (hela planen)"),
        el("label",{className:"row"},lines,"Visa samband i bilderna"),
        el("label",{className:"row"},actorWarnings,"Visa aktörsvarningar i bilderna"),
        err,deck,
        el("div",{className:"row"},
          button("Avbryt",()=>dialog.close()),
          button("Hämta PowerPoint",()=>{
            if (!bytes) return;
            download(bytes,"application/vnd.openxmlformats-officedocument.presentationml.presentation","plan.pptx");
            dialog.close();
          },"primary")),
      );
      dialog.onclose = ()=>dialog.remove();
      root.append(dialog);
      dialog.showModal();
    }));
    if (downloadPending) actions.append(button("Bekräfta sparad fil",()=>{
      storage.hasUnsavedChanges = false;
      downloadPending = false;
      statusNote = "";
      render();
    },"primary","Bekräfta först när du har kontrollerat att JSON-filen sparades"));
    const localToggle = button(storage.localAutoSaveEnabled ? "Lokal lagring: på" : "Lokal lagring: av",()=>{
      if (storage.localAutoSaveEnabled) {
        disableLocalAutoSave(storage);
        statusNote = "";
      } else {
        const res = enableLocalAutoSave(storage, plan, undefined, ()=>
          confirm("Det finns redan en lokal kopia i webbläsaren. Vill du ersätta den med aktuell plan?"));
        if (res.ok) {
          localOffer = false;
          statusNote = "";
        } else if (res.issue === "declined") {
          statusNote = "Befintlig lokal kopia behölls oförändrad. Använd Spara JSON för aktuell plan.";
        } else {
          statusNote = "Lokal lagring otillgänglig · Osparade ändringar (använd Spara JSON)";
        }
      }
      render();
    });
    localToggle.setAttribute?.("aria-pressed",String(storage.localAutoSaveEnabled));
    actions.append(localToggle);
    const header = el("header",{},el("strong",{className:"brand"},el("i",{}),"HyperActivityDisc"),
      actions, button(dark ? "☀ Ljust" : "☾ Mörkt",()=>set("themeMode",dark?"light":"dark")));
    const side = el("aside",{});
    const edit = a => editActivity(plan,commit,view,a);
    const addTrack = () => editName(plan,commit,"tracks");
    const {colors} = style;
    const addActivity = button("+ Ny aktivitet",()=>edit(),"primary");
    addActivity.disabled = !plan.tracks.length;
    side.append(button(plan.meta.title || "Min plan",()=>editName(plan,commit),"title","Ändra plannamn"),
      el("div",{className:"create-row"},button("+ Nytt spår",addTrack),addActivity));
    const actorSettings = getActorSettings(plan);
    for (const [key,label] of [["tracks","Spår"],["actors","Aktörer"]]) {
      const list = plan[key];
      const groupRow = el("div",{className:"row group"},label+" · "+list.length);
      if (key==="actors") groupRow.append(button("＋",()=>editName(plan,commit,key),"","Lägg till aktörer"),button("⚙",()=>editActorSettings(plan,commit),"","Aktörsinställningar"));
      side.append(groupRow);
      if (key==="actors") {
        const modeNote = el("small",{},"Arbetssätt · "+actorModes.get(actorSettings.mode));
        modeNote.setAttribute?.("data-actor-mode",actorSettings.mode);
        side.append(modeNote);
      }
      list.forEach((item,i)=>{
        const b = button(item.name,()=>editName(plan,commit,key,item),"item");
        if (key==="tracks") b.style.borderLeftColor = colors[i%colors.length];
        side.append(b);
      });
    }
    side.append(el("div",{className:"group"},"Aktiviteter · "+plan.activities.length));
    if (!plan.activities.length) side.append(el("small",{},plan.tracks.length ?
      "Lägg till en aktivitet för att se den i planen." : "Börja med ett spår, till exempel Kommunikation."));
    const actorWarnings = actorWarningDetails(plan,view.actorWarnings);
    const children = new Map();
    const numbers = new Map();
    plan.activities.forEach((a,i)=>{
      numbers.set(a.id,i+1);
      if (!a.parentId) return;
      if (!children.has(a.parentId)) children.set(a.parentId,[]);
      children.get(a.parentId).push(a);
    });
    const results = el("div",{});
    const controls = focusControls(plan,priorities,filters,refresh);
    if (plan.activities.length) side.append(controls.node,results);
    function appendActivity(a,filtered = false) {
      const i = numbers.get(a.id)-1;
      const b = button((i+1)+"  "+a.title,()=>focus.activity(a),"item activity");
      b.dataset.id = a.id;
      b.disabled = Boolean(stage.exporting);
      const names = (list,ids)=>list.filter(x=>ids.includes(x.id)).map(x=>x.name).join(", ");
      b.append(el("small",{},a.startDate+" – "+a.endDate),
        el("small",{},[names(plan.tracks,a.trackIds),names(plan.actors,a.actorIds)].filter(Boolean).join(" · ")));
      b.append(el("small",{},"Prioritet · "+priorities.get(a.priority)));
      for (const text of relationships(plan,a)) b.append(el("small",{},text));
      for (const text of actorWarnings.get(a.id) || []) {
        const note = el("small",{},style.custom ? style.symbol+" "+text : text);
        if (style.custom) note.style.color = style.cardMarker;
        b.append(note);
      }
      if (a.parentId) {
        b.classList.add("child");
        b.prepend(el("small",{},"↳ Del av "+numbers.get(a.parentId)));
      }
      if (style.custom) b.style.borderLeftColor = colors[plan.tracks.findIndex(t=>a.trackIds.includes(t.id))%colors.length];
      const pencil = button("✎",()=>edit(a),"edit-activity","Redigera aktivitet "+(i+1));
      pencil.setAttribute("aria-label",pencil.title);
      results.append(el("div",{className:"activity-row"},b,pencil));
      if (filtered) return;
      const parts = children.get(a.id);
      if (!parts) return;
      const hidden = view.collapsed.has(a.id);
      const toggle = button((hidden?"Visa":"Dölj")+" delaktiviteter ("+parts.length+")",()=>{
        if (hidden) view.collapsed.delete(a.id);
        else view.collapsed.add(a.id);
        render();
      },"part-toggle");
      toggle.setAttribute("aria-expanded",String(!hidden));
      results.append(toggle);
      if (!hidden) parts.forEach(part=>appendActivity(part));
    }
    const tabs = el("div",{className:"tabs"}, ...["Årshjul","Gantt"].map(mode =>
      button(mode,()=>show({mode,month:0}),view.mode===mode?"active":"")));
    const year = el("input",{type:"number",className:"year",ariaLabel:"År",min:1,max:9999,value:view.year});
    const go = n => show({year:Math.min(9999,Math.max(1,n)),month:0});
    year.onchange = () => Number.isInteger(+year.value) && year.value ? go(+year.value) : render();
    const toolbar = el("nav",{className:"row"},tabs,el("div",{className:"row years"},
      button("‹",()=>go(view.year-1),"","Föregående år"),year,button("›",()=>go(view.year+1),"","Nästa år")));
    toolbar.append(button(view.lines?"Dölj samband":"Visa samband",()=>show({lines:!view.lines})));
    const warningToggle = button(view.actorWarnings?"Dölj aktörsvarningar":"Visa aktörsvarningar",()=>show({actorWarnings:!view.actorWarnings}));
    warningToggle.setAttribute("aria-pressed",String(view.actorWarnings));
    const weeks = button(view.showWeeks?"Dölj veckonummer":"Visa veckonummer",()=>show({showWeeks:!view.showWeeks}));
    weeks.setAttribute("aria-pressed",String(view.showWeeks));
    toolbar.append(warningToggle,weeks);
    const canvas = el("section",{className:"canvas"});
    const focus = presentation(plan,canvas,results,stage);
    const modes = el("div",{className:"tabs"});
    for (const [label,exporting] of [["Presentation",false],["Exportläge",true]]) {
      const active = Boolean(stage.exporting)===exporting;
      const toggle = button(label,()=>{
        stage.exporting = exporting;
        render();
        root.querySelector(".view-modes .active").focus();
      },active?"active":"");
      toggle.setAttribute("aria-pressed",String(active));
      modes.append(toggle);
    }
    modes.classList.add("view-modes");
    toolbar.prepend(modes);
    if (!stage.exporting) toolbar.append(focus.mode,focus.clear);
    root.onkeydown = e=>{
      if (e.key==="Escape" && !stage.exporting && !cancelDrag && !document.querySelector("dialog")) {
        if (stage.selected) e.preventDefault(); // Keep a focused search field intact.
        focus.reset();
      }
    };
    canvas.style.setProperty("--highlight",style.accent);
    if (style.custom) {
      canvas.style.backgroundColor = style.bg;
      side.classList.add("styled-list");
      for (const [name,value] of Object.entries({base:style.bg,panel:style.bg,field:style.band,
        ink:style.ink,muted:style.muted,edge:style.grid,key:style.accent,on:style.accentInk,
        card:style.bandInk,detail:style.bandMuted,corner:style.radius+"px",space:style.gap+"px",
        line:style.outline+"px",weight:style.weight,shadow:style.pattern==="none"?"none":
          style.shadow+"px "+style.shadow+"px 0 "+style.grid})) side.style.setProperty("--"+name,value);
    }
    if (view.mode==="Årshjul") toolbar.append(button(view.compare?"Tillbaka till ett år":"Jämför två år",
      ()=>show({compare:!view.compare})));
    if (view.mode==="Årshjul" && !view.compare) {
      toolbar.append(select("Period",["Helår","Kvartal 1","Kvartal 2","Kvartal 3","Kvartal 4"]
        .map((x,i)=>[i,x]),view.quarter,v=>show({quarter:+v,month:0})));
      if (view.month) toolbar.append(button("Tillbaka",()=>show({month:0})));
      if (plan.actors.length) toolbar.append(button(view.byActor?"Visa spår":"Visa aktörsspår",
        ()=>show({byActor:!view.byActor,actorFocus:""})));
      if (view.byActor && !stage.exporting) {
        toolbar.append(select("Aktörsfokus",[["","Alla aktörer"],...plan.actors.map((a,i)=>
          [a.id,(i+1)+" · "+a.name])],view.actorFocus,actorFocus=>show({actorFocus})));
        side.prepend(el("small",{},"Aktörsspår utifrån och in · "+plan.actors.map((a,i)=>
          (i+1)+" "+a.name).join(" · ")+". Byt till spår för att dra."));
      }
    } else if (view.mode==="Gantt") {
      toolbar.append(select("Ganttperiod",[["month","Månad"],["quarter","Kvartal"],
        ["year","Helår"],["24","24 månader"]],view.span,span=>show({span})));
      if (view.span==="month") toolbar.append(select("Månad",months.map((name,i)=>[i+1,name]),
        view.ganttMonth,v=>show({ganttMonth:+v})));
      if (view.span==="quarter") toolbar.append(select("Kvartal",[1,2,3,4].map(q=>[q,"Kvartal "+q]),
        view.ganttQuarter,v=>show({ganttQuarter:+v})));
    }
    const overview = button(view.overview?"Lässtorlek":"Överblick",()=>show({overview:!view.overview}));
    // The canvas survives a temporary year change. Only commit publishes the new year.
    const dragView = {
      canvas,
      start(cancel) { cancelDrag = cancel; },
      turn(next) {
        year.value = next;
        draw({...view,collapsed:previousCollapsed,year:next},true);
      },
      finish(next) {
        cancelDrag = null;
        if (next) view.year = next;
        else if (+year.value!==view.year) {
          year.value = view.year;
          previousCollapsed = null;
          refresh();
        }
      }
    };
    function draw(chartView,turning=false) {
      canvas.replaceChildren();
      overview.remove();
      if (stage.exporting) {
        if (!canExportWheel && !canExportGantt) {
          canvas.append(el("p",{className:"preview-note"},"Jämförelsen kan inte exporteras. Välj Tillbaka till ett år."));
        } else {
          const image = diagram(view.lines,view.actorWarnings);
          canvas.append(el("div",{className:"preview-note row"},heading,
            button("Hämta visad SVG",()=>download(image,"image/svg+xml",filename),"primary")),
            staticImage(image,heading));
        }
        return;
      }
      if (view.mode==="Årshjul" && view.compare) {
        canvas.classList.add("comparison");
        const first = Math.min(view.year,9998);
        for (const year of [first,first+1]) {
          const chart = wheel(plan,{...chartView,year,month:0,quarter:0},style,focus.activity);
          const marker = chart.querySelector("marker");
          if (marker) {
            marker.id = "arrow-"+year;
            for (const line of chart.querySelectorAll("[marker-end]")) {
              line.setAttribute("marker-end","url(#"+marker.id+")");
            }
          }
          canvas.append(chart);
        }
      } else if (view.mode==="Årshjul") {
        const chart = wheel(plan,chartView,style,focus.activity,show,commit,dragView);
        canvas.append(chart);
        if (chart.dataset.dense) {
          toolbar.append(overview);
          if (!turning && !view.overview) requestAnimationFrame(()=>{
            const label = chart.querySelector("[data-number] text");
            if (!label || !canvas.isConnected) return;
            const box = label.getBoundingClientRect();
            const area = canvas.getBoundingClientRect();
            canvas.scrollTo(box.x-area.x-area.width/2,box.y-area.y-area.height/2);
          });
        }
      } else {
        canvas.append(gantt(plan,chartView,style,focus.activity,commit));
      }
      focus.bind();
    }
    let previousCollapsed;
    function refresh() {
      const matches = activityMatches(plan.activities,filters);
      const collapsed = new Set(view.collapsed);
      results.replaceChildren();
      if (matches) {
        controls.count.textContent = matches.length
          ? matches.length+" av "+plan.activities.length+" aktiviteter"
          : "0 träffar. Ändra sökningen eller återställ urvalet.";
        for (const activity of matches) {
          collapsed.delete(activity.parentId);
          appendActivity(activity,true);
        }
      } else {
        controls.count.textContent = "";
        for (const activity of plan.activities) if (!activity.parentId) appendActivity(activity);
      }
      // Only the on-screen diagram temporarily expands matching children.
      if (!previousCollapsed || previousCollapsed.size!==collapsed.size ||
          [...collapsed].some(id=>!previousCollapsed.has(id))) {
        draw({...view,collapsed});
        previousCollapsed = collapsed;
      }
      if (stage.exporting) return;
      focus.paint();
      const ids = matches && new Set(matches.map(a=>a.id));
      for (const node of canvas.querySelectorAll("[data-number],[data-shared-id]")) {
        const id = node.dataset.sharedId ?? plan.activities[Number(node.dataset.number)-1].id;
        node.classList.toggle("subdued",Boolean(ids && !ids.has(id)));
      }
    }
    refresh();
    const statusText = statusNote || (storage.localAutoSaveEnabled && !storage.hasUnsavedChanges
      ? "Lokal lagring: på (sparad)"
      : (storage.hasUnsavedChanges ? "Osparade ändringar" : "Lokal plan"));
    const footer = el("footer",{className:"row"},
      button("Stilverkstad",()=>openStudio(p,render,value=>commit(d=>{
        if (value) d.presentation.style = value;
        else delete d.presentation.style;
      })),"studio-open"),
      ...(style.custom ? [el("strong",{},bases.find(([id])=>id===p.style.base)[1])] : [
        select("Typsnitt",FONT_BANK.map(f=>[f.id,f.label]),p.fontId,v=>set("fontId",v)),
        select("Palett",[...palettes].map(([key,[name]])=>[key,name]),p.paletteId,v=>set("paletteId",v))]),
      el("small",{"data-storage-status":storage.issue || (storage.localAutoSaveEnabled?"on":"off")},statusText));
    if (localOffer) {
      const offer = el("div",{className:"row"},
        el("small",{},"En lokal kopia finns i den här webbläsaren."),
        button("Öppna lokal kopia",()=>{
          const res = readLocalCopy();
          if (res.status === "ok") {
            if (storage.hasUnsavedChanges && !confirm("Ersätt planen och förlora osparade ändringar?")) return;
            plan = res.plan;
            filters = {};
            stage = {mode:"single"};
            view.collapsed.clear();
            view.showWeeks = false;
            view.compare = false;
            view.span = "year";
            view.byActor = false;
            view.actorFocus = "";
            downloadPending = false;
            disableLocalAutoSave(storage);
            storage.knownRecord = res.record;
            storage.hasUnsavedChanges = false;
            storage.issue = "";
            localOffer = false;
            statusNote = "";
            show({year:Number((plan.activities[0]?.startDate || today).slice(0,4)),month:0,quarter:0});
          } else {
            localOffer = false;
            disableLocalAutoSave(storage);
            statusNote = "Den lokala kopian kunde inte läsas. Planen är oförändrad; använd Öppna JSON.";
            render();
          }
        },"primary"),
        button("Radera lokal kopia",()=>{
          const res = deleteLocalCopy(storage);
          if (res.ok) {
            localOffer = false;
            statusNote = "Lokal kopia raderad.";
          } else {
            statusNote = "Kunde inte radera lokal kopia (lagring otillgänglig).";
          }
          render();
        }));
      offer.setAttribute?.("data-local-copy-offer","true");
      side.prepend(offer);
    }
    const scroll = root.querySelector("aside")?.scrollTop || 0;
    root.replaceChildren(header,el("div",{className:"workspace"},side,
      el("article",{},toolbar,canvas,footer)));
    side.scrollTop = scroll;
  }

  if (root.replaceChildren) render();
}

if (typeof document !== "undefined") mountApp(document.getElementById("app"));
