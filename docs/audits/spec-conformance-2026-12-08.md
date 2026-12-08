# Spec conformance audit, 2026-12-08

Read-only review of the tadu CLI against `spec/todo-format-v2.md` (the spec), with the two JSON schemas and `docs/`. No build, test suite, type check or linter was run for this audit: every finding comes from reading the cited lines, and the ones marked "reproduced" from calling one pure function on literal data or from a tiny throwaway backlog outside the repository. Each finding was produced by one reviewer and then re-checked against the code by a second pass; findings that did not hold were removed (see "Removed after re-verification").

Severity: **high** = a command can write, or doctor can pass, a file the spec calls invalid, or data is lost; **medium** = wrong or surprising behaviour; **low** = wording, documentation, or a gap the spec leaves open.

Paths are relative to the repository root. `spec:N` means `spec/todo-format-v2.md` line N.

## Part A. Data: fields, form, configuration, ids, doctor

### A-01 high. A Markdown-lines value of only blank lines passes validation, then the writer drops the key

- Spec: `spec:103`, `spec:113-116`, `spec:118-119`, `spec:184-185`.
- Code: `tadu/check_task_lines.py:13-17` accepts `[""]`. `tadu/canonical_task_text.py:21-22` trims `""` at both ends and drops the emptied key. `tadu/save_task.py:31-35` validates before that trim. `tadu/run_fmt.py:30-36` rewrites without validating the result.
- Reproduced: a `done` task with `"evidence": [""]` gives `task_problems(...) == ()`, and `canonical_task_text` of it has no `evidence` key.
- Effect: doctor reports only J004 for such a file; `tadu fmt --write` then turns it into a J003 file ("a done task needs evidence"). A line of spaces is not trimmed and counts as evidence.
- Change: code. Validate the trimmed value, so that `[""]` is "empty" for `evidence`, `notes` and `done_when`.

### A-02 high. The id, slug, actor and URI patterns accept a trailing newline

- Spec: `spec:74`, `spec:84`, `spec:90`, `spec:100`, `spec:110`. Both schemas reject it (JSON Schema `$` has no such rule).
- Code: `tadu/task_id_pattern.py:7-9`, `tadu/label_pattern.py:7`, `tadu/actor_pattern.py:7`, `tadu/uri_pattern.py:7` end in `$` and are used with `.match` (`tadu/check_task_id.py:10`, `tadu/check_task_slug.py:10`, `tadu/check_task_actor.py:10`, `tadu/check_labels_value.py:11`). In Python `$` also matches before a final `\n`.
- Reproduced: `check_task_slug("bug\n")`, `check_task_actor("ana\n")` and `check_task_id("t-8c41d2e7-0a6b-4f3c-b5d8-2e9f1a7c6b43\n")` all return `None` (no problem).
- Effect: a label, category, type, milestone, `created_by`, assignee or link ending in `\n` is doctor-clean. An id or relation ending in `\n` is caught only by accident (J005, J012).
- Change: code. Use `\Z` or `fullmatch`.

### A-03 medium. Empty `x-` and unknown values are deleted on rewrite

- Spec: `spec:108` ("kept untouched"), `spec:249-250` ("Unknown keys are kept on rewrite"); `spec:68-69` states the leave-out rule for keys of the table.
- Code: `tadu/canonical_task_text.py:20-24` and `tadu/save_task.py:31` apply `EMPTY_VALUES` (`None`, `""`, `[]`, `{}`, `tadu/empty_values.py:5`) to every key.
- Reproduced: a task with `"x-a": []` loses the key in `canonical_task_text`.
- Effect: `fmt`, `set`, `claim` and `close` silently drop a team's empty extension value.
- Change: code (apply the rule to known keys only) or one spec sentence saying empty values are dropped for every key.

### A-04 low. Unknown keys keep file order, so the same task can give different bytes

- Spec: `spec:122-123` ("The same task always gives the same bytes").
- Code: `tadu/canonical_task_text.py:26` keeps the order the keys had in the file; `x-` keys are sorted (`:27`).
- Reproduced: unknown keys `zeta`, `alpha` are written in that order.
- Change: sort unknown keys, or say in the spec that they keep their order.

