import { priorityRank } from "./priority-rank.js";

// Urgent first (see priorityRank).
export function comparePriority(a, b) {
  return priorityRank(a.priority) - priorityRank(b.priority);
}
