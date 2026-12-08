# `tadu next`: report deferred items apart from due checks

Status (2026-12-08): design draft, no code written. The citations in "Current behaviour" were checked by the author; the independent second pass that re-verifies every citation and attacks the design was cut short by a usage limit and has not been completed for this file. Re-check the `path:line` citations before implementing.

Status: proposal. Backlog item: "Report deferred tasks separately from due checks in tadu next".

Report that started it (CaseGPT, tadu 0.2.0): `tadu next` said 18 to check before an obsolete widget item was retired and 17 after, while `tadu inbox` listed one due check throughout.

## Summary

`tadu next` prints its summary on standard error, and counts every open `kind=later` item as "to check", whatever its `check_on`. `tadu inbox` lists a later item under Check only once its check day (or deadline) has come. The two commands use the same word for different sets, and `next` then sends the reader to `tadu inbox` for a list that does not hold them. The same holds for `kind=waiting` ("to chase"). A blocked task with a due `check_on` is counted as blocked by `next` and listed under Check by `inbox`.

Recommendation, no change to any item list or JSON:

- One shared predicate for "a check is due", used by `inbox` and by the `next` summary.
- The `next` summary reserves `to chase` and `to check` for items whose check is due, and counts the rest as `kept for later` (later) and `waiting with no follow-up due` (waiting). A blocked task with a due check is counted once, as `blocked with a check due`, and not in `blocked`.
- The pointer at the end names `tadu inbox` only when `inbox` would list something; otherwise it names `tadu list --open`.
- A testable equation ties `next` summary counts to `inbox` rows (below).
- Docs only; no spec text, rule block or MCP instruction change, so no rule block v7.

## Current behaviour

All lines read on 2026-12-08, checkout `main` at 3018dfd.

### The `next` summary

`tadu/run_next.py:26-54`:

- `:29` loads cards, problems and the person (`--person`, else the workspace `me`) through `tadu/attention_scope.py:18-24`.
- `:33` `chosen = next_cards(cards, person, today)`; `:34-37` print them (as JSON card objects with `--json`, else `format_card_line`). `tadu/next_cards.py:25-29` keeps open cards where `card_section(card) == "do"`, `held_by(card, person)` and not `is_deferred(card, today)`.
- `:38-39` `rest` = every open card not chosen.
- `:40` `others` = rest cards not held by the person.
- `:41` `later` = rest cards held by the person and `is_deferred` (a future `Not before:` / `defer_until`). Printed as `N not before a later date` (`:44`).
- `:42` `mine` = rest cards held by the person and not deferred.
- `:43` `section_counts([card_section(card) for card in mine])`.
- `:45` `N assigned to others`.
- `:47-52` the line printed to standard error: `nothing an agent can do alone` when nothing was chosen, then `not for an agent alone: <parts> (`tadu inbox` lists what waits on a person now)` (`:49`).
- Standard output carries only the chosen cards. `--json` prints one `card_json` object per chosen card (`tadu/card_json.py:13-48`) and no summary object, so the summary is text on stderr in every mode.

The section of a card, `tadu/card_section.py:10-18`: `KIND_SECTIONS = {"decision": "decide", "waiting": "chase", "later": "check"}`; any kind in that map wins; otherwise `blocked` when the state marker is `!`, else `do`. A `blocked` task of kind `later` or `waiting` is therefore a `check` or `chase` card, and `blocked` means `[!]` or `state=blocked` with no such kind. For tasks the marker comes from `state` only (`tadu/task_item.py:62`), `defer_until` fills `not_before` (`tadu/task_item.py:46`) and `kind` and `check_on` come straight from the file (`tadu/task_item.py:44-45`).

The words, `tadu/section_counts.py:7`: `VERBS = {"do": "to do", "decide": "to decide", "chase": "to chase", "check": "to check"}`; `:14` joins non-zero counts in the order do, decide, chase, check, blocked; `blocked` has no verb and prints as `N blocked`.

Nothing in `tadu/card_section.py`, `tadu/section_counts.py` or `tadu/run_next.py` reads `check_on` or `due`. So every `later` card that is held by the person, not deferred and not chosen is "to check".