### A-05 medium. `queue: ready` "pending only" is enforced nowhere

- Spec: `spec:89`.
- Code: `tadu/task_rule_problems.py:11-25` has no queue rule; J023 flags only `ready` with kind `waiting` or `later` (`tadu/field_contradictions.py:37-40`).
- Reproduced: `state: in_progress` with `queue: ready` gives no problem.
- Change: add the rule (J003, or a J023 contradiction for `blocked` + `ready`), or reword the spec to "meaningful while pending".

### A-06 medium. C001 can never be reported

- Spec: `spec:211`; `docs/doctor.md` lists C001 too.
- Code: `tadu/doctor_checks_for.py:23-25` runs the task backlog checks only when `tadu/is_task_backlog.py:16-18` finds `todo/tadu.json`. C001 is emitted only at `tadu/todo_config_findings.py:29`, inside those checks, so it needs the file to vanish between the two reads.
- Effect: a repository with `todo/open/*.json` and no `tadu.json` is checked as format 1, and its task files are never looked at.
- Change: code (report C001 when `todo/` holds `open/`, `closed/` or `archive/` without `tadu.json`), or remove C001 from both tables.

### A-07 medium. A task key is used as a glob pattern

- Spec: `spec:178-180` ("refused with the candidates listed, never guessed").
- Code: `tadu/locate_task.py:29-33` passes the key into `rglob(f"{key}*.json")` unescaped; `:26` only requires `t-` and 10 characters.
- Effect: `?`, `*` and `[...]` in a key act as wildcards. In a backlog where one file matches, `tadu close --id 't-????????'` resolves to that task.
- Change: code. Compare file stems with `startswith`, or require the key to match `t-[0-9a-f-]+` first.

### A-08 medium. Short ids and reverse relations cover only the loaded window

- Spec: `spec:157-158` (reverse relations), `spec:177-180` (shortest unique prefix).
- Code: `tadu/read_task_items.py:19-45` loads open tasks and those closed inside the `--done-days` window (default 14, `tadu/shared_params.py:7-12`). `tadu/run_list.py:41` and `tadu/reverse_relation_lines.py:17-18` compute short keys and reverse relations over those cards only. `tadu/run_show.py:35-37` uses the same window unless a history option is given; `tadu/locate_task.py:29-33` searches every folder.
- Effects: (1) `tadu show <id of a task closed 15 days ago>` prints `tadu show: no item <id>` (`tadu/shown_card.py:19`) although the task exists; the message does not mention `--history`. (2) `show` leaves out children, blocks and duplicates held by tasks outside the window. (3) A prefix `list` prints as unique can be ambiguous for `close`/`set`, which look at every folder.
- Change: code for (1) (fall back to `locate_task`, or say "add --history"); spec sentence for (2) and (3), or compute over all ids.

### A-09 medium. `tadu migrate` writes tasks doctor rejects

- Spec: `spec:184-185` ("writes through the same validation, so none can produce a file doctor would reject").
- Code: `tadu/run_migrate.py:36-37` (docstring: "Tasks doctor would flag ... are still written and listed"), `:53-56` lists the problems and goes on, `:74` writes with `Path.write_text`.
- Change: spec. State the exception: migrate keeps every item and lists the ones to fix.

### A-10 low. `is_one_line` is stricter than the schemas

- Spec: `spec:110-111`, `spec:113-116` ("Any Markdown round-trips"). The schemas forbid only `\n` and `\r`.
- Code: `tadu/is_one_line.py:6-8` uses `str.splitlines()`, which also splits on U+000B, U+000C, U+001C to U+001E, U+0085, U+2028 and U+2029.
- Effect: a title or note line holding one of those is J003 for tadu and valid for the schema.
- Change: test `\n` and `\r` only, or name the characters in the spec and schema.

### A-11 low. State combinations the spec leaves open

