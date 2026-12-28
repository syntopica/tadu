---
name: tadu-create
description:
  Builds a tadu backlog from the accessible coding-agent conversation history
  into TODO.md and TODO_LOG.md (format 1) or one JSON file per task under .tadu/
  (format 2), plus the history index. Trigger when a repository
  has no usable backlog and the work is to audit past conversations, recovering
  every unfinished task, blocker, decision and milestone they contain. Do not
  use for implementing the recovered work, for executing an existing backlog
  (that is tadu-work), or for summarizing a single conversation.
allowed-tools: Read, Grep, Glob, Edit, Write, Bash, TodoWrite, Task
argument-hint: [repository-or-scope]
---

## Rules

- Discovery and consolidation only. Do not implement the work found during the
  audit.
- Complete the audit; do not stop after presenting a coverage plan.
- Preserve unrelated user changes and useful existing instructions.
- Review conversations semantically. Keyword search is an index, not proof of
  coverage.
- Prefer current repository evidence over stale conversational claims, and read
  later messages before deciding an earlier task's status.
- Never copy credentials, tokens, secret values or personal data into the
  backlog (`TODO.md`, `TODO_LOG.md` or `.tadu/`), the index, instructions or chat. Report the exposure with a
  safe vault reference instead.
- No commit, push, deploy, production write or destructive operation unless
  separately authorized.
- Report critical security or data-loss findings immediately, then continue the
  rest of the audit.
- Never claim complete coverage from the histories that happened to be easy to
  read. Name what was unavailable, corrupted, truncated or only partially
  searchable.
- Offload heavy batch work (bulk history parsing, large transcript
  summarization) to the cheapest capable capacity the user has configured
  (another CLI agent, a cheaper model tier, a local model) whenever possible.
  Name it and cap its calls in the coverage plan. Reserve the main session's
  model for coordination, deduplication, and judgment calls.
- Work discovered that belongs to a different project is filed in that project's
  own backlog, in that repository's format and conventions, with a pointer to
  the evidence. It never lands in the current backlog as if it were local work.
  When the target repository is not accessible, record the item in the current
  backlog under a `Cross-project` category, marked with the target repository
  and the smallest transfer action.
- The backlog holds work, not knowledge. When the repository has a fact
  collection (`tadu-facts.json`), something the history established from a
  source goes there as a claimed fact (`tadu fact add`), a search already made
  as a check (`tadu check add`) and a conclusion as a finding
  (`tadu finding add`). Never verify a fact: a person does. Without a
  collection, do not create one; say in the report that one would help.
- Pick the format first. A repository with `.tadu/tadu.json` is format 2: never
  edit its task files by hand, use the commands in step 5. A new backlog is
  created in format 2 (`tadu init --write`). An existing format 1
  backlog stays as it is unless the user asks to migrate it (`tadu migrate`: read the
  dry-run plan, write only when it lists no problem, then run `tadu sync --write`
  and `tadu doctor .`).

## Workflow

1. Resolve the repository root, read every applicable instruction file, and
   identify the canonical source of shared instructions. When an instruction
   file is generated or imports another file, edit the owning source, not the
   generated output. Locate the project-owned backlog (`.tadu/tadu.json`, or
   `TODO.md` and `TODO_LOG.md`) and its history index
   (`.tadu/history-index.jsonl`, or `TODO_HISTORY_INDEX.jsonl` in format 1),
   ignoring vendor and generated ones. A backlog in `todo/` is an older layout:
   `tadu migrate --write` moves it to `.tadu/`.
2. Inventory accessible history: the conversation logs and summaries of every
   coding agent the user has run on this repository, including CLI agent
   sessions, tasks, rollouts and memories, and editor chat databases (for
   Cursor, load `references/cursor-history.md` for the exact database location,
   schema, and read-only queries); tool calls and output, command output and
   errors, plans, reports and handoffs, plus Git history that can confirm
   whether discussed work landed. Process large histories in bounded batches
   with deterministic source coverage. Parallel agents get non-overlapping
   source ranges; the coordinator deduplicates and verifies.
3. Reuse the history index so unchanged conversations are never
   reparsed. Load `references/history-index.md` for how to apply the skip,
   resume and retry rules.
4. Recover work semantically: requests never completed, work promised but not
   executed, partial implementations, failed checks and abandoned commands,
   incidental bugs and risks, deferred refactors, tests, docs and migrations,
   unconfirmed decisions, missing access or dependencies, superseded approaches,
   and completed milestones worth keeping as context. Corroborate material
   claims against the tree, tests or Git history. Do not invent work the
   evidence does not support.
