# Close a decision as decided, and reopen a wrongly closed task

Status (2026-12-24): implemented as recommended, documented in `docs/commands.md` (`close`, `reopen`); what follows is the design as it was written before the code.

Status (2026-12-08): design draft, no code written. The citations in "Current behaviour" were checked by the author; the independent second pass that re-verifies every citation and attacks the design was cut short by a usage limit and has not been completed for this file. Re-check the `path:line` citations before implementing.

Status: proposal. Backlog item: "Let a decision be closed as decided, and let a wrongly closed item be reopened".

Report that started it (mintedassets, 2026-12-07): `tadu close --id <decision> --resolution "Owner decided: ..."` stored `state=cancelled`, so a made decision reads as dropped. Closing again with `--evidence` fails with `is already cancelled`. `tadu set state=done` refuses with `use tadu close`. No reopen command exists and task files must not be edited by hand.

## Summary

Two gaps, one root: the only way out of a closed state is by hand.

1. Closing a decision with its answer already works today as `tadu close --id ID --evidence E --result ANSWER`, which stores `done`. Nothing tells an agent so. The MCP instructions say "close the decision with their answer as its result" and omit that `evidence` is what makes the close `done`, and the command and board offer `resolution` (cancelled) as the only other choice. The agent picked `resolution`. The gap is mostly wording, plus one trap: `--resolution` on a decision silently turns a made decision into a dropped one.
2. A wrongly closed task cannot be brought back. `set` cannot (it may not touch `closed`), `mark` refuses closed tasks, `close` refuses with `is already <state>`.

Recommendation:

- Add `tadu reopen ID --reason TEXT [--write]` (format 2 only). It moves the task back to `open/` as `pending`, removes the closing keys, and copies the old proof into the task's notes so nothing is lost. `started` is kept.
- Add `tadu close --decided ANSWER` for `kind=decision` (format 2 only): `done`, `result` = the answer, a fixed evidence line. `--evidence` keeps working and stays documented for a decision recorded somewhere else (an ADR, a commit).
- Warn when `--resolution` is used on a decision, and make `is already <state>` name `tadu reopen`.
- No rule block v7. The MCP instructions, `tadu prime` workflow lines, tool descriptions and `docs/` carry the change.

## Current behaviour

Every claim below was read at the cited line on 2026-12-08 (tadu 0.2.0 checkout, `main` at 3018dfd).

### Close

- A task already closed cannot be closed again. `tadu/closed_task.py:27-29`: `if task_str(task, "state") not in OPEN_TASK_STATES:` raises `TaskCommandError(f"{task['id']} is already {task['state']}")`. Printed by `tadu/run_task_close.py:42-43` as `tadu close: t-242420df-47e3-42f6-a560-a9fa31fe46df is already cancelled`, exit 2. Reproduced against this repository's own closed tasks with a dry run (no `--write`), also `... is already done`. `tests/test_task_close.py:110-112` asserts `"is already done"`.
- Which state a close writes (`tadu/closed_task.py:30-39`): `--duplicate-of` or `--superseded-by` give `cancelled` with that link and a resolution `Duplicate of <id>.` or `Superseded by <id>.` (lines 31-35); `--resolution` gives `cancelled` (lines 36-37); otherwise `done` with `result` = `--result`, else the title, and `evidence` = `[--evidence]` (lines 38-39). The kind of the task is never read.
- With `--resolution`, `--result` is dropped without a message (`tadu/closed_task.py:36-37` never reads `args.result`). Format 1 keeps it (`tadu/markdown_close.py:35`, `result=args.result`).
- One of four proof options is required and they exclude each other: `tadu/close_operation.py:15-36` (`evidence` with `required=True`, `exclusive="proof"`; `resolution`, `duplicate_of`, `superseded_by` in the same group), built by `tadu/add_operation_parser.py:23-33`. Without one: `tadu close: error: one of the arguments --evidence --resolution --duplicate-of --superseded-by is required`.
- The MCP tool schema does not list the group as required: `tadu/operation_tool.py:27` (`"required": [p.name for p in params if p.required and not p.exclusive]`). An agent that reads the schema sees only `id`/`match` as inputs of note and learns about the proof group from the error text above.
- Tool description, `tadu/close_operation.py:43-46`: "Give `evidence` (a test, command result, commit or PR) for verified work, `resolution` for dropped work, `duplicate_of` ... or `superseded_by` ...". A made decision fits neither phrase.
- A stopped close (closed file written, open file not yet deleted) is finished by running the same close again: `tadu/run_task_close.py:31-36`, `tadu/closed_copy.py:19-30`, `tadu/finished_task.py:25-65`. It refuses when the open copy differs from the closed copy in any key outside the closing keys (`tadu/finished_task.py:44-54`).
- Write order is closed file first, then `old.path.unlink()` of the open file: `tadu/save_task.py:36-47`. Location by state: `tadu/task_location.py:14-17` (`OPEN_TASK_STATES` go to `open/`, others to `closed/`).
- After a close, tasks that waited on it are reported, never changed: `tadu/waiting_report.py:16-45`. For a cancelled blocker the line is `  <id> '<title>' waited on this task, which is cancelled, not done: review it` (`tadu/waiting_report.py:31-35`). That is the line the owner sees after a decision was closed with `--resolution`.

