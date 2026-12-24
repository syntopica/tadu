import { watchBoard } from "./watch-board.js";

// Start watching the board (see watchBoard) once, as soon as it has something
// on screen: with the first load, or with the Reload that worked after it failed.
export function startWatch(store) {
  if (store.payload !== null && !store.watching) {
    store.watching = true;
    watchBoard(store);
  }
}
