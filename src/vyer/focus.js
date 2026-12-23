import { button, el, select } from "./index.js";

export function activityMatches(activities, {query = "", track, actor, priority}) {
  const term = query.trim().toLocaleLowerCase("sv");
  if (!term && !track && !actor && !priority) return null;
  return activities.filter(a =>
    (!term || a.title.toLocaleLowerCase("sv").includes(term)) &&
    (!track || a.trackIds.includes(track)) &&
    (!actor || a.actorIds.includes(actor)) &&
    (!priority || a.priority === priority));
}

export function focusControls(plan, priorities, filters, refresh) {
  const search = el("input",{type:"search",ariaLabel:"Sök aktivitet",placeholder:"Sök aktivitet",
    value:filters.query || "",oninput:event=>{
      filters.query = event.target.value;
      refresh();
    }});
  const entries = items => items.map(item=>[item.id,item.name]);
  const fields = [
    ["track","Spår",entries(plan.tracks)],
    ["actor","Aktör",entries(plan.actors)],
    ["priority","Prioritet",[...priorities]]
  ].map(([key,label,options])=>{
    if (!options.some(([id])=>id===filters[key])) filters[key] = "";
    return select("Filtrera på "+label.toLowerCase(),[["",label+" · Alla"],...options],
      filters[key],value=>{ filters[key] = value; refresh(); });
  });
  const count = el("output",{});
  const reset = button("Återställ urval",()=>{
    for (const key of Object.keys(filters)) delete filters[key];
    for (const field of [search,...fields]) field.value = "";
    refresh();
    search.focus();
  });
  return {node:el("div",{className:"focus-controls"},search,...fields,reset,count),count};
}

// Walk each direction independently: a sibling of a predecessor is not a successor.
export function focusIds(plan,id,mode) {
  const ids = new Set([id]);
  if (mode==="connected") {
    for (const [from,to] of [["fromId","toId"],["toId","fromId"]]) {
      const seen = new Set([id]);
      for (const current of seen) {
        for (const link of plan.dependencies) if (link[from]===current) seen.add(link[to]);
      }
      for (const key of seen) ids.add(key);
    }
  } else if (mode==="actors") {
    const actors = new Set(plan.activities.find(a=>a.id===id)?.actorIds);
    for (const a of plan.activities) if (a.actorIds.some(key=>actors.has(key))) ids.add(a.id);
  }
  return ids;
}

export function presentation(plan,canvas,results,state) {
  let hover, keyboard;
  const name = id=>plan.activities.find(a=>a.id===id).title;
  const cards = ()=>[...canvas.querySelectorAll("[data-number]")];
  const clear = button("Rensa fokus",()=>choose(null));
  const mode = select("Presentationsfokus",[["single","En aktivitet"],["connected","Samband"],
    ["actors","Gemensamma aktörer"]],state.mode,value=>{ state.mode=value; paint(); });
  function paint() {
    const active = hover || keyboard || state.selected;
    const ids = active && (active.link ? new Set([active.from,active.to]) : focusIds(plan,active.id,state.mode));
    clear.disabled = !state.selected;
    for (const node of [...canvas.querySelectorAll("[data-id],[data-from]"),...results.querySelectorAll("[data-id]")]) {
      const {id,from,to} = node.dataset;
      const lit = ids && (from ? ids.has(from) && ids.has(to) : ids.has(id));
      node.classList.toggle("spotlight",Boolean(lit));
      node.classList.toggle("dimmed",Boolean(ids && !lit));
      if (node.hasAttribute("tabindex") || node.matches("button")) {
        node.setAttribute("aria-pressed",String(Boolean(state.selected && (from ?
          state.selected.link===id : !state.selected.link && state.selected.id===id))));
      }
    }
  }
  function choose(next) {
    const old = state.selected;
    state.selected = old && next && old.id===next.id && old.link===next.link ? null : next;
    hover = keyboard = null;
    paint();
  }
  const activity = a=>choose({id:a.id});
  function bind() {
    hover = keyboard = null;
    for (const node of canvas.querySelectorAll("[data-number],[data-shared-id]")) {
      const a = plan.activities[Number(node.dataset.number)-1];
      node.dataset.id = node.dataset.sharedId ?? a.id;
      if (!a) continue;
      node.setAttribute("role","button");
      node.setAttribute("tabindex","0");
      node.setAttribute("aria-label",node.dataset.number+" · "+a.title+" · "+a.startDate+" – "+a.endDate);
    }
    for (const line of canvas.querySelectorAll("[marker-end]")) {
      const dep = line.dependency;
      if (!dep) continue;
      const hit = line.cloneNode(false);
      hit.removeAttribute("marker-end");
      hit.removeAttribute("stroke-dasharray");
      hit.setAttribute("stroke","transparent");
      hit.setAttribute("stroke-width",14);
      hit.setAttribute("pointer-events","stroke");
      const node = document.createElementNS(line.namespaceURI,"g");
      Object.assign(node.dataset,{id:dep.id,from:dep.fromId,to:dep.toId});
      // Put the large hit area below cards so it cannot steal a resize handle.
      const chart = line.ownerSVGElement;
      chart.insertBefore(node,chart.querySelector("[data-number]"));
      node.append(hit,line);
      const {id,from,to} = node.dataset;
      const link = {id,link:id,from,to};
      node.setAttribute("role","button");
      node.setAttribute("tabindex","0");
      node.setAttribute("aria-label",name(from)+" → "+name(to));
      node.onpointerenter = ()=>{ hover=link; paint(); };
      node.onpointerleave = ()=>{ hover=null; paint(); };
      node.onfocus = ()=>{ keyboard=link; paint(); };
      node.onblur = ()=>{ keyboard=null; paint(); };
      node.onclick = ()=>choose(link);
    }
    paint();
  }
  canvas.onclick = e=>{
    if (!state.exporting && !e.target.closest("[data-id],.month")) choose(null);
  };
  canvas.onkeydown = e=>{
    const node = e.target.closest("[data-id]");
    if (!node) return;
    if (e.key==="Enter" || e.key===" ") {
      e.preventDefault();
      node.dispatchEvent(new MouseEvent("click",{bubbles:true}));
    } else if (["ArrowRight","ArrowDown","ArrowLeft","ArrowUp"].includes(e.key)) {
      e.preventDefault();
      const ordered = cards().sort((a,b)=>a.dataset.number-b.dataset.number);
      const unique = ordered.filter((a,i)=>!i || a.dataset.id!==ordered[i-1].dataset.id);
      const index = unique.findIndex(a=>a.dataset.id===(node.dataset.from ?? node.dataset.id));
      const step = e.key==="ArrowRight" || e.key==="ArrowDown" ? 1 : -1;
      const next = unique[(index+step+unique.length)%unique.length];
      if (next) {
        next.focus();
        state.selected = null;
        choose({id:next.dataset.id});
      }
    }
  };
  return {activity,bind,paint,mode,clear,reset:()=>choose(null)};
}