### The inbox Check section

`tadu/inbox_cards.py:18-41`:

- `:30` skip cards not held by the person or `is_deferred`.
- `:32` `checked = fields.check_on is not None and fields.check_on <= today`.
- `:33` `overdue = fields.due is not None and fields.due <= today`.
- `:35-36` `decide` cards always; `chase` and `check` cards only when `checked or overdue`.
- `:37-38` a `do` or `blocked` card is listed under `check` when `checked` (the deadline does not count here).
- `:39-40` a `blocked` card, otherwise, when a person is named and assigned.
- Heading, `tadu/section_titles.py:9`: `Check: items whose check date has come`; `:8` `Chase: waiting on others, follow-up due`.
- Docs agree: `docs/commands.md:476` ("decisions, `waiting` and `later` items whose `Check on:` day or `Due:` deadline has come, any other item whose `Check on:` day has come, and the person's blocked tasks") and `docs/commands.md:500-501` ("what to check is the inbox's Check section").
- The tests say the same on purpose: `tests/test_inbox_cards.py:19` `make_card("check undated", kind="later")` and `:17` `make_card("chase undated", kind="waiting")` are absent from the expected lists at `:33-41` and `:45-53`.

Other consumers of the card section: `tadu urgent` prints `(card_section(card), card)` for items of high priority or with `due` or `check_on` within `--days` (`tadu/urgent_cards.py:28-35`), under the same headings; its window differs (future dates count) so it is a third, separate predicate, and not changed here. `tadu prime` counts `len(inbox_cards(...))` as "Waiting on a person" (`tadu/prime_briefing.py:33`), so it follows the inbox.

### Reproduction (read-only, this repository)

`tadu list --open --kind later --json .` lists five open `kind=later` tasks with `check_on`, `defer_until` and `due` all `null` (checked 2026-12-08). Then:

```
$ tadu next .        (stdout: the 4 open tasks of kind task; stderr:)
tadu next: not for an agent alone: 5 to check (`tadu inbox` lists what waits on a person now)
$ tadu inbox .       (stderr)
tadu inbox: nothing waits on a person
tadu inbox: `tadu next` lists 4 task(s) an agent can do alone
```

By the code: five cards reach `rest`, `held_by` is true (no assignees), `is_deferred` false, `card_section` gives `check`, `section_counts` prints `5 to check` (`tadu/run_next.py:42-43`). `inbox_cards` skips all five (`checked` and `overdue` are false, `tadu/inbox_cards.py:35-36`). The CaseGPT numbers follow: each later item adds one, retiring one removes one, and the inbox never moved.

### Case table

Held by the person, not `Not before`-deferred, not chosen by `next`, today = T:

| item | `next` summary today | `inbox` today | agree? |
|---|---|---|---|
| later, no `check_on`, no `due` | `to check` | not listed | no |
| later, `check_on` > T | `to check` | not listed | no |
| later, `check_on` <= T | `to check` | Check | yes |
| later, `due` <= T, no `check_on` | `to check` | Check (`overdue`) | yes |
| later, `check_on` > T and `due` <= T | `to check` | Check (`overdue`) | yes |
| waiting, no date | `to chase` | not listed | no |
| waiting, `check_on` > T | `to chase` | not listed | no |
| waiting, `check_on` <= T or `due` <= T | `to chase` | Chase | yes |
| decision | `to decide` | Decide | yes |
| blocked task (no kind), `check_on` <= T | `blocked` | Check (`tadu/inbox_cards.py:37-38`, wins over Blocked at `:39`) | different bucket |
| blocked task, no `check_on` | `blocked` | Blocked only with a named, assigned person | n/a |
| any kind, future `defer_until` | `not before a later date` | not listed (`:30`) | yes |
| do task, `check_on` <= T | chosen: printed in the list | Check | listed in both |

Not changed by this design but worth knowing: `next` does not consult `blocked_by` or a deferred parent (`tadu/next_cards.py:25-29`), unlike `tadu ready` (`tadu/ready_cards.py:24-35`, `spec/todo-format-v2.md:169-172`). A child of a `kind=later` parent is therefore a task for `next` and not for `ready`. See Edge cases.

