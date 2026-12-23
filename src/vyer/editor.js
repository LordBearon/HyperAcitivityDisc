// Form fields live in the modal until the user confirms the complete edit.
import { actorWarningDetails, relationships } from "./links.js";
import { el, button, select } from "./index.js";
import { put } from "../plan/editor.js";
import { DEFAULT_ACTOR_SETTINGS, getActorSettings } from "../plan/schema.js";

export const actorModes = new Map([
  ["roles", "Roller (standard)"],
  ["roles-and-names", "Roller och namn"],
  ["free", "Fria namn"],
]);

const actorPlaceholders = {
  roles: "Ny aktör (roll)",
  "roles-and-names": "Ny aktör (roll · namn)",
  free: "Ny aktör (namn)",
};

function formDialog(title, fields, save) {
  const error = el("output",{role:"alert"});
  const dialog = el("dialog",{ariaLabel:title});
  const form = el("form",{},el("h2",{},title),...fields,error,
    el("div",{className:"row"},button("Avbryt",()=>dialog.close()),
      el("button",{type:"submit",className:"primary"},"Bekräfta")));
  form.onsubmit = event => {
    event.preventDefault();
    try { save(); dialog.close(); }
    catch (e) { error.textContent = e.message; }
  };
  dialog.append(form);
  document.getElementById("app").append(dialog);
  dialog.onclose = () => dialog.remove();
  dialog.showModal();
}

function field(title,input) {
  return el("label",{},title,input);
}

export function editName(plan, commit, collection, item) {
  const input = el("input",{value:item?.name ?? plan.meta.title,required:true});
  if (collection && !item) input.value = "";
  const heading = collection ? (collection==="tracks" ? "Spår" : "Aktör") : "Plannamn";
  formDialog(heading,[field("Namn",input)],()=>commit(d=>{
    if (!input.value.trim()) throw new Error("Ange ett namn.");
    if (!collection) d.meta.title = input.value;
    else put(d[collection],{id:crypto.randomUUID(),...item,name:input.value});
  }));
}

export function editActorSettings(plan, commit) {
  const current = getActorSettings(plan);
  const mode = select("Arbetssätt för aktörer",[...actorModes],current.mode,()=>{});
  const roles = el("textarea",{value:current.roles.join("\n"),rows:5});
  const reset = button("Återställ standard",()=>{
    mode.value = DEFAULT_ACTOR_SETTINGS.mode;
    roles.value = DEFAULT_ACTOR_SETTINGS.roles.join("\n");
  });
  const note = el("small",{},"Inställningen sparas i planen och följer med JSON-sparning. Återställning bevarar alla befintliga aktörer och aktörskopplingar.");
  formDialog("Aktörsinställningar",[
    field("Arbetssätt för aktörer",mode),
    field("Standardroller (en per rad)",roles),
    el("div",{className:"row"},reset),
    note,
  ],()=>commit(d=>{
    const parsedRoles = [...new Set(roles.value.split(/\r?\n/).map(s=>s.trim()).filter(Boolean))];
    if (mode.value !== "free" && !parsedRoles.length) {
      throw new Error("Ange minst en standardroll eller välj Fria namn.");
    }
    d.meta.actorSettings = { mode: mode.value, roles: parsedRoles };
  }));
}

export const priorities = new Map([["none","Ej angiven"],["high","Hög"],["normal","Normal"],["low","Låg"]]);