- Spec: `spec:101-106`, `spec:118-120`.
- Code: `tadu/task_rule_problems.py:21-24`. Accepted without a finding: `evidence` on an open task, `resolution` or `superseded_by` on a `done` task, `result` or `evidence` on a `cancelled` task. Only `duplicate_of` is tied to `cancelled`.
- Change: spec. Either say these are allowed (a cancelled decision may keep evidence) or add rules. The reopen spec (`docs/specs/close-decision-and-reopen.md`) depends on the answer.

### A-12 low. A newer `tadu.json` is refused only when its version is an integer

- Spec: `spec:248-249`.
- Code: `tadu/refuse_newer_format.py:25-26`. `"tadu": "3"` or `3.0` falls through to C002 "tadu must be 2", with no "upgrade tadu" message.
- Change: code, small: treat any number or numeric string above 2 as newer.

### A-13 low. A bad or unreadable `tadu.json` hides behind a flood of J008 and J019

- Code: `tadu/todo_config_findings.py:26-30` returns an empty config; `tadu/task_vocabulary_findings.py:24-35` then reports every category other than `general`, every milestone and every non-default type as undeclared, and `tadu/archive_findings.py:44-46` adds C003.
- Change: code. When C002 or E001 was reported for the configuration, skip the vocabulary findings.

### A-14 low. J006 messages that name the wrong remedy or print an empty folder

- `tadu/archive_findings.py:39`: "mixes YYYY/ and YYYY/MM/ folders; run tadu archive --write", but without a policy `tadu/run_archive.py:31-33` moves nothing.
- `tadu/task_location_finding.py:33-34`: a file at `archive/<id>.json` gives "archived under  but closed 2026-..." (empty folder name).
- `tadu/task_location_finding.py:29-34` checks only the first folder, so `open/sub/<id>.json` and `closed/2026/<id>.json` pass.

### A-15 low. Doctor wording

- J015, `tadu/task_blocking_findings.py:41` with `tadu/open_blockers.py:17-21`: "waits on open <id>; mark it blocked" also for an id that does not exist (J012 already reports it).
- J014, `tadu/task_blocking_findings.py:38`: "every blocked_by task is closed" also when they were cancelled, and no hint that a `blocker` line is the other way out.
- C001/C002, `tadu/todo_config_findings.py:30`: the message is the bare reason (`missing`).
- J013, `tadu/task_set_findings.py:28`: only the first file of a cycle is reported.

### A-16 low. Documentation against code

- `docs/doctor.md:28-29` says an unreadable UTF-8 file gives E001; for a task file the code gives J001 (`tadu/rebuilt_checked_file.py:23-24`).
- The spec's doctor table (`spec:209-240`) does not list E001, the H codes or the R codes, which `spec:206-207` says also run.
- `docs/agents.md:76-84`: "The current block is v6" but the version table stops at v5.
- `tests/test_documented_codes.py:20` hard-codes the number of codes (62); each new code needs the number changed as well as the table.

### A-17 low, latent. Cached per-file doctor findings do not know the tadu version

- Code: `tadu/cached_payloads.py:40-53` reuses a file's findings when its stat signature matches; the only invalidation is `ITEM_CACHE_VERSION` (`tadu/item_cache_settings.py:5-6`, `tadu/read_item_cache.py`), whose comment names item shape, not check rules.
- Effect: a release that tightens a per-file rule (A-01, A-02 fixes) keeps reporting old clean results for unchanged files until the constant is bumped. Not a defect today; a trap for the fixes above.
- Change: bump the constant in any commit that changes a per-file check, and say so in its comment; or put the tadu version in the cache.

### Not verified in Part A

- Windows: `Path.write_text` in `tadu/run_migrate.py:74` would write CRLF and make every migrated file J004. Not checked on Windows.
- `NaN`/`Infinity` in `x-` values and lone surrogates: `json.loads` accepts them; behaviour of the writer was not exercised.
- `tadu/planned_archive_moves.py:42-44` plans moves from the raw `closed` text of already archived files; whether an invalid `closed` value can reach a folder name was not exercised.

### Conforming (checked, no divergence)