### Leaving a closed state

- `tadu set ID state=pending` on a closed task: `tadu/apply_task_change.py:41-43` allows an open state, then `tadu/save_task.py:31-35` validates and refuses: `tadu set: refused, the task would be invalid: an open task cannot have closed` (rule at `tadu/task_rule_problems.py:21-22`). Reproduced with a dry run.
- `tadu set ID state=pending closed=`: `tadu set: closed: set by tadu itself` (`tadu/apply_task_change.py:38-40`, `TASK_MANAGED_KEYS = ("tadu", "id", "started", "closed")` at `tadu/task_field_kinds.py:21`). So `closed` can never be removed by `set`, and the other closing keys cannot be removed alone either, since the first check that fails is `closed`.
- `tadu set ID state=done`: `tadu set: state: use tadu close to close a task` (`tadu/apply_task_change.py:41-43`; `if key == "state" and value not in OPEN_TASK_STATES`). The message is also what `state=done` gets for a task that is already done.
- `tadu mark --id ID --state open` on a closed task: `tadu mark: <id> is closed` (`tadu/task_to_change.py:33-35`, `open_only=command == "mark"` at `tadu/run_task_change.py:28`).
- `tadu claim` on a closed task: `<id>: it is done` / `it is cancelled` (`tadu/claim_refusal.py:30`, wrapped at `tadu/claimed_task.py:27-30`).
- Result: no tadu command leaves a closed state. Spec statement, `spec/todo-format-v2.md:200-202`: "`tadu set` never changes `tadu`, `id`, `started` or `closed`, and does not close a task: that is `tadu close`, so a closed task always has its proof."
- The spec's own invariants: `spec/todo-format-v2.md:118-120` ("An open task has none of `closed`, `result`, `resolution`, `superseded_by`, `duplicate_of`"), `spec/todo-format-v2.md:27-28` ("Nothing is ever deleted"), `spec/todo-format-v2.md:85` (`started`: "never moved back").
- Format 1 has no reopen either, on purpose: `spec/todo-format-v1.md:87` "Work closed by mistake comes back as a new item with a new `ID:`." and doctor's `T005` text, `tadu/check_log_ids.py:61-64`: "(a reopened item needs a new ID)".
- Docs use the word for something else. `docs/agents.md:118-119` and `README.md:232-233`: "`tadu mark --state open` reopens the task." There it means unblocking the task a decision held up.
- History already has a word for the event: `tadu/change_event.py:31` returns `reopened` when a state leaves done or cancelled for an open state, shown as `(state: done -> pending)` (`docs/commands.md:408-409`, `docs/commands.md:442`, `tadu/change_line.py:26-33`). `show --history` and `changes` follow a task through every folder (`docs/commands.md:455`), so a reopen needs no new history code.
- The board offers nothing on a closed card: `tadu/board/card-actions.js:8` ("Closed items offer nothing.") and `tadu/board/card-actions.js:10-12`.
- A cancelled item is hidden from default listings (`docs/commands.md:61`), so a decision closed as cancelled also vanishes from `list`.

### What the instructions tell agents about decisions