export function editActivity(plan, commit, view, activity) {
  const date = view.today.startsWith(String(view.year)+"-") ? view.today :
    String(view.year).padStart(4,"0")+"-01-01";
  const a = activity || {id:crypto.randomUUID(),title:"",trackIds:[plan.tracks[0].id],
    actorIds:[],startDate:date,endDate:date,priority:"none",notes:"",parentId:null};
  const title = el("input",{required:true,value:a.title});
  const start = el("input",{required:true,type:"date",value:a.startDate});
  const end = el("input",{required:true,type:"date",value:a.endDate});
  start.onchange = () => { if (end.value < start.value) end.value = start.value; };
  const notes = el("textarea",{value:a.notes});
  const choices = (items,selected) => items.map(({id,name})=>
    field(name,el("input",{type:"checkbox",value:id,checked:selected.includes(id)})));
  const tracks = choices(plan.tracks,a.trackIds);
  const actors = choices(plan.actors,a.actorIds);
  const selected = list => list.map(l=>l.lastChild).filter(x=>x.checked).map(x=>x.value);
  const actorSettings = getActorSettings(plan);
  const roleListId = "actor-roles-datalist";
  const addActor = el("input",{placeholder:actorPlaceholders[actorSettings.mode] || "Ny aktör"});
  const actorFieldsetChildren = [el("legend",{},"Aktörer · "+actorModes.get(actorSettings.mode)),...actors,addActor];
  if (actorSettings.mode !== "free" && actorSettings.roles.length) {
    addActor.setAttribute?.("list",roleListId);
    actorFieldsetChildren.push(el("datalist",{id:roleListId},...actorSettings.roles.map(r=>el("option",{value:r}))));
  }
  const actorFieldset = el("fieldset",{},...actorFieldsetChildren);
  actorFieldset.setAttribute?.("data-actor-mode",actorSettings.mode);
  const fields = [field("Aktivitet",title),el("div",{className:"row"},field("Start",start),field("Slut",end)),
    el("fieldset",{},el("legend",{},"Spår"),...tracks),
    actorFieldset,field("Anteckningar",notes)];
  const priority = select("Prioritet",[...priorities],a.priority,()=>{});
  const candidates = plan.activities.filter(x=>x.id!==a.id).map(x=>({
    id:x.id,name:(plan.activities.indexOf(x)+1)+" · "+x.title}));
  const predecessors = choices(candidates,plan.dependencies.filter(d=>d.toId===a.id).map(d=>d.fromId));
  const hasChildren = plan.activities.some(x=>x.parentId===a.id);
  const parents = plan.activities.flatMap((x,i)=>x.id!==a.id && !x.parentId
    ? [[x.id,(i+1)+" · "+x.title]] : []);
  const parent = select("Huvudaktivitet",[["","Ingen – fristående aktivitet"],...parents],
    a.parentId || "",()=>{});
  if (hasChildren) fields.push(el("small",{},"En aktivitet med egna delar kan inte bli delaktivitet."));
  else if (parents.length) fields.push(field("Huvudaktivitet",parent));
  fields.push(field("Prioritet",priority));
  if (predecessors.length) fields.push(el("fieldset",{},el("legend",{},"Föregångare"),...predecessors));
  for (const link of relationships(plan,a)) fields.push(el("small",{},link));
  for (const warning of actorWarningDetails(plan,view.actorWarnings).get(a.id) || []) fields.push(el("small",{},warning));
  formDialog(activity?"Redigera aktivitet":"Ny aktivitet",fields,()=>commit(d=>{
    if (!selected(tracks).length) throw new Error("Välj minst ett spår.");
    if (start.value>end.value) throw new Error("Slut måste vara på eller efter start.");
    const actorIds = selected(actors);
    if (addActor.value.trim()) {
      const id = crypto.randomUUID();
      d.actors.push({id,name:addActor.value});
      actorIds.push(id);
    }
    const before = selected(predecessors);
    d.dependencies = d.dependencies.filter(x=>x.toId!==a.id || before.includes(x.fromId));
    for (const fromId of before) {
      if (!d.dependencies.some(x=>x.toId===a.id && x.fromId===fromId)) {
        d.dependencies.push({id:crypto.randomUUID(),fromId,toId:a.id});
      }
    }
    put(d.activities,{...a,parentId:parent.value || null,priority:priority.value,title:title.value,notes:notes.value,startDate:start.value,
      endDate:end.value,trackIds:selected(tracks),actorIds});
  }));
}
