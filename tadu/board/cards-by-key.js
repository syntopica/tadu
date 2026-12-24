import { cardRef } from "./card-ref.js";

// The cards by key and by the name the page gives each (see cardRef). A key
// two repositories share finds the last of them, so a card on the page is
// looked up by its name.
export function cardsByKey(cards) {
  return new Map(cards.flatMap((card) => [[card.key, card], [cardRef(card), card]]));
}
