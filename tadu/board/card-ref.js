// What names a card on the page: its key, or "repository:key", as the
// command line writes it, when another repository holds an item with the
// same key (see placeCards, which sets `ref` on those alone).
export function cardRef(card) {
  return card.ref ?? card.key;
}
