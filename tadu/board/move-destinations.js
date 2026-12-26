import { canChange } from "./can-change.js";

// The repositories a task of `repository` can move to, by key: those with a
// backlog of format 2 the page may change. None on a team board (`user` is
// who signed in), which proposes a change to one repository at a time.
export function moveDestinations(payload, repository) {
  if (payload?.user) {
    return [];
  }
  return (payload?.workspace?.repositories ?? [])
    .map(({ key }) => key)
    .filter((key) => key !== repository && payload.formats?.[key] === 2 && canChange(payload, key));
}
