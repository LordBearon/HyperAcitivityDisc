// Plan transactions. The caller owns the live reference and commits only on success.
import { validatePlanDocument } from "./schema.js";

export function editPlan(plan, change) {
  const draft = structuredClone(plan);
  change(draft);
  const result = validatePlanDocument(draft);
  if (!result.ok) {
    const { code, path } = result.errors[0];
    throw new Error(`Kontrollera uppgifterna (${path}, ${code}).`);
  }
  return result.value;
}

export function put(items, item) {
  const index = items.findIndex(x => x.id === item.id);
  if (index < 0) items.push(item);
  else items[index] = item;
}