Layout: folders by state, file name = id (J005), close moves open to closed, archive year and month checked against `closed`, mixed year J006, C003 without a policy, archive by the `closed` field. Fields: key order equals the table row for row; required keys; UUID4 version and variant nibbles enforced as in the schema; title 200 accepted and 201 refused; enums; priority order urgent, high, untriaged, normal, low; real calendar days; estimate refuses bool, float, 0 and above 999999999; non-empty lists without repeats; J011 for unknown keys except `x-`; known keys with `null`, `""` or `[]` are J003. State rules: done, cancelled, blocked requirements and the open-task exclusions match `spec:118-120` and the schema. Form: two-space indent, UTF-8 without escapes, final newline, one element per line, known then unknown then sorted `x-`; CRLF is J004, a BOM is J001; `fmt` and J004 share one function; `fmt` skips newer and non-JSON files. `tadu.json`: required keys, default types, milestone shape, `stale_after_days`, archive keys, unknown key C002, `x-format-1-*` kept, C005. Relations: reverse names equal the table; J012 over all folders; J020 before J012; J021; J013; J014 to J016 conditions. Ids: `uuid4`, ambiguous prefix refused with candidates, minimum `t-` plus 8 hex, J007 hint and the finishing path of `close`. Versions: below 2 is J001, above 2 is J002 and never rewritten, newer `tadu.json` stops before any read or write, unknown keys kept (except A-03). Every code of the spec table has an emission site with the listed severity, C001 excepted (A-06).

## Part B. Commands and messages

"Reproduced" below means run against a throwaway format 2 backlog outside the repository with `TADU_ACTOR=agent:audit`; "read" means confirmed from the cited lines only. `tadu mcp` and `tadu board` were not started.

### B-01 high. `set` and `close` write doctor errors: self relations (J020) and `blocked_by` cycles (J013)

- Spec: `spec:184-185` ("none can produce a file doctor would reject"); `docs/commands.md:28` repeats it.
- Code: `tadu/save_task.py:31-35` validates one task alone (`task_problems`). `tadu/apply_task_change.py:46-51` and `tadu/closed_task.py:31-35` only resolve the target id.
- Reproduced: `tadu set A blocked_by+=A parent=A related+=A --write` then `tadu doctor .` exits 1 with J020; `set A blocked_by+=B`, `set B blocked_by+=A` gives J013; `tadu close --id X --duplicate-of X --write` closes X with J020 and J021.
- Change: code. Refuse a relation to the task itself in `apply_task_change`/`closed_task`, and check for a `blocked_by` cycle before writing; or weaken `spec:184-185` to "no single-task error".

### B-02 high. `close --evidence ""` writes a done task without evidence

- Spec: `spec:118`, `spec:200-201` ("a closed task always has its proof").
- Code: `tadu/closed_task.py:39` stores `evidence: [args.evidence]`; `[""]` passes validation and is trimmed away on write (A-01). Whitespace-only evidence (`"   "`) is stored and is doctor-clean.
- Reproduced: `tadu close --id <id> --evidence "" --write` exits 0; doctor then reports `error J003 a done task needs evidence`. The task cannot be reopened (see `docs/specs/close-decision-and-reopen.md`).
- Change: code. Refuse blank `--evidence`, `--resolution`, `--result`, as format 1 already does ("give exactly one non-empty --evidence or --resolution").

### B-03 medium. `claim --force` takes over a blocked task when its blocker text holds "in progress by"

- Spec: `spec:193` (`--force` only takes over a task someone else has in progress).
- Code: `tadu/claimed_task.py:28` tests `"in progress by" in refusal`, and `tadu/claim_refusal.py:27-33` puts the free-text `blocker` into that refusal.
- Reproduced (dry run): `set X blocker="waiting; it is in progress by Zed"`, then `claim X --as agent:a --force` prints "would claim".
- Change: code. Return a reason code, not text.

### B-04 medium. `next` does not apply the rules `ready` applies

- Spec: `spec:87`, `spec:169-172`.
- Code: `tadu/next_cards.py:25-29` checks section, holder and the card's own `defer_until`; it has no `deferred_family` and no open `blocked_by` test, both of which `tadu/ready_cards.py:24-34` has.
- Reproduced: the child and grandchild of a `kind: later` parent, and the child of a parent deferred to 2027, are hidden by `ready` and listed by `next`. Conversely `ready` lists `decision`, `waiting` and `later` tasks, which `next` leaves out.
- Change: decide the intent, state it in the spec (it only defines `ready`), then align. Related: `docs/specs/next-deferred-vs-due-checks.md`.

