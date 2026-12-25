#!/usr/bin/env bash
# tadu: classify a push or pull request as code=true|false and backlog=true|false.
backlog=(.tadu TODO.md TODO_LOG.md TODO_HISTORY_INDEX.jsonl)
outside=(.)
for path in "${backlog[@]}"; do outside+=(":(exclude)$path"); done
code=true
touched=true
# No usable base (a new branch, or history GitHub did not send): run everything.
if [ -n "${BASE//0/}" ] && git cat-file -e "$BASE^{commit}" 2>/dev/null; then
  git diff --quiet --no-renames "$BASE" HEAD -- "${outside[@]}" && code=false
  git diff --quiet --no-renames "$BASE" HEAD -- "${backlog[@]}" && touched=false
fi
echo "code=$code" >> "$GITHUB_OUTPUT"
echo "backlog=$touched" >> "$GITHUB_OUTPUT"
