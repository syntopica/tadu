# tadu: a commit that changes only the backlog runs tadu doctor instead of the rest of this hook.
if ! git diff --cached --quiet --no-renames -- .tadu TODO.md TODO_LOG.md TODO_HISTORY_INDEX.jsonl &&
  git diff --cached --quiet --no-renames -- . ':(exclude).tadu' ':(exclude)TODO.md' \
    ':(exclude)TODO_LOG.md' ':(exclude)TODO_HISTORY_INDEX.jsonl'; then
  exec tadu doctor .
fi
