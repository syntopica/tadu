import { cardPlace } from "./card-place.js";

// The payload's cards, each with its `place` resolved once per load. A card
// whose key another repository repeats gets a `ref` of its own (see cardRef).
export function placeCards(cards, index) {
  const holders = new Map();
  for (const card of cards) {
    holders.set(card.key, (holders.get(card.key) ?? new Set()).add(card.repository));
  }
  return cards.map((card) => ({
    ...card,
    ...(holders.get(card.key).size > 1 ? { ref: `${card.repository}:${card.key}` } : {}),
    place: cardPlace(card, index),
  }));
}