### B-05 medium. Format 1 `ready` lists an item whose `Not before:` is ahead

- Spec: `spec:87` (format 1's `Not before:`). `docs/commands.md` limits the rule to format 2.
- Code: `tadu/ready_cards.py:34` reads `extras.defer_until`, which a `TODO.md` item never has; `next` uses `fields.not_before`.
- Reproduced in a `TODO.md` repository: `ready` lists the item, `next` counts it as "not before a later date".
- Change: code (use the same predicate as `next`).

### B-06 medium. Full 36-character ids where the spec promises the short one

- Spec: `spec:177-178` ("Commands show the shortest unique prefix").
- Short: `list`, `ready`, `similar`, `changes`, the relation lines of `show`. Full (reproduced): the card lines of `next`, `inbox`, `urgent`, `prime` (`tadu/run_next.py:36` calls `format_card_line(card)` without a key), the `close` result and waiter report, and the messages of `claim`, `set`, `add` (`tadu/closed_task.py:28`, `tadu/claimed_task.py:29`, `tadu/locate_task.py:42-52`).
- Change: code, or narrow the spec sentence to the listing commands.

### B-07 medium. Commands write tasks doctor then warns about

- Spec: `spec:191` ("an option the task cannot hold is refused").
- Reproduced: `tadu add --category nope --type zzz --milestone m1 --queue ready --kind later --write` exits 0, then doctor warns J008, J009, J019, J023. `add --blocked-by <closed task>` writes `state: blocked` and doctor warns J014. `claim <kind later task>` gives J023 (`tadu/claim_refusal.py` does not look at `kind`).
- Read: `set state=in_progress` and the board's column drop skip every claim guard.
- Change: print the warning at write time, or refuse; or say in the spec that validation means errors only.

### B-08 medium. `tadu show ID` cannot find a task closed before the `--done-days` window

Same as A-08 effect (1). Reproduced: for a task closed in 2024, `tadu close --id ...` answers "is already done" and `tadu show` answers `tadu show: no item t-...`, exit 1. Smallest fix: add "closed more than N days ago? add --history" to the message, or fall back to `locate_task`.

### B-09 medium. Two different "blocked on a decision" workflows, and one of them loses the notification

- `tadu/rule_block_v6_tasks.md:35-39` and `tadu prime`: add the decision to the task's `blocked_by` with `tadu set`.
- `tadu/mcp_instructions.py:20-26` and `docs/agents.md`: `mark` the task `blocked` with a note naming the decision. That sets only the `blocker` text, so closing the decision reports no waiting task (`tadu/waiting_report.py` follows `blocked_by`).
- `tadu/mcp_instructions.py:25` also says to close the decision "with their answer as its result", while `close` requires `evidence` or another proof option (`tadu/close_operation.py:15-22`).
- Change: MCP text and docs, to the `blocked_by` form. See also `docs/specs/close-decision-and-reopen.md`.

### B-10 medium. `tadu archive` runs with an invalid policy and counts differently from C006

- Code: `tadu/run_archive.py:31-33` only checks that the policy is an object.
- Reproduced (dry run): with `keep_closed: -1` doctor reports C002, and `archive` still plans to move every closed task. With `keep_closed: 2` and five closed tasks, one of them invalid, `archive` plans 3 moves and C006 says 2.
- Change: code. Refuse a policy that fails the C002 checks; share one function for the count.

### B-11 medium. A dangling relation cannot be removed with `-=`

- Code: `tadu/apply_task_change.py:50-51` resolves the ids of a `-=` too.
- Reproduced: `tadu set X blocked_by-=t-99999999-...` answers "no such task", exit 2; only `blocked_by=` (remove all) works. J012 does not say so.
- Change: code. Do not resolve on `-=`.

### B-12 medium. `tadu set` can change a closed task, proof included

- Spec: `spec:200-201` says what `set` never changes; it is silent on closed tasks.
- Reproduced (dry run): `set <closed> evidence+=proof` and `set <closed> priority=high` are accepted, also for archived tasks.
- Change: spec. State that `set` edits closed tasks (it is today the only repair path, see B-01, B-02), or refuse the closing keys.

### B-13 low. MCP tools and board calls write unless `preview` is true

- Spec: `spec:184` ("Every command that writes is a dry run until `--write`").
- Code: `tadu/operation_argv.py:37-38`. `docs/agents.md:153` documents it; the spec and `docs/commands.md:53` do not. Not exercised (the session's MCP server is read-only).
- Change: one spec sentence.

### B-14 low. `add` without `--created-by` and `$TADU_ACTOR` writes no `created_by`, silently

- Spec: `spec:84` ("set by `tadu add`"). Code: `tadu/new_task.py:46`. Reproduced.
- Matters for `docs/specs/doctor-direction-auto-ready-labels.md`: an absent `created_by` counts as a person.
- Change: spec ("when the actor is known"), or print a note.

### B-15 low. `--result` is dropped without a word when the close cancels

- Code: `tadu/closed_task.py:36-37` returns before `result` is read (`:38`). Format 1 keeps it.
- Change: refuse `--result` with `--resolution`, or store it (A-11 decides whether a cancelled task may hold `result`).

### B-16 low. Spec and docs gaps

- The spec's command table (`spec:187-198`) has no `mark`, `next`, `inbox`, `urgent`, `prime`, `changes`, `sync`, `doctor`, `mcp`, `hook`; `spec:87` nevertheless defines behaviour of `next`, `inbox` and `urgent`.
- `docs/commands.md:14-18` says `mark --kind` is refused on a task backlog (reproduced: "tadu mark: a task backlog takes no --kind"); `docs/commands.md:635-638` says `--kind` and `--check-on` set the keys.
- `docs/commands.md:128`: "Both carry the v5 marker"; the next line and the code say v6.
- `spec:169`: `ready` lists "open tasks"; `tadu/ready_cards.py:29` lists pending and in progress only, so a blocked task whose blockers all closed (J014) is not listed.
- `spec:178` says "at least 8 hex digits", messages and help say "10 characters" (the same thing counting `t-`).
- `docs/commands.md` (`--history` row): "closed items of all time"; cancelled ones still need `--include-cancelled` (`tadu/card_matches.py:31-33`).
- `tadu hook --help` lists `codex`; `docs/commands.md` has no section for it.

### B-17 low. Exit codes and streams

- Not found: `show` exits 1; `set`, `claim`, `close` exit 2. `list /nonexistent` exits 0, `doctor /nonexistent` exits 1.
- `migrate --recover` on an already recovered backlog exits 0 and prints on stdout; other refusals exit 2 on stderr.
- A dry run always exits 0, so `tadu fmt` cannot be used as a check in CI.
- Summaries of `next`, `inbox`, `urgent` and paging notes go to stderr; status lines of `add`, `set`, `claim`, `close` and the `similar` lines `add` prints go to stdout.
- Change: document the table of exit codes once in `docs/commands.md`; pick one code for "no such item".

### B-18 Confusing messages

Each line: the message as printed, where, and a proposed wording.

| # | Message today | Where | Problem | Proposed |
|---|---|---|---|---|
| 1 | `<id> is already cancelled` | `tadu/closed_task.py:28` | no way forward; full id | `<short id> is already cancelled (closed <day>); tadu reopen <short id> puts it back` once reopen exists; until then name `tadu set` for corrections |
| 2 | `state: use tadu close to close a task` | `tadu/apply_task_change.py:41-43` | also printed for a typo (`state=pendng`) and for `state=` | `state: 'pendng' is not one of pending, in_progress, blocked` and, for done/cancelled, `state: set cannot close a task; use tadu close --id ID --evidence ...` |
| 3 | `refused, the task would be invalid: an open task cannot have closed; an open task cannot have result` | `tadu set <closed> state=pending`, `tadu/task_rule_problems.py:22` | leaks the validator; hides that reopening is not possible | `<short id> is closed; a closed task cannot be reopened with set` |
| 4 | `N to check` | `tadu next`, `tadu/section_counts.py:7`, `tadu/card_section.py:10` | counts every `kind: later` item, whatever its `check_on` | see `docs/specs/next-deferred-vs-due-checks.md` |
| 5 | `N not before a later date` | `tadu/run_next.py:44` | hard to parse | `N deferred to a later day` |
| 6 | `refused, the task would be invalid: evidence must be a list of strings without line breaks, one per line` | `tadu close --resolution ""`, `tadu/closed_task.py:36-39` | an empty `--resolution` falls into the done branch | `--resolution must not be empty` |
| 7 | `.: no todo/tadu.json; run tadu migrate, or tadu init --format 2` | `tadu set` in a `TODO.md` repository, `tadu/task_backlog_dir.py:16` | wrong remedy for someone who wants to change an item | add `; for a TODO.md item use tadu mark` |
| 8 | `a task backlog takes no --kind` | `tadu/format_refusal.py:29-30` | no next step | add `; use tadu set ID kind=...` |
| 9 | `--not-before and --defer-until are the same day here; give one` | `tadu/task_add_refusal.py:20` | printed when they differ | `--not-before and --defer-until set the same key and differ; give one` |
| 10 | `it is done`, `it is blocked: <full id>`, `it is deferred until <day>` | `tadu/claim_refusal.py:30-38` | terse, full id, only the in-progress case names a remedy | name the remedy: close/unblock first, or `tadu set ID defer_until=` |
| 11 | `<key>: give a task id, or at least its first 10 characters` | `tadu/locate_task.py:27` | same text for `T-5944cbe3` (case), `k-abc` (format 1 key) and a short prefix | say which: "ids are lowercase", "k- keys belong to TODO.md" |
| 12 | `no such task` / `no item <key>` / `<key>: ambiguous: ...` / `<key> is ambiguous: ...` | `tadu/locate_task.py:39,52`, `tadu/shown_card.py:19,22` | four wordings for two situations; none says "add characters" | one wording each |
| 13 | `refused, the task would be invalid: created_by must be a person id or agent:<name>` | `tadu add` with a bad `$TADU_ACTOR` | does not name the variable | `$TADU_ACTOR 'bad actor' is not a person id or agent:<name>` |
| 14 | `<full id> '<title>': nothing blocks it now; decide whether it moves to pending` | close report, `tadu/waiting_report.py` | gives no command | append `: tadu set <short id> state=pending` |
| 15 | `open` in `tadu mark --state open` and the MCP `mark` enum | `tadu/mark_states.py:5` | means `pending`; the spec uses "open" for pending, in progress and blocked; `set state=open` is refused | accept `pending`, keep `open` as an alias |
| 16 | `Check: items whose check date has come` | `tadu/section_titles.py:9` | heading is also used where the date has not come (`urgent`, per the next spec) | see `docs/specs/next-deferred-vs-due-checks.md` |
| 17 | `1 categories`, `0 file(s)`, `1 move(s)`, `4 task(s)` | `tadu/run_migrate.py:48`, `tadu/run_fmt.py:39`, `tadu/run_archive.py:37` | plural forms | one plural helper |
| 18 | `wrote <path>: no change` | `tadu set --write` with nothing to change | says "wrote" and rewrites the file | `nothing to change` |
| 19 | `Not before the day before which it cannot start` | `tadu/mcp_instructions.py:6` | hard to parse; the same concept is `defer_until`, `--not-before`, `Not before:`, "deferred" | pick one user word and use it in every message |
| 20 | `blocks`/`reopens` | `README.md`, `docs/agents.md` use "reopens" for unblocking | will collide with `tadu reopen` | say "unblocks" |

### Not verified in Part B

- B-13 and the board part of B-07 were read, not run.
- `tadu/command_handlers.py` is imported only by `tests/test_operations.py`; whether it is dead code in the package was not settled.

### Conforming (checked, no divergence)

Dry run until `--write` for `add`, `set`, `claim`, `close`, `mark`, `archive`, `fmt`, `migrate`, `init` on the CLI. `init --format 2` creates the config and rule block and is idempotent. `migrate` converts, removes the Markdown files and keeps `x-format-1-header`; `show --history` follows a task back to its Markdown item. `add` shows similar tasks first, sets `created` and `created_by` from `--created-by` or `$TADU_ACTOR`, maps `--kind`, `--check-on`, `--not-before`, and stores relation ids in full from a prefix. `set` handles `=`, `+=`, `-=`, `key=`; sets `started` once; refuses `tadu`, `id`, `started`, `closed`, `state=done`, `state=cancelled` and unknown keys. `claim` sets assignee, `in_progress` and `started`, and is refused for blocked, deferred, closed and someone else's task (B-03 excepted). `close` appends the closing keys, moves the file, reports waiting tasks and changes none; the three cancelling options work; a stopped close is finished with the closed file kept. `archive` moves files unchanged by the `closed` year; `fmt` clears J004. `list`, `show`, `ready`, `similar`, `feed` read both formats. A future `defer_until` hides a task from `ready`, `next`, `inbox` and `urgent` (`spec:87`, verified with one task of each kind). `ready` hides children at depth 2 of a deferred or later parent, and `--with-deferred-children` lists them. Ids are stored in full; an ambiguous prefix is refused with its candidates.

## Removed after re-verification

- "A slash in a task key walks into other folders" (was part of A-07): not confirmed, removed.
- "A bad `tadu.json` flags every type as undeclared" (A-13): only non-default types are flagged; corrected.
- "The `add` dry run prints an id the real write does not use": true, but a dry run cannot know the id; not a divergence.
- "`init --format 2` prints no dry-run hint" and "`--help` wording of `set --root`": not re-checked, left out.
- A-01 was first rated as reachable only by hand edit; B-02 shows `tadu close --evidence ""` reaches it, so it stays high.

## Backlog

Each actionable finding is recorded with tadu; the items carry this file's finding numbers in their notes.

Recorded on 2026-12-08 (titles as in the backlog):

- Refuse blank evidence, resolution and result, and validate Markdown lines after trimming (A-01, B-02)
- Make id, slug, actor and URI patterns reject a trailing newline (A-02)
- Refuse self relations and blocked_by cycles in tadu set and tadu close (B-01)
- Keep empty x- and unknown values and sort unknown keys in the canonical writer (A-03, A-04)
- Report C001 for a todo/ folder without tadu.json (A-06)
- Stop treating a task key as a glob pattern when locating a task (A-07)
- Let tadu show find a task closed before the done-days window (A-08, B-08)
- Make claim --force check a reason code instead of message text (B-03)
- Align the deferral rules of tadu next with tadu ready, and honour Not before in format 1 ready (B-04, B-05)
- Align the MCP instructions with the blocked_by workflow for decisions (B-09)
- Refuse an invalid archive policy in tadu archive and share the count with C006 (B-10)
- Let tadu set remove a dangling relation with -= (B-11)
- Print the short task id in next, inbox, urgent, prime and command messages (B-06)
- Warn when add, claim or set writes a task doctor will warn about (B-07)
- Fix the spec and docs gaps found by the 2026-12-08 conformance audit (A-09, A-16, B-12 to B-14, B-16)
- Reword the confusing CLI and doctor messages listed in the 2026-12-08 audit (B-18, A-14, A-15)
- Resolve the remaining low divergences of the 2026-12-08 conformance audit (A-05, A-10 to A-13, A-17, B-15, B-17)

## Status and what remains

This audit is complete for its two slices, but not every finding got the same depth of re-verification:

- Part A: the high and medium findings were re-checked against the code by a second reader, and A-01, A-02, A-03, A-04 and A-05 were reproduced by calling the functions. The low findings were re-checked by reading only.
- Part B: every finding was re-read against the cited lines by a second reader. The reproductions come from the first reviewer's throwaway backlog and were not run again.
- Not covered: the cross-repository `W` codes, the format 1 `T`, `L` and `F` codes, the board's JavaScript beyond the column-drop path, and `tadu mcp` and `tadu board` at runtime.
- The four design specs under `docs/specs/` did not get their independent adversarial pass: a usage limit stopped it. Each spec says so at the top.