- MCP instructions, `tadu/mcp_instructions.py:24-26`: "Once they decide, `close` the decision with their answer as its result and `mark` the task it held up `open` again." `result` alone is not accepted by `close` (see the required group above), and the text does not say which proof option to give.
- Rule block v6 says `tadu close --id ID --evidence "<proof>"` (`--resolution`, or `--duplicate-of ID`) and nothing about decisions: `tadu/rule_block_v6_tasks.md:13-18`, `tadu/rule_block_v6.md:43-48`. It tells agents to record a question as `kind=decision` and add the decision to `blocked_by` (`tadu/rule_block_v6_tasks.md:35-39`); the MCP text says to `mark` the task blocked with a note instead (`tadu/mcp_instructions.py:20-23`).
- `tadu prime` workflow for a task backlog, `tadu/prime_workflow.py:12-24`: one close line, `tadu close --id ID --evidence "<proof>" --write`.
- Format 1 spec, `spec/todo-format-v1.md:318`: a decision "closes when the choice is made; the entry's `Result:` states it and `Evidence:` says where it is recorded". This is the intended meaning of a closed decision in both formats, and it is `done`.

Answer to "does `close --evidence` on a decision already work today": yes. `tadu close --id D --evidence "ADR-12" --result "Split charges above 10,000 EUR" --write` stores `state=done`, `result`, `evidence`. The only gaps are the wording above, the missing hint when `--resolution` is used on a decision, and the lack of any way back once it was done wrong.

## Design

### Reopen: options considered

