// Put a newly drawn board in place of the one shown. Each column scrolls by
// itself: when the new board shows the same choice of cards (`choice`), as
// after a reload or a click on a card, every column and the board stay where
// they were.
export function replaceBoard(content, board, choice) {
  board.shownChoice = choice;
  const before = content.querySelector(".board");
  const kept = before?.shownChoice === choice ? before : null;
  const left = kept?.scrollLeft ?? 0;
  const tops = new Map(
    [...(kept?.children ?? [])].map((column) => [column.dataset.column, column.querySelector(".column-cards").scrollTop]),
  );
  content.replaceChildren(board);
  if (kept !== null) {
    board.scrollLeft = left;
    for (const column of board.children) {
      column.querySelector(".column-cards").scrollTop = tops.get(column.dataset.column) ?? 0;
    }
  }
}
