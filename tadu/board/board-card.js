import { cardBadges } from "./card-badges.js";
import { cardRef } from "./card-ref.js";
import { el } from "./el.js";
import { icon } from "./icon.js";
import { inlineTitle } from "./inline-title.js";
import { metaRow } from "./meta-row.js";

// One kanban card, which opens the detail panel: an element in the role of a
// button, focusable and pressed with Enter or Space, rather than a <button>,
// because Firefox never starts dragging a <button> (see dragCard). `shown`
// says which badges add anything the board does not already show (see
// shownBadges).
export function boardCard(card, selected, shown) {
  const node = el("div", "card");
  node.setAttribute("role", "button");
  node.tabIndex = 0;
  node.addEventListener("keydown", (event) => {
    if (event.target === node && (event.key === "Enter" || event.key === " ")) {
      event.preventDefault();
      node.click();
    }
  });
  node.dataset.key = cardRef(card);
  node.classList.toggle("selected", selected);
  const title = el("span", "card-title");
  title.title = card.title;
  title.append(inlineTitle(card.title));
  const head = el("span", "card-head");
  head.append(title);
  if (card.column === "done") {
    head.append(icon("done", "icon done-mark"));
  }
  node.append(head, metaRow(card));
  const badges = cardBadges(card, shown);
  if (badges.childElementCount > 0) {
    node.append(badges);
  }
  return node;
}
