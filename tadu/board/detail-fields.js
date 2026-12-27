import { avatar } from "./avatar.js";
import { COLUMN_TITLES } from "./column-titles.js";
import { detailField } from "./detail-field.js";
import { el } from "./el.js";
import { KIND_TITLES } from "./kind-titles.js";
import { PRIORITY_TITLES } from "./priority-titles.js";
import { relationLabel } from "./relation-label.js";

// The fields grid: where the item stands and belongs (company, project,
// repository and relations such as a client), who holds it, what it is
// tagged with.
export function detailFields(card) {
  const none = "—";
  const left = el("dl", "fields");
  const state = el("span", `state-inline state-${card.column}`);
  state.append(el("span", "dot"), el("span", "", COLUMN_TITLES[card.column] ?? card.column));
  const relations = card.place.relations.map((relation) =>
    el("span", "tag org", relationLabel(relation)),
  );
  left.append(
    ...detailField("State", "", [state]),
    ...detailField("Company", "building", card.place.company || none),
    ...detailField("Project", "folder", card.place.project || none),
    ...detailField("Repository", "repo", card.repository),
    ...detailField("Relations", "users", relations.length > 0 ? relations : none),
  );
  const right = el("dl", "fields");
  const people = card.assignees.map((person) => {
    const holder = el("span", "person");
    holder.append(avatar(person), el("span", "", person));
    return holder;
  });
  const labels = card.labels.map((label) => el("span", "tag", label));
  // A task (format 2) has no Kind, Check on or Not before: its own fields follow the grid.
  const item = !card.path.endsWith(".json");
  right.append(
    ...detailField("Assignees", "user", people.length > 0 ? people : none),
    ...detailField("Priority", "", PRIORITY_TITLES[card.priority] ?? none),
    ...(item ? detailField("Kind", "", KIND_TITLES[card.kind] ?? none) : []),
    ...detailField("Labels", "tag", labels.length > 0 ? labels : none),
    ...detailField("Due", "calendar", card.due ?? none),
    ...(item ? detailField("Check on", "clock", card.check_on ?? none) : []),
    ...(item ? detailField("Not before", "calendar", card.defer_until ?? none) : []),
  );
  const grid = el("div", "fields-grid");
  grid.append(left, right);
  return grid;
}