## Design

Options:

1. Reword only: "to check" -> "later items". Cheapest, but waiting items keep the same defect, a blocked task with a due check stays invisible, and the pointer to `inbox` stays false.
2. Drop later and waiting from the summary. Rejected: the backlog item asks to preserve the full count of deferred items, and a silent drop would make a pile of later items invisible to an agent.
3. Share one predicate; split the buckets; make the pointer conditional. Recommended.
4. Add a summary object to `--json`. Rejected: breaks the "one JSON object per item" shape consumers parse (`docs/commands.md:63`), and the summary is stderr by design.

### Code shape (one unit per file)

- `tadu/check_is_due.py`: `check_is_due(card, today) -> bool`. For a `chase` or `check` card: `check_on <= today or due <= today`. For a `do` or `blocked` card: `check_on <= today`. For `decide`: false (decisions are listed regardless). This is `tadu/inbox_cards.py:32-33` and the two conditions at `:35` and `:37`, moved, with identical logic.
- `tadu/inbox_cards.py`: replaces its local `checked` and `overdue` with `check_is_due`; behaviour unchanged. `tests/test_inbox_cards.py` must pass untouched.
- `tadu/summary_bucket.py`: `summary_bucket(card, today) -> str`, for a card in `rest`, held, not deferred:
  - `decide` -> `decide`;
  - `chase` -> `chase` when `check_is_due`, else `idle`;
  - `check` -> `check` when `check_is_due`, else `kept`;
  - `blocked` -> `blocked_due` when `check_is_due`, else `blocked`;
  - `do` -> `do` (cannot happen: held, non-deferred `do` cards are all chosen; kept for totality).
- `tadu/section_counts.py`: new verbs and order. `VERBS` gains `"kept": "kept for later"`, `"idle": "waiting with no follow-up due"`, `"blocked_due": "blocked with a check due"`; `order = ("do", "decide", "chase", "check", "blocked", "blocked_due", "kept", "idle")`. `tests/test_section_counts.py:5-9` keeps passing (it uses only the old keys).
- `tadu/next_summary.py`: `next_summary(rest, person, today, *, inbox_lists: bool) -> str`, the body of `tadu/run_next.py:40-50` moved out so `run_next` is again one responsibility. It returns the text after `tadu next: `, or an empty string. It keeps `not before a later date` and `assigned to others` (`:41-45`) unchanged, and picks the pointer from `inbox_lists` (`bool(inbox_cards(cards, person, today))`, computed in `run_next`).
- `tadu/run_next.py`: calls `next_summary`.

### Wording

Parts, in order: `N to decide`, `N to chase`, `N to check`, `N blocked`, `N blocked with a check due`, `N kept for later`, `N waiting with no follow-up due`, `N not before a later date`, `N assigned to others`. (`to do` never appears.)

Why "kept for later" rather than "deferred": in this code base "deferred" already means a future `defer_until` (`tadu/is_deferred.py:13-16`, `spec/todo-format-v2.md:87`), which the summary prints as "not before a later date". Two meanings of one word in one line would recreate the problem.

Pointer (the parenthetical at `tadu/run_next.py:49`): `(`tadu inbox` lists what waits on a person now)` when `inbox_cards(cards, person, today)` is not empty, which is exactly when `tadu inbox` prints something; otherwise `(`tadu list --open` lists them)`. The test is the inbox's own result, not a list of buckets, so it stays true when a chosen task with a due check, or a blocked task of a named person, is what `inbox` lists. `run_next` already holds `cards`, `person` and `today`.

### Before and after

This repository today:

```
before: tadu next: not for an agent alone: 5 to check (`tadu inbox` lists what waits on a person now)
after:  tadu next: not for an agent alone: 5 kept for later (`tadu list --open` lists them)
```

A mixed backlog (1 decision, 3 later items: one due, one undated, one with a check next week; 2 waiting items: one undated, one due; 2 blocked tasks: one with `check_on` today, one without):