5. Write the backlog as a scannable one grouped only into categories that
   contain tasks (useful categories include Security, Bugs, UX / UI, Frontend,
   Backend, Database, Infrastructure, Performance, Integrations, Testing,
   Documentation, Refactors, Pending Decisions, Blocked Tasks, and Future
   Ideas), ordered within each category by critical risk, security, data loss,
   production impact, user-facing bugs, delivery blockers, then optional value.
   Run `tadu similar "<title>"` before each item so a recovered task updates an
   existing one instead of duplicating it.
   - Format 1: write `TODO.md`. When the evidence states it, add a `Done when:`
     line with the completion condition and a `Depends on:` line naming the
     prerequisite item. Move verified `[x]` and `[-]` work to `TODO_LOG.md`
     with its evidence. Load `references/format.md` for the state legend, the
     `TODO.md` header, the log entry shape and the optional item fields.
   - Format 2: one task per item with `tadu add --title ... --category ...
--type ... --priority ...` (a dry run until `--write`), `tadu set` for
     later changes, and `tadu close --id ID --evidence "<proof>"` for verified
     work (`--resolution` for dropped work, `--duplicate-of ID`). Load
     `references/format-v2.md` for the task fields and states.
     Workspaces, config files and `--json` keys are in
     `references/shared-format.md` for both formats.
     Reconcile a documented existing convention deliberately and say what was
     normalized rather than mixing conventions.
6. Add the rule block to the canonical instruction source identified in step 1.
   `tadu sync` defaults to `AGENTS.override.md`, then `AGENTS.md`, then
   `CLAUDE.md`, and cannot see a
   generated or imported source, so pass the file explicitly:
   1. Run `tadu sync <repo> --file <canonical source>` as a dry run and read the
      diff.
   2. If the file already has an unmarked section headed "Continuous TODO",
      read it first. When it holds only the standard rule, add `--adopt-legacy`
      so the block replaces it instead of being appended as a second rule, and
      read that diff too. When it holds repository-specific lines, do not adopt
      it: run plain `sync --write`, then keep those lines by hand under a "TODO
      conventions specific to this repository" heading after the block, and
      remove the superseded generic rule text.
   3. Apply the same command with `--write`.

   The `--file` path is relative to the repository root. When the canonical
   source is generated output (a write there is lost on the next build) or lives
   outside the repository (sync refuses to write there), or the CLI is not
   installed, edit the owning source by hand: paste `references/rule-block.md`
   verbatim, markers included, replacing any legacy section. Do not duplicate a
   rule already present or paste the audit workflow into an always-loaded file.

   For an existing log, insert `<!-- tadu:log v1 since <today> -->` once after
   the header; a new log carries it with its creation date.

Every entry is concise, actionable, understandable without reopening the
conversation, specific enough to know when it is done, deduplicated, and free of
raw transcripts, large logs and secrets. Keep useful paths, commands, endpoints
and issue or PR references. No per-task tables, synthetic identifiers or session
diary.

## Final verification

Before finishing:

1. Review the accessible history a second time through
   the history index, looking for skipped ranges, duplicate records,
   changed fingerprints, or untracked sources.
2. Check whether later conversations completed earlier pending work, and
   reconcile material status claims against the current repository when
   practical.
3. Merge duplicates, confirm every task sits in the right category, and confirm
   uncertain, partial, and blocked work is still open.
4. Confirm every completed task has real evidence and every blocker names the
   missing condition.
5. Confirm no raw output, secret, or excessive historical narration entered
   the backlog, and that every historical completed or dropped item is closed
   (format 1: in `TODO_LOG.md`; format 2: in `.tadu/closed/`) while active work
   remains open.
6. Confirm the instruction change is concise, non-duplicative, and made in the
   owning source.
7. Confirm every `complete` index record was written only after its findings
   were reconciled, and that partial or inaccessible coverage remains honest.
8. Run `tadu doctor <repo>` and require exit 0, or report each remaining
   finding with the reason it was left.
9. Review the focused diff and ensure no unrelated file changed.

## Output

- Return: pending, partial, blocked, completed and obsolete counts; categories
  created or changed; history coverage and inaccessible sources; conversations
  reused unchanged, newly parsed, incrementally extended, reparsed, partial,
  inaccessible and irrelevant; files modified; validation performed, including
  the `tadu doctor` result; cross-project items filed with their target
  repositories; and any finding needing immediate human action.
- In the summary a person reads, name each task by its title, never by its ID:
  IDs stay in commands and tool calls.
- Show a focused diff summary for the backlog files (`TODO.md` and
  `TODO_LOG.md`, or `.tadu/`), the history index and the instruction
  source. Do not dump the backlog
  or the index into chat.
