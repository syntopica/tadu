// Sort rank of a priority: urgent first, untriaged between
// high and normal, no priority last.
export function priorityRank(priority) {
  return { urgent: 0, high: 1, untriaged: 2, normal: 3, low: 4 }[priority] ?? 5;
}