```
before: tadu next: not for an agent alone: 1 to decide, 2 to chase, 3 to check, 2 blocked (`tadu inbox` lists what waits on a person now)
after:  tadu next: not for an agent alone: 1 to decide, 1 to chase, 1 to check, 1 blocked, 1 blocked with a check due, 2 kept for later, 1 waiting with no follow-up due (`tadu inbox` lists what waits on a person now)
```

(`before`: the 3 later items and 2 waiting items all counted; the blocked task with a due check counted as one of the 2 blocked.) Note the blocked task with a due check appears once, in `blocked with a check due`, not in `blocked` and not in `to check`.

JSON: unchanged. Standard output and every `--json` object are byte-identical; only stderr text changes.

## Spec text change

- `spec/todo-format-v1.md` and `spec/todo-format-v2.md`: none. They describe files and field meanings (`check_on` at `spec/todo-format-v2.md:88`, `kind` at `:80`, `defer_until` at `:87`), and those meanings do not change. The four copies under `skills/*/references/` stay equal (`tests/test_skills_front_matter.py:36-55`) because nothing is edited.
- `spec/task.v2.schema.json:104` says "tadu inbox lists it once the day has come". True, unchanged.
- Rule block v6 (`tadu/rule_block_v6.md:37-42`, `tadu/rule_block_v6_tasks.md:35-39`): unchanged. They say "Take work with `tadu next`; `tadu inbox` lists what waits on a person"; both stay true. No v7: a bump would give every synced repository an `R004` warning (`tadu/classify_rule_block.py:24-26`) for a stderr wording.
- MCP instructions (`tadu/mcp_instructions.py:17-18`): "call `next` and work through its tasks ... Never act on a decision, waiting or later item" is unchanged and still correct.
- `docs/commands.md`, section `next, inbox, urgent`:
  - After line 471 add: "The line `next` prints on standard error counts what is left open. `to decide`, `to chase` and `to check` count only items `inbox` would list (their check day or deadline has come); a `later` item whose check day has not come is `kept for later`, a `waiting` item with no follow-up due is `waiting with no follow-up due`, and a blocked task with a due `check_on` is counted as `blocked with a check due`. `not before a later date` counts items with a future `Not before:` / `defer_until`."
  - Line 475 (`tadu next` row) stays as it is. Line 476 (`tadu inbox` row) gets, at the end: "`later` and `waiting` items whose check day has not come are not listed; `next` counts them apart".
  - After line 501 add the equation under "Agreement between `next` and `inbox`" in plain words (below).
- `CHANGELOG.md` Unreleased > Changed: one bullet, "The summary `tadu next` prints on standard error counts later items whose check day has not come as `kept for later`, and waiting items with no follow-up due apart from `to chase`, so `to check` and `to chase` agree with `tadu inbox`. Standard output and `--json` are unchanged."

## CLI interface

No new flag, command or MCP tool. `tadu next`, `tadu inbox`, `tadu urgent` and `tadu prime` keep their arguments, exit codes (`0`; `2` on a bad scope, `tadu/run_next.py:30-32`) and standard output. MCP `next` returns `out + err` text (`tadu/mcp_call.py:27-29`), so MCP clients see the new wording.

Only the standard error summary changes, as shown in Before and after. The strings, verbatim:

| key | text |
|---|---|
| decide | `N to decide` |
| chase | `N to chase` |
| check | `N to check` |
| blocked | `N blocked` |
| blocked_due | `N blocked with a check due` |
| kept | `N kept for later` |
| idle | `N waiting with no follow-up due` |
| (existing) | `N not before a later date`, `N assigned to others` |

### The invariant

Let T be today, P the person (or none). Let H be the open cards held by P (`tadu/held_by.py:11-14`) and not `is_deferred` at T. Let `chosen` = `next_cards`, `rest` = open cards minus `chosen`, `I` = `inbox_cards`, and `due(c)` = `check_is_due(c, T)`. Let S be the counts in the summary. Then:

