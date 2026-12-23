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