1. `tadu set` learns `state=pending` on a closed task and clears the closing keys. Rejected: it breaks "set does not close or open" symmetry (`spec/todo-format-v2.md:200`), makes `closed` unmanaged, and the proof would simply vanish.
2. `tadu mark --state open` accepts closed tasks. Rejected: `mark` is documented as acting on "one open item" (`docs/commands.md:613`) and is the board's unblock verb; overloading it hides a destructive-looking change behind a verb people use constantly.
3. New command `tadu reopen`. Recommended: a different verb for a different act, a dry run until `--write`, one validation path (`save_task`), and a place to say what happened to the proof.
4. Reopen by appending a new task that cites the old one (format 1's rule). Rejected for format 2: the id is the identity that relations point at; `blocked_by` links to the old id would dangle in meaning.

### Preserving the proof (nothing is ever deleted)

An open task may not hold `closed`, `result`, `resolution`, `superseded_by`, `duplicate_of` (`tadu/task_rule_problems.py:21-22`), and `evidence` on an open task is legal but would be read as proof of work not yet done. Options:

- A. Remove all closing keys and `evidence`, and append a Markdown block to `notes`. Recommended. No new key, no schema change, merges per line on branches (notes are an array, `spec/todo-format-v2.md:113-116`), and git keeps the whole closed file anyway.
- B. Move the old keys under an `x-reopened` list. Rejected: structured but invents tadu-owned data under the team-extension namespace (`spec/todo-format-v2.md:108`).
- C. Add a `reopened` date list as a real key. Rejected for now: nothing needs to query it; `tadu changes --event reopened` already answers "what was reopened" from git.

The notes block, appended after one blank line when notes exist, one array element per line:

```
Reopened 2026-12-08: <reason>
- Was done, closed 2026-12-07.
- Result: <result>
- Evidence: <first evidence line>
  <further evidence lines, indented two spaces>
```

and for a cancelled task:

```
Reopened 2026-12-08: <reason>
- Was cancelled, closed 2026-12-07.
- Resolution: <resolution>
- Duplicate of: <id>
- Superseded by: <id>
```

(`Duplicate of` and `Superseded by` only when the keys exist.) The first line `Reopened YYYY-MM-DD: ` is the marker the stopped-reopen check uses (see Edge cases).

### Fields after a reopen

| field | after reopen |
|---|---|
| `state` | `pending` |
| `closed`, `result`, `evidence`, `resolution`, `superseded_by`, `duplicate_of` | removed, copied into the notes block |
| `started` | kept (never moved back, `spec/todo-format-v2.md:85`) |
| `assignees`, `queue`, `blocked_by`, `blocker`, `unblock`, `due`, `check_on`, `defer_until`, `kind`, everything else | kept as they are |
| `notes` | old notes, then the block above |

State is always `pending`, never `blocked` and never the pre-close state (the file does not record it). If open `blocked_by` tasks remain, reopen still writes `pending` and prints a line naming them; doctor's `J015` (`spec/todo-format-v2.md:231`) is the persistent reminder, consistent with how close reports without deciding (`spec/todo-format-v2.md:171-172`). A `blocker` text on a reopened `pending` task is legal.

### Decision close: options considered

1. Documentation only: say `--evidence` plus `--result` is how a decision closes. Cheapest, needed in any case, but agents follow tool schemas more than prose, and the trap stays.
2. Make `--resolution` on `kind=decision` write `done`. Rejected: changes the meaning of an existing flag for existing scripts, and a decision that is no longer needed (not decided) legitimately is `cancelled`.
3. New flag `--decided ANSWER`, valid for `kind=decision`. Recommended on top of 1: it appears in the MCP schema and `--help`, so it is discoverable; it needs no evidence the caller does not have.
4. New state `decided`. Rejected: breaks the five-state model, the folder rule and every reader.

`--decided ANSWER` writes: `state=done`, `closed` = the day, `result` = ANSWER, `evidence` = `["Decided on <day>; the answer is the result."]`. The evidence line is honest about what it is (a record that the decision was made, not a test). When the decision is recorded elsewhere, the existing `--evidence "<where>" --result "<answer>"` stays the right form and stays documented. `--decided` sits in the existing `proof` group, so it excludes the other four proof options.

Old cancelled decisions are not rewritten and need no migration. The repair is two commands: `tadu reopen ID --reason "closed as cancelled by mistake" --write`, then `tadu close --id ID --decided "<answer>" --write`.

Wording elsewhere for a decided decision: it is `done`, so `inbox` stops listing it, `changes`/`feed` call it `closed`/done, `list` shows it in the done window. No new event name; the answer is its `result`.

## Spec text change

### `spec/todo-format-v2.md`

Mirror every change to the four copies the tests compare byte for byte (first line `Copied from ...` aside): `skills/tadu-create/references/format-v2.md`, `skills/tadu-work/references/format-v2.md` (`tests/test_skills_front_matter.py:48-55`) and, for the v1 edit, `skills/tadu-create/references/format.md`, `skills/tadu-work/references/format.md` (`tests/test_skills_front_matter.py:36-45`).

1. Layout bullet, line 24. Replace "The file name is the task id. The folder follows the state: closing moves a task from `open/` to `closed/`." with:
   "The file name is the task id. The folder follows the state: closing moves a task from `open/` to `closed/`, and reopening moves it back."
2. Line 27-28. Replace "Nothing is ever deleted. A closed task stays the record that the work was done, or why it was dropped; the duplicate check and history questions search it." with:
   "Nothing is ever deleted. A closed task stays the record that the work was done, or why it was dropped; the duplicate check and history questions search it. Reopening a task copies its closing keys into its notes before it removes them, and git keeps the closed file."
3. Line 85, `started`: keep "first day in progress; never moved back" and append: "; a reopen keeps it".
4. After line 120 ("An open task has none of ..."), add: "A task that is reopened loses those keys; their values are first written into its notes."
5. Commands table, line 194 (`tadu close`). Append: "`--decided ANSWER` closes a decision as done with the answer as its result."
6. Commands table, insert after the `tadu close` row:
   "| `tadu reopen ID --reason R` | brings a done or cancelled task back to `pending`: moves the file to `open/`, removes `closed`, `result`, `evidence`, `resolution`, `superseded_by` and `duplicate_of` after copying them into the notes, keeps `started`, and reports the open tasks that list it in `blocked_by`. Run again on a task a stopped reopen left in `open/` and `closed/`, it finishes that reopen |"
7. Lines 200-202. Replace "and does not close a task: that is `tadu close`, so a closed task always has its proof." with "and does not close or reopen a task: that is `tadu close` and `tadu reopen`, so a closed task always has its proof and a reopened one keeps it in its notes."
8. Doctor table, J007 (line 223). Replace "a close stopped before deleting the open file: run it again to finish it" with "a close stopped before deleting the open file, run `tadu close` again to finish it, or a reopen stopped before deleting the closed file, run `tadu reopen` again".
9. `kind` row (line 80). Append at the end of the cell: "a decision is closed as done, with the answer as `result`".

### `spec/todo-format-v1.md`

Format 1 gets no reopen. Line 87, after "closed by mistake comes back as a new item with a new `ID:`." add: "`tadu reopen` refuses a `TODO.md` backlog and says so." Line 318 (the `decision` row, "It closes when"): unchanged, it already says `Result:` states the choice and `Evidence:` says where it is recorded. `--decided` is format 2 only; a format 1 decision closes with `--evidence` and `--result`.

### `docs/commands.md`

- Line 10 nav and line 26 dry-run list: add `reopen`.
- `close` option table (after line 662): add "| `--decided ANSWER` | format 2: close a decision as done; the answer becomes its `result` |" and change line 668-669 to "one of `--evidence`, `--resolution`, `--duplicate-of`, `--superseded-by` or `--decided`".
- New section after `close` (before `set`, line 713):

  "## reopen

  Bring a closed task back (format 2). `tadu reopen ID --reason TEXT [--root DIR] [--write]` moves a done or cancelled task, wherever it is (`closed/` or `archive/`), to `open/` as `pending`. Its `closed`, `result`, `evidence`, `resolution`, `superseded_by` and `duplicate_of` are removed after being copied into its notes under a `Reopened YYYY-MM-DD: <reason>` line; `started`, assignees and every other field stay. It reports the open tasks that list it in `blocked_by` and are not blocked, and changes none of them. A `TODO.md` backlog is refused: its log is append-only, so add a new item. The open file is written before the closed one is deleted; a reopen stopped in between leaves both, which `doctor` reports as `J007`. Run the same command again to finish it."

- Lines 668-669 area: add a note under `close` format 2: "On a decision, `--evidence` with `--result` and `--decided` close it as done; `--resolution` cancels it, so it reads as dropped."
- Line 128: "Both carry the v5 marker." is stale (v6 is current, `tadu/rule_block_version.py:5`, `docs/commands.md:129`); fix while here.

### `docs/agents.md`, `README.md`

- `docs/agents.md:118-119` and `README.md:232-233`: "`tadu mark --state open` reopens the task" -> "`tadu mark --state open` unblocks the task", so `reopen` keeps one meaning.
- `docs/doctor.md:61` and `:279`: list the reopen next to the close in "Half-done writes" and in the J007 row.

### MCP instructions (`tadu/mcp_instructions.py:24-26`)

Replace with:

```
- When the user is present or asks what is waiting for them, call `inbox`. Once they
  decide, `close` the decision with `decided` set to their answer (format 1: `evidence`
  and `result`) and `mark` the task it held up `open` again. Never close a made decision
  with `resolution`: that records it as dropped. A task closed by mistake comes back with
  `reopen`.
```

`test_mcp_handle.py:29` compares to the constant, so it follows.

### Rule block

No v7. Reasons: a version bump gives every synced repository an `R004` warning until `tadu sync . --write` (`tadu/classify_rule_block.py:24-26`, `docs/agents.md:76-77`); v6 already says `tadu close --id ID --evidence` and nothing contradicts the new behaviour; the point of use is the MCP text, the tool schemas and `tadu prime`, which is computed on every run (`docs/commands.md:521`). Add to `tadu/prime_workflow.py:12-24` (task backlog branch) two lines:
`A decision a person has made: tadu close --id ID --decided "<answer>" --write.` and
`A task closed by mistake: tadu reopen ID --reason "<why>" --write.` (`tests/test_prime.py:10` asserts the briefing and must be updated.) If the owner wants the block itself to say it, that is a v7: edit `tadu/rule_block_v6*.md` into `v7`, `tadu/rule_block_version.py`, `skills/tadu-create/references/rule-block.md` (byte-equal check at `tests/test_skills_front_matter.py:58-62`), the version table in `docs/agents.md:79-84` (it has no v6 row today), and `CHANGELOG.md` Compatibility.

## CLI interface

### `tadu reopen`

```
tadu reopen [-h] --reason REASON [--root DIR] [--workspace DIR] [--repository KEY]
            [--config FILE | --no-config] [--write] ID
```

Declared like `set` and `claim` (`tadu/task_operations.py:13-48`): positional key `ID`, `target="root"`, `access="write"`. `ID` is a full task id or a prefix of at least 10 characters (`tadu/locate_task.py:26-28`); there is no `--match`, since closed tasks are not searched by title. `--reason` is required.

Output, verbatim, for the closing of the dry run and the write, modelled on `tadu/run_task_close.py:44-51`:

```
tadu reopen: would reopen t-00000001-0000-4000-8000-000000000001 as pending -> todo/open/t-00000001-0000-4000-8000-000000000001.json
(dry run: add --write)
```

```
tadu reopen: reopened t-00000001-0000-4000-8000-000000000001 as pending -> todo/open/t-00000001-0000-4000-8000-000000000001.json
```

Then one line per open task that lists it in `blocked_by` and is `pending` or `in_progress`:

```
  t-00000002-... 'Task 2' lists this task in blocked_by but is pending: block it again, or drop the relation
```

and one line when the reopened task itself still has open `blocked_by` tasks:

```
  it still waits on t-00000004-...: it is pending though a blocked_by task is open (doctor J015)
```

Finishing a stopped reopen:

```
tadu reopen: finished the stopped reopen of t-00000001-... -> todo/open/t-00000001-....json
```

Refusals, all exit 2, nothing written, on stderr:

| situation | message |
|---|---|
| task is open | `tadu reopen: <id> is <state>, not closed` |
| no `--reason` text | `tadu reopen: give --reason: why the task is reopened` (empty or multi-line reasons are refused the way close refuses empty or multi-line proof) |
| newer format file | `tadu reopen: <name>: written by a newer tadu format; this tool will not rewrite it` (`tadu/save_task.py:28-30`) |
| `TODO.md` backlog | `tadu reopen: a TODO.md backlog cannot reopen an item: its log is append-only; add a new item with tadu add and cite the closed entry` |
| no backlog | `tadu reopen: <root>: no todo/tadu.json; run tadu migrate, or tadu init --format 2` (`tadu/task_backlog_dir.py:16`) |
| reopen already stopped, different reason | `tadu reopen: <id> is half reopened with reason '<recorded>'; run the same command again, with that reason` |
| unknown or ambiguous id | as `tadu/locate_task.py:39-53` |

Exit codes: `0` success or dry run; `2` refused. Like `close`, `reopen` does not run `doctor` afterwards.

JSON: none, like `close`, `set` and `claim`. Through MCP and the board the result is the same text with `isError` set on exit 2 (`tadu/mcp_call.py:24-30`).

MCP tool: operation `reopen`, `access="write"`; properties `id` (required, positional), `reason` (required), and the common target arguments; description: "Bring a done or cancelled task back to pending, keeping what it was closed with in its notes. For a task closed by mistake, or a decision closed as dropped that was decided." Registration: `tadu/operations.py:17-31` (append to `TASK_OPERATIONS` in `tadu/task_operations.py`), `tadu/command_handlers.py:44-78` (`"reopen": lambda: reopen_command(args, today)`), `tadu/command_runners.py:10-28` (`DATED_COMMANDS`), `tadu/command_root_word.py:6` (`ROOT_OPTION`).

Locking: take the backlog lock the way `claim_command` does (`tadu/claim_command.py:24-26`, `with_backlog_lock`), once.

### `tadu close --decided`

```
tadu close --id ID --decided ANSWER [--write]
```

`Param("decided", "text", "format 2: close a decision as done; this is its answer", exclusive="proof", format=2)` in `tadu/close_operation.py`. On a format 1 backlog the existing refusal fires: `tadu close: a TODO.md backlog takes no --decided` (`tadu/format_refusal.py:15-30`, exit 2).

Behaviour in `tadu/closed_task.py` (a new branch before the `--resolution` branch): if `args.decided`: require `kind == "decision"`, else `tadu close: --decided is for a decision; <id> has kind <kind or "none">: close it with --evidence`; refuse `--result` (`tadu close: --decided already gives the result`); write `closed`, `state=done`, `result=ANSWER`, `evidence=["Decided on <day>; the answer is the result."]`. Output line unchanged: `tadu close: closed <id> as done -> todo/closed/<id>.json`.

Two message changes, no refusal:

- `tadu close ... --resolution` on a `kind=decision`, dry run or write, adds to stderr: `tadu close: note: <id> is a decision and is now cancelled, so it reads as dropped; to record that it was decided, close it with --decided "<answer>" (undo this with tadu reopen)`. Exit stays 0.
- `is already <state>` (`tadu/closed_task.py:28`) becomes `<id> is already <state>; to change how it was closed, run tadu reopen <id> first`. `"is already done"` stays a substring, so `tests/test_task_close.py:110-112` still passes.

JSON: none.

## Edge cases

- Done versus cancelled: both reopen. The notes block says which (`Was done` / `Was cancelled`) and carries `Resolution`, `Duplicate of`, `Superseded by` only for cancelled tasks. Reopening a cancelled duplicate means the duplication claim was wrong; the link is only in the notes afterwards.
- File move: the open file is written first, then the closed file is deleted (the order `tadu/save_task.py:36-47` already gives). A stop between them leaves the same id in `open/` and `closed/`, which doctor reports as `J007` (`tadu/same_id_finding.py:17-30`) with text that says "a close that stopped halfway ... run tadu close --id ... again". That text is wrong for a reopen, and running `tadu close` on that pair is refused by `tadu/finished_task.py:44-54` with "the open copy differs from it in notes; merge them by hand, then delete the open one", which would send the user the wrong way. Fix: one helper `stopped_reopen(opened, recorded)` (true when the open copy's notes end with a `Reopened ...` block whose `Was <state>, closed <date>` line matches the closed copy, and every other key matches outside `state`, `notes` and the closing keys). It is read by `locate_task.py:43-51` (message), `same_id_finding.py:24-29` (message), `finished_task.py` (refuse with "this is a reopen that stopped halfway; run tadu reopen <id> again") and `reopen` itself (finish by deleting the closed copy; refuse a different `--reason`). The reason is mandatory in the marker line precisely so the two stops can be told apart; a reopen with no recorded block would be indistinguishable from a stopped close.
- Archived task: `locate_task` finds `archive/YYYY/` and `archive/YYYY/MM/` files by name (`tadu/locate_task.py:29-33`), and `save_task` unlinks the old path wherever it is (`tadu/save_task.py:44-46`). An emptied archive folder is left in place; doctor's `C003` only fires when `archive/` holds tasks and no policy exists (`spec/todo-format-v2.md:213`), so an empty folder is harmless. Test it.
- `started` never moves back: kept. Consequence to record, not fix now: doctor's `J018` measures `started` to today for an `in_progress` task (`tadu/task_vocabulary_findings.py:44-49`), so a reopened task claimed weeks after its first start is flagged as stale at once. See open question 4.
- Tasks told they were unblocked: `waiting_report` told the agent that a task "nothing blocks it now; decide whether it moves to pending" (`tadu/waiting_report.py:44`). If that task did move to `pending` or `in_progress`, it now lists an open `blocked_by` target: doctor `J015` (`spec/todo-format-v2.md:231`). Reopen prints those tasks (the `lists this task in blocked_by` line above) and changes none, exactly as close does.
- Duplicates and superseded links pointing at the reopened task: other cancelled tasks with `duplicate_of` or `superseded_by` naming it stay valid, since the target is now open rather than closed. If the reopened task was itself a duplicate, `J021` (a duplicate pointing at a duplicate, `spec/todo-format-v2.md:237`) stops applying. If it had been cancelled with a replacement, its own `superseded_by` is gone from the file but kept in the notes.
- Format 1: refused, see above. `T005` text is unchanged (`tadu/check_log_ids.py:61-64`).
- Dry run until `--write`: required (`spec/todo-format-v2.md:184`). Dry run validates through `save_task` and prints the would-be path.
- Claim after reopen: allowed. `claimed_task` keeps `started` through `setdefault` (`tadu/claimed_task.py:35`) and keeps the old assignees (`tadu/claimed_task.py:31-33`), so a reopened task keeps the person who worked it.
- History: one commit that deletes `closed/<id>.json` and adds `open/<id>.json` reads as `reopened` in `tadu changes` and as the state line `done -> pending` in `show --history` (`tadu/change_event.py:31`). Test it over a git fixture.
- Decision with open dependants: closing with `--decided` is `done`, so `waiting_report` says "nothing blocks it now" rather than "waited on this task, which is cancelled, not done" (`tadu/waiting_report.py:31-35`). That is the right text for a decision made.
- `--decided` on a decision with `kind` absent: refused with the `--evidence` hint; kinds are never guessed.
- Existing cancelled decisions: no change, no new doctor finding.
- Closed task older than 14 days: `tadu show ID` without `--history` says `tadu show: no item <id>` (`tadu/shown_card.py:19`, window `tadu/run_show.py:35`), so a user cannot read what they are about to reopen without `--history`. Docs for `reopen` should say `tadu show ID --history`.

## Tests to add

Fixtures: `sample_task(number, state, **overrides)` at `tests/sample_task.py:1-17` (done fills `closed`, `result`, `evidence`; cancelled fills `closed`, `resolution`), `sample_id` at `tests/sample_task.py:20-22`, `task_backlog(root, tasks)` at `tests/task_backlog.py:8-20` (writes each task to its state's folder), `local_today()` at `tests/local_today.py:4-6`, `git_repo`/`commit` from `tests/git_repo.py`, pattern for a stopped write at `tests/test_interrupted_close.py:57-79` (monkeypatch `Path.unlink` to raise `KeyboardInterrupt`).

`tests/test_task_reopen.py` (new), shaped like `tests/test_task_close.py:33-60`:
- `test_reopen_a_done_task_moves_it_to_open_and_keeps_the_proof_in_the_notes`: dry run changes nothing, `--write` moves the file, state `pending`, no closing keys, notes end with the block, `started` kept.
- `test_reopen_a_cancelled_task_drops_resolution_and_links_into_the_notes` (with `duplicate_of=sample_id(1)`).
- `test_reopen_refuses_an_open_task_a_missing_reason_and_a_newer_format_file`.
- `test_reopen_a_todo_md_backlog_is_refused_with_the_log_advice` (pattern `tests/test_task_close.py:114-121`).
- `test_reopen_finds_an_archived_task` (write the file under `todo/archive/2026/` by hand, as `task_backlog` only writes `open/` and `closed/`).
- `test_reopen_reports_tasks_that_list_it_in_blocked_by_and_changes_none` (reuse the `backlog()` shape at `tests/test_task_close.py:21-30`).
- `test_a_reopened_task_can_be_claimed_and_closed_again`.
- `test_reopen_keeps_started_and_assignees`.
- `test_doctor_is_clean_after_a_reopen`.

`tests/test_interrupted_reopen.py` (new), from `tests/test_interrupted_close.py:57-79`:
- `test_a_reopen_stopped_before_the_closed_file_is_deleted_is_j007_and_finished_by_reopen`: doctor J007 text names `tadu reopen`, `tadu close` on the pair is refused with the reopen message, `tadu reopen ID --reason R --write` finishes, doctor exits 0.
- `test_a_stopped_reopen_run_again_with_another_reason_is_refused`.
- `test_a_stopped_close_is_still_finished_by_close` (regression for `finished_task`).
Add `Scenario("v2 reopen", ...)` to `tests/crash_scenarios.py` beside `v2 close` (`tests/crash_scenarios.py:112`).

`tests/test_close_decided.py` (new):
- `test_decided_closes_a_decision_as_done_with_the_answer_as_result`.
- `test_decided_is_refused_for_a_task_and_for_a_task_without_kind`.
- `test_decided_refuses_result` and `test_decided_excludes_the_other_proof_options` (argparse exit via `pytest.raises(SystemExit)`, pattern `tests/test_task_close.py:104-106`).
- `test_a_format_1_backlog_rejects_decided` (`tests/test_task_close.py:114-121`).
- `test_resolution_on_a_decision_prints_the_dropped_hint_and_still_cancels`.
- `test_the_already_closed_message_names_reopen_and_keeps_the_old_words` (extends the `"is already done"` assertion at `tests/test_task_close.py:111-112`).
- `test_a_decision_closed_by_evidence_and_result_is_done` (documents the existing path).

Edits to existing tests: `tests/test_operations.py:13` operation list gains `reopen`; `tests/test_command_root_word.py:17` gains a `reopen --root` case; `tests/test_prime.py:10` new workflow lines; `tests/test_mcp_handle.py:29` follows the constant; a `tools/list` schema test that `reopen` requires `id` and `reason` and `close` exposes `decided`. Changes: `test_a_reopened_task_shows_as_reopened_in_changes` over `git_repo` (shape of `tests/changes_repo.py:14-40`). Docs: regenerate the four skill copies so `tests/test_skills_front_matter.py:36-55` stays green.

## Open questions for the owner

1. Is `--reason` mandatory? Recommend yes. Closing demands proof; reopening is the rarer, riskier act, and the reason is what lets a stopped reopen be told from a stopped close. An agent that cannot say why should not reopen.
2. Ship `--decided`, or document `--evidence` only? Recommend ship it. The evidence line it writes is generic, but the flag is visible in the tool schema where the mintedassets agent looked, and `--evidence` stays valid for decisions recorded elsewhere.
3. After a reopen, `pending` always, or `blocked` when `blocked_by` is still open? Recommend `pending` plus the printed line and doctor `J015`: the old state is not recorded, and tadu elsewhere reports instead of deciding.
4. Reopened task claimed later: leave `J018` counting from the first `started`, or count from the latest reopen? Recommend leave it for now and record it as a finding: counting from a reopen needs a stored date, which this design avoids. If the noise matters, add a `reopened` date key later (option C).
5. Refuse `--result` together with `--resolution`, `--duplicate-of` or `--superseded-by` in format 2? Today the result is dropped silently (`tadu/closed_task.py:36-37`) while format 1 keeps it. Recommend refuse, exit 2: silent loss of an answer is the same class of failure as this report.
6. Let the board offer Reopen on closed cards (`tadu/board/card-actions.js:8-12`)? Recommend later, not in this change: it needs a closed-card action set and a confirm dialog.