1. `S.decide = |I[decide]|`.
2. `S.chase = |I[chase]|`.
3. `S.check + S.blocked_due + |{c in chosen : due(c)}| = |I[check]|`. (Every `do` card with a due `check_on` is chosen by `next`, so it is printed by `next` and listed by `inbox`; the blocked cards with a due `check_on` are the ones the summary counts as `blocked_due`.)
4. `S.kept + S.idle = |{c in H : kind in (later, waiting) and not due(c)}|`.
5. `S.decide + S.chase + S.check + S.blocked + S.blocked_due + S.kept + S.idle + S.not_before + S.others = |rest|`. (A partition: every uncounted-by-list card is in exactly one bucket; no item is dropped.)

`I[blocked]` (a named, assigned person's blocked tasks) is deliberately outside the equation: `inbox` shows it only for a named person, `next` counts blocked tasks for everyone.

## Edge cases

- `later` with no `check_on` and no `due`: `kept for later`; not in inbox. (The CaseGPT case.)
- `later` with a future `check_on` and no due: `kept for later`.
- `later` with `check_on` today or past, or `due` today or past: `to check`, listed by inbox.
- `later` with `due` <= T and `check_on` > T: `to check` and listed (inbox counts `overdue`, `tadu/inbox_cards.py:33,35`).
- `waiting` with the same dates: same, with `to chase` / `waiting with no follow-up due`.
- `blocked` task (no kind) with a due `check_on`: counted once, as `blocked with a check due`; listed by inbox under Check (`tadu/inbox_cards.py:37-38`). A `blocked` task with a `due` deadline but no `check_on`: `blocked` (`due` does not make a check, `:37`).
- A task that is blocked and kind `later` or `waiting`: it is a `check` or `chase` card by kind (`tadu/card_section.py:16-17`), so the kind rules apply.
- `defer_until` / `Not before:` in the future on any kind: `not before a later date` first; it wins over every kind bucket, as at `tadu/run_next.py:41` and `tadu/inbox_cards.py:30`. A deferred later item that is also past its check day stays in `not before a later date`.
- Assigned only to others: `assigned to others`, whatever its kind (`tadu/run_next.py:40`).
- Children of a deferred or `later` parent: unchanged by this design. They are ordinary `do` cards and `next` prints them; `tadu ready` leaves them out (`tadu/ready_cards.py:24`, `spec/todo-format-v2.md:169-172`). That disagreement is a separate finding to record; fixing it changes the `chosen` list and is out of scope here.
- A pending task with an open `blocked_by` task: `next` prints it (no `blocked_by` check in `tadu/next_cards.py:25-29`) and doctor warns `J015`. Out of scope, same finding.
- Several repositories (workspace mode): `attention_scope` loads all cards and the workspace `me` (`tadu/attention_scope.py:22-23`), then everything above holds over the union; counts are totals, not per repository. `--repository` narrows before counting (`tadu/load_cards.py:30-34`).
- Format 1: cards come from `TODO.md` items with `Kind:`, `Check on:`, `Not before:` (`spec/todo-format-v1.md:273,323-326`) and take the same code path; `[!]` is `blocked` (`tadu/card_section.py:18`). Nothing format-specific, so tests cover both with `tests/attention_repo.py`.
- Empty `rest`: no summary line (`tadu/run_next.py:51-52`); unchanged.
- Nothing chosen and only `kept for later` left: `tadu next: nothing an agent can do alone; not for an agent alone: 5 kept for later (...)` (the existing `head` join, `tadu/run_next.py:47-50`). Reads right: the agent has no work.

## Tests to add

Fixtures: `make_card(title, state, column, **fields)` at `tests/card_samples.py:35-50` (fields pass to `ItemFields`: `kind`, `check_on`, `due`, `not_before`, `assignees`); `attention_repo(root, backlog)` at `tests/attention_repo.py:12-24` (a format 1 repository `shop` in a workspace, `me = "bo"`); `sample_task` at `tests/sample_task.py:1-17` and `task_backlog` at `tests/task_backlog.py:8-20` for format 2; dates far from today as `tests/test_run_next.py:63` does (`2999-01-01`), and `2020-01-01` for a past day, so the CLI tests never depend on the clock.

New files:

- `tests/test_check_is_due.py`: `test_a_later_item_is_due_on_its_check_day_or_its_deadline_only`, `test_a_waiting_item_follows_the_same_rule`, `test_a_do_or_blocked_item_is_due_on_its_check_day_only_not_its_deadline`, `test_a_decision_is_never_a_due_check`, `test_a_future_or_missing_date_is_not_due`. Cards from `make_card`, `TODAY` as in `tests/test_inbox_cards.py:7`.
- `tests/test_summary_bucket.py`: one test per row of the case table, plus the unreachable `do` bucket called directly.
- `tests/test_next_summary.py`: `test_undated_future_and_due_later_items_are_counted_apart`, `test_a_blocked_task_with_a_due_check_is_counted_once_as_blocked_with_a_check_due`, `test_a_waiting_item_with_no_follow_up_due_is_not_to_chase`, `test_not_before_wins_over_every_kind`, `test_the_pointer_names_inbox_only_when_inbox_lists_something` (both branches), `test_a_chosen_task_with_a_due_check_keeps_the_inbox_pointer`, `test_the_buckets_partition_rest` (invariant 5).
- `tests/test_next_inbox_agree.py`: `test_next_summary_and_inbox_agree_on_due_checks` runs `main(["next", repo])` and `main(["inbox", repo, "--json"])` on one repository holding every case of the table, parses the numbers out of stderr and the `section` keys out of stdout, and asserts invariants 1 to 4. Run it twice: with `attention_repo` (format 1) and with a `task_backlog` of `sample_task(n, kind="later", check_on="2999-01-01")` and friends (format 2, `kind` and `check_on` are real keys, `spec/todo-format-v2.md:80,88`).

Extend existing tests:

- `tests/test_run_next.py`: `test_a_later_item_is_kept_for_later_not_to_check` beside `tests/test_run_next.py:60-70` (assert the exact new stderr line); `test_a_due_check_is_still_to_check`; `test_next_json_output_is_unchanged_by_later_items` (stdout of `--json` identical with and without the later items). Currently no test in this file uses kind `later` at all.
- `tests/test_run_next.py:67-70` (`test_an_item_not_started_yet_is_counted_apart`): its expected stderr ends with the inbox pointer; with only a `not before` item the inbox lists nothing, so it becomes `(`tadu list --open` lists them)`. This is the one existing assertion the change breaks; `tests/test_run_next.py:20-21`, `:32` and `test_nothing_to_do_says_so` keep passing (a decision or an overdue `Due:` waiting item is in the inbox).
- `tests/test_section_counts.py:5-9`: add the three new keys and the order.
- `tests/test_inbox_cards.py:9-25`: no new expectation; it must pass unchanged after the refactor (guards `check_is_due`).
- `tests/test_prime_briefing.py` / `tests/test_prime.py`: unchanged; they must pass (prime does not print the summary).

## Open questions for the owner

1. Wording: `kept for later` and `waiting with no follow-up due`, or "deferred" as the backlog item says? Recommend `kept for later`: "deferred" already names `defer_until` in `tadu/is_deferred.py` and in the same line (`not before a later date`).
2. Should `waiting` items get the same treatment as `later`? The backlog item only names `later`; `waiting` has the identical defect (`to chase` for items `inbox` does not list). Recommend yes, in this change; it is the same predicate.
3. Should a blocked task with a due `check_on` be counted once as `blocked with a check due`, or stay in `blocked`? Recommend the separate count: it keeps the partition exact and makes equation 3 testable, and it matches what the backlog item asks ("should not disappear into a misleading due-check bucket").
4. Should the pointer change at all? Recommend yes: pointing at `tadu inbox` when it will say `nothing waits on a person` is the confusing part of the report. The pointer follows the inbox's own result, so it cannot disagree with it.
5. Record separately (not in this change): `next` ignores `blocked_by` and deferred parents, unlike `ready`. Recommend a backlog item; fixing it changes which tasks agents are told to do and deserves its own review.
