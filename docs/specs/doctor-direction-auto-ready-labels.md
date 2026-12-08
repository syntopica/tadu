# Spec: doctor checks for the `direction` and `auto-ready` label conventions

Status (2026-12-08): design draft, no code written. The citations in "Current behaviour" were checked by the author; the independent second pass that re-verifies every citation and attacks the design was cut short by a usage limit and has not been completed for this file. Re-check the `path:line` citations before implementing.

Backlog item: "Doctor checks for the direction and auto-ready label conventions". Done when: `tadu doctor` reports an error for a direction whose `created_by` starts with `agent:`, a warning for a direction without `done_when`, and a warning for an open `auto-ready` task whose parent is not an open direction or whose `done_when` has no backticked command; the spec documents both labels; tests cover each case. Consumer: syntopica/bot directed work discovery (`~/p/bot/docs/superpowers/specs/2026-12-01-directed-work-discovery-design.md:66-133`, `:223-231`). Companion spec: [list-parent-filter.md](list-parent-filter.md). The existing plan is `docs/superpowers/plans/2026-12-01-direction-labels.md`, Task 2.

## Summary

Two labels get a documented meaning and three doctor findings, all on format 2 backlogs:

- `direction`: a goal a person declares. Only an open task counts. J024 (error) when `created_by` starts with `agent:`; J025 (warning) when it has no `done_when`.
- `auto-ready`: a task an agent moved to `ready` on its own authority. J026 (warning) when the open task's parent is not an open direction, or its `done_when` has no backticked command.

The checks run in the set-level pass (`tadu/task_set_findings.py`) because J026 needs the parent's state. No format change, no schema change: both labels are already valid slugs. Only a person's `created_by` is trusted to mark an owner direction, which is a convention, not a security boundary (bot's design says so at `:233-242`).

## Current behaviour

- Doctor on a task backlog runs `check_task_backlog` first (`tadu/doctor_checks_for.py`, `tadu/check_task_backlog.py`), which calls `task_backlog_findings(root, today)` (`tadu/task_backlog_findings.py:27-53`). That function reads every file of `open/`, `closed/` and `archive/` (`tadu/checked_task_files.py:21-28`), builds `by_id` of every readable task (`tadu/task_backlog_findings.py:32-43`) and a `valid` list of tasks that are writable (not from a newer format, J002) and have no J003 (`:44-45`). Per-file findings run for each valid task (`:46-49`), then `task_set_findings(tuple(valid), by_id)` runs once (`:50`).
- `task_set_findings` (`tadu/task_set_findings.py:16-29`) loops over `valid` calling `task_reference_findings` and `task_blocking_findings` (`:21-23`), then adds J013 cycles. This is where a per-task finding that needs another task's state lives. `task_blocking_findings` (`tadu/task_blocking_findings.py:17-43`) is the model: it returns `()` for a non-open task at `:21`, reads a target through `by_id` at `:25`, and builds `Finding(code, severity, path, 0, message)` (`tadu/finding.py:9-16`; line 0 means the whole file).
- J023 is the other model for an open-only finding: `tadu/task_contradiction_findings.py:27-28` returns `[]` unless `state` is in `OPEN_TASK_STATES` (`tadu/task_states.py:6`: pending, in_progress, blocked). It runs per file, with the `valid` tasks (`tadu/task_backlog_findings.py:49`).
- Closed tasks cannot be changed: `tadu set` does not close or reopen, and no reopen command exists (see the open item "Let a decision be closed as decided, and let a wrongly closed item be reopened"). A finding on a closed task could therefore never be cleared, which is why open-only is the convention for J023 and must be for J024 to J026.
- `labels` is a list of slugs matching `^[a-z0-9][a-z0-9-]*$` (`tadu/label_pattern.py:7`, `tadu/task_value_checks.py:34`; schema `spec/task.v2.schema.json:70-79`), so `Direction` or `auto_ready` is a J003 error and the task never reaches the new check. `direction` and `auto-ready` are valid slugs; `tadu list --label direction` already filters by label (`tadu/card_matches.py:21`).
- `created_by` is `person id or agent:<name>`: `^(agent:)?[a-z0-9][a-z0-9-]*$` (`tadu/actor_pattern.py:7`, `tadu/check_task_actor.py:11-15`, `tadu/task_value_checks.py:37`). `tadu add` writes it from `--created-by` or `$TADU_ACTOR` and leaves the key out when neither is set (`tadu/new_task.py:46`; `spec/todo-format-v2.md:84`: "set by `tadu add`"). So a value of exactly `agent:` is a J003 error and never reaches the new check, and a missing key is common.
- `done_when` is a non-empty list of one-line strings (`tadu/check_task_lines.py:8-17`); an empty list or an empty key is J003 (a key without a value is left out, `spec/todo-format-v2.md:68-69`). A line may be `""` (blank). Fenced code is stored as ordinary lines.
- A task's `parent` is a full task id (`tadu/task_field_kinds.py:18`, `tadu/task_value_checks.py:41`). A parent that is not in the backlog is J012, an error (`tadu/task_reference_findings.py:22-24`); the task pointing to itself is J020 (`:20-21`).
- Severity and exit code: `run_doctor` prints every finding and returns 1 only when some finding has severity `error` (`tadu/run_doctor.py:23-31`). A warning never fails doctor, a hook, or a pre-commit gate built on its exit code (`docs/doctor.md:27-28`).
- Codes are documented in two tables, `spec/todo-format-v2.md:209-240` and `docs/doctor.md:269-295`, and `tests/test_documented_codes.py:16-20` asserts that every `"X000"` string found in `tadu/*.py` is a row of `docs/doctor.md` and that there are exactly 62.
- Format 1 (`TODO.md`) backlogs run the `T`, `L`, `F` checks, not the `J` checks (`docs/doctor.md:37-38`); the labels there are the `Labels:` field with no convention.
- The doctor per-file checks are cached per file (`tadu/checked_task_files.py:21-28`, `cached_payloads(..., "checks", ...)`), while set-level findings are computed on every run (`tadu/task_backlog_findings.py:50`). New set-level findings therefore need no cache version handling.

### Where the existing plan is wrong or incomplete

- It adds the three codes to `spec/todo-format-v2.md` only. `tests/test_documented_codes.py:16-20` requires the rows in `docs/doctor.md` and changes the expected total from 62 to 65; without both edits the gate fails. `docs/doctor.md:295` is where the rows go.
- `is_open_direction` ignores `kind`. Bot's definition says "A direction with `kind: later` is paused and counts as not open" (`~/p/bot/.../directed-work-discovery-design.md:79-80`). A child of a paused direction should not be called auto-ready under an open direction. This spec treats `kind: later` as not open for J026 only.
- `has_acceptance_command` matches "some line matches `` `[^`]+` ``". That regex accepts a whitespace-only span (`` ` ` ``), contradicting the plan's own constraint "a backticked, non-empty span". This spec requires a non-blank span.
- J026 on an auto-ready task whose parent is missing would repeat J012. The plan reports both. This spec reports J012 only for the parent part.
- The plan names no test for the exit code (J024 gives exit 1, J025 and J026 exit 0), for `created_by` absent or `agent:`, for a `kind: later` direction, or for the missing-parent case. The J003 interplay (an invalid task is skipped) is not mentioned.
- The plan says `task_label_findings` "checks only open tasks" yet its test list has no closed auto-ready or closed direction test for J024/J025 on the auto-ready side. This spec lists both.
- Task 3 asserts the installed CLI is "an editable install of this checkout"; unverified here (the tool lives in `~/.local/share/uv/tools/tadu`). Check `tadu --version` after the release rather than assuming.

## Spec text change

`spec/todo-format-v2.md`: new rows in the Doctor table after line 239 (J023), before I001:

```markdown
| J024 | error | an open task labelled `direction` has a `created_by` that starts with `agent:`; only a person declares a direction |
| J025 | warning | an open task labelled `direction` has no `done_when` |
| J026 | warning | an open task labelled `auto-ready` whose `parent` is not an open direction, or whose `done_when` has no backticked command |
```

`spec/todo-format-v2.md`: a new section "Label conventions" between "Relations" (ends line 172) and "Ids" (line 174):

```markdown
## Label conventions

Labels are free topic slugs, but two have a meaning that agents and `tadu doctor` rely on. Both are lowercase slugs written exactly as shown.

- `direction`: a goal a person declares, such as "Reach 100 percent coverage". It is a task with a title that states the goal and a `done_when`, which may include a backticked acceptance command. It counts as a person's direction when `created_by` is absent or does not start with `agent:`. An agent never writes this label. A direction with `kind` `later` is paused: it is not an open direction. A direction is not work to dispatch; its children are.
- `auto-ready`: a task an agent moved to `queue` `ready` itself, without a person, under an open direction. Its `parent` is that direction, and its `done_when` has at least one line with a backticked shell command, the acceptance command. `tadu list --label auto-ready` lists them.

An open direction is an open task (`pending`, `in_progress` or `blocked`) with the label `direction` and a `kind` other than `later`. A backticked command is a span between two single backticks on one line that holds something other than whitespace; text in a fenced block does not count unless its own line holds such a span.

`tadu doctor` checks open tasks only (J024 to J026); a closed task cannot be corrected, so it is never judged. The labels are conventions of format 2; a `TODO.md` backlog has no check for them. A person's `created_by` is not authentication: anyone who runs `tadu add --created-by` can write it, and git history is the record of who did.
```

`docs/doctor.md`: the same three rows after line 295 (J023), in that file's wording:

```markdown
| J024 | error | an open task labelled `direction` has a `created_by` that starts with `agent:`; only a person declares a direction |
| J025 | warning | an open task labelled `direction` has no `done_when` |
| J026 | warning | an open task labelled `auto-ready` whose `parent` is not an open direction (open, labelled `direction`, `kind` not `later`), or whose `done_when` has no line with a backticked command |
```

`docs/doctor.md:37-38` (the list of what `doctor` runs on a task backlog) needs no change. `tests/test_documented_codes.py:20`: `62` becomes `65`.

`spec/todo-format-v2.md:81`, the `labels` row, gains a pointer: `topics and epics; two are conventions, see [Label conventions](#label-conventions)`.

## CLI interface

No new flag or command. `tadu doctor [PATHS] [--json]` prints three more kinds of finding, in the existing form `path:line: severity CODE message` (`tadu/format_finding.py`), line `0`, path the task file. With `--json`, one object per finding with keys `code`, `severity`, `path`, `line`, `message` (`asdict` of `Finding`, sorted keys).

Messages, verbatim (`<name>` is the `created_by` value, `<id>` the parent id):

```text
todo/open/<id>.json:0: error J024 direction made by agent:bot: only a person declares a direction
todo/open/<id>.json:0: warning J025 direction has no done_when
todo/open/<id>.json:0: warning J026 auto-ready but it has no parent
todo/open/<id>.json:0: warning J026 auto-ready but its parent is not an open direction
todo/open/<id>.json:0: warning J026 auto-ready but done_when has no backticked command
todo/open/<id>.json:0: warning J026 auto-ready but its parent is not an open direction; done_when has no backticked command
```

A task with both reasons gets one J026 with the reasons joined by `; `. J026 never repeats J012: when `parent` is set but absent from the backlog, the parent part is left out and J012 stands alone; the command part is still reported.

Exit code: `1` when any J024 is reported (it is an error, `tadu/run_doctor.py:30-31`), else `0`; J025 and J026 alone exit `0`. A repository that already holds an open agent-made direction turns red on upgrade: the remedy is to remove the label (`tadu set <id> labels-=direction --write`), or to close the task. That is the intended effect.

### Implementation shape (one exported unit per file)

- `tadu/is_direction.py`: `is_direction(task) -> bool`, `"direction" in task_strings(task, "labels")`.
- `tadu/is_open_direction.py`: `is_open_direction(task) -> bool`: `is_direction`, `state` in `OPEN_TASK_STATES`, `kind` not `later`.
- `tadu/acceptance_command_pattern.py`: the compiled pattern ``re.compile(r"`[^`\n]*[^`\s][^`\n]*`")``. A span is two backticks around text that holds a non-blank, non-backtick character.
- `tadu/has_acceptance_command.py`: `has_acceptance_command(lines: tuple[str, ...]) -> bool`, `any(pattern.search(line) ...)`.
- `tadu/direction_findings.py`: J024 and J025 for one open direction.
- `tadu/auto_ready_findings.py`: J026 for one open auto-ready task, given `by_id`.
- `tadu/task_label_findings.py`: `task_label_findings(file, by_id) -> tuple[Finding, ...]`; returns `()` unless the task is open; calls the two above.
- `tadu/task_set_findings.py:21-23`: one more line in the loop, `findings += task_label_findings(file, by_id)`.
- Remove nothing; `tadu/task_backlog_findings.py` is unchanged.

Rules in code terms: J024 when the task is an open direction and `created_by` (via `task_str`) starts with `agent:`. J025 when it is an open direction and `done_when` is absent (`task_strings` empty). J026 when the task is open, has `auto-ready` in labels, and (no `parent`; or `by_id.get(parent)` exists and `not is_open_direction(parent task)`; or no line has a command). A parent that is not in `by_id` adds no parent reason.

## Edge cases

- Closed direction (done or cancelled): no J024, no J025 (open-only, and uncorrectable). An open `auto-ready` child of it gets J026 (its parent is not an open direction). This is deliberate: closing a direction ends everything under it (`~/p/bot/...design.md:81-82`).
- Direction without `created_by`: a person's direction, no J024 (bot's design: empty counts as the owner, `:75-78`). `created_by: ana` or any slug not starting with `agent:`: same.
- `created_by` exactly `agent:`: invalid actor (`tadu/actor_pattern.py:7` needs a slug after the prefix), so the task is J003 and is in `by_id` but not in `valid` (`tadu/task_backlog_findings.py:44-45`); no J024. The J003 error already makes doctor exit 1.
- `created_by` `Agent:bot` or `agent:Bot`: J003 for the same reason. The prefix test is case-sensitive and exact because the pattern admits only lowercase.
- Direction without `done_when`: J025 (a key without a value is omitted). A `done_when` present but only blank lines such as `[""]`: it passes `check_task_lines`, and is not J025; the convention asks for a `done_when`, not for content. The J026 command test is where content matters. Recommended and kept.
- Auto-ready with no `parent`: J026 `auto-ready but it has no parent`.
- Parent missing from the backlog: J012 error on the child; J026 shows only the command reason when that fails. No double report.
- Parent chain depth: only the direct parent is judged. An auto-ready task under a plain task under a direction gets J026, because its parent is not a direction. A direction whose own parent is anything is not judged.
- Parent in `closed/` or `archive/`: closed, so not an open direction, J026. Archived parents are in `by_id` because `checked_task_files` reads `archive/` (`tadu/checked_task_files.py:21-28`).
- Parent that is itself `auto-ready` or labelled both `direction` and `auto-ready`: judged by the direction rule only. A direction labelled `auto-ready` with no parent gets J026; that label on a direction is a mistake and is reported as one.
- Parent with an invalid label list (J003) or from a newer format (J002): it is in `by_id`, and its `labels`, `state` and `kind` are read through `task_strings` and `task_str`, which return empty values for a wrong type (`tadu/task_str.py:6-9`, `tadu/task_strings.py:6-11`). A readable direction is honoured; an unreadable one is not a direction and J026 follows.
- Two files with the same id (J007): `by_id` keeps the first (`tadu/task_backlog_findings.py:39-43`); the parent lookup uses it. J007 is the finding to act on.
- Auto-ready task that is closed: not judged (open-only); no J026. A closed task cannot be changed, and `tadu list --label auto-ready --history` still finds it.
- Auto-ready task that is `blocked` or `in_progress`: open, judged. The convention does not require `queue` `ready`, or `kind` `task`; those are bot's promotion conditions, not tadu's, and a task someone later moved back to `backlog` keeps its label as a record.
- Empty backticks (`` `` ``), a lone backtick, an unterminated span (`` `pytest ``), and whitespace-only (`` ` ` ``): not a command.
- Double backticks: ``` ``pytest`` ``` counts, because the inner `` `pytest` `` is a span the pattern finds. The same pattern also accepts ``` ``a `b` c`` ``` through its inner span. Accepted: the pattern is a lint, not a Markdown parser.
- Fenced block: ```` ```bash ```` then `pytest` then ```` ``` ```` as three lines has no backticked span on any line, so it does not count. A line inside a fence that itself holds a span (for example a quoted `` `make test` `` in prose lines) counts; the check does not track fences, a limit worth a code comment (`shortcut: no fence tracking, upgrade if a consumer needs a command inside a fence`).
- Several lines: one command line is enough; bot runs every backticked line (`~/p/bot/...design.md:131-133`), but doctor only checks that one exists.
- Label case: only the exact slug `direction` or `auto-ready`. `Direction` and `auto_ready` fail the label pattern (J003); `directions` is a different label and is ignored.
- Format 1 backlog: no J checks, no label checks; `docs/doctor.md:37-38`. After `tadu migrate` the conventions apply.
- Task from a newer format (J002, `writable` false): not in `valid`, so it gets no J024 to J026, as it gets no other per-task finding from `task_set_findings`. It is still read as a parent.
- A task that fails J003 for another reason (for example a bad `due`): skipped entirely; the label checks wait until it is valid.
- Severity and exit: J024 error exits 1, so a pre-commit or CI doctor gate (`docs/doctor.md` "Enforce it") fails on an agent-made open direction; J025 and J026 are warnings and never fail it. Worth stating in the PR that an upgrade can turn a gate red once, with the one-line remedy above.
- Workspace and several repositories: findings are per repository root; a parent in another repository is J012 anyway.
- Performance: one `by_id` lookup per open auto-ready task; no extra file reads.

## Tests to add

New file `tests/test_task_label_findings.py`, in the style of `tests/test_task_contradiction_findings.py:1-14` (helper `findings(tmp_path, *tasks)` calling `task_backlog_findings(task_backlog(tmp_path, list(tasks)), TODAY)` and returning `(code, severity, message)` for codes J024 to J026; `TODAY = date(2026, 11, 16)` as at `:9`). Fixtures: `sample_task(number, state, **overrides)` (`tests/sample_task.py:1-17`), `sample_id(number)` (`:20-22`), `task_backlog` (`tests/task_backlog.py:8-20`). `sample_task` defaults give category `core`, declared by the default config (`tests/task_backlog.py:14`), so no J008. Where a test needs the whole finding list use the `codes` pattern of `tests/test_task_backlog_findings.py:16-17`.

- `test_agent_made_direction_is_an_error`: open, `labels=["direction"]`, `created_by="agent:bot"`, `done_when=["`make check` passes"]`: exactly one J024, severity `error`, message `direction made by agent:bot: only a person declares a direction`.
- `test_owner_directions_are_fine`: one direction with no `created_by`, one with `created_by="ana"`, both with a `done_when`: no J024, no J025.
- `test_direction_without_done_when_warns`: one J025, severity `warning`.
- `test_closed_direction_is_not_judged`: a `done` direction (add `created_by="agent:bot"` and no `done_when`): no J024, no J025.
- `test_invalid_actor_is_j003_not_j024`: `created_by="agent:"`: `codes` has J003 and no J024.
- `test_auto_ready_under_an_open_direction_with_a_command_is_fine`: direction 1 and child 2 (`labels=["auto-ready"]`, `parent=sample_id(1)`, `done_when=["`pytest` passes"]`): no J026.
- `test_auto_ready_without_a_command_warns`: `done_when=["it works"]`: one J026 with `auto-ready but done_when has no backticked command`; also with no `done_when` key.
- `test_blank_empty_and_unterminated_spans_are_not_commands`: parametrised over `"run `` then"`, ``"run ` ` then"``, ``"run `pytest"``: each one J026.
- `test_double_backticks_and_a_command_among_prose_count`: ``"``pytest``"`` and `["Intro.", "Run `make check`."]`: no J026.
- `test_a_fenced_block_alone_is_not_a_command`: `["```bash", "pytest", "```"]`: one J026.
- `test_auto_ready_under_a_closed_direction_warns`: direction `done`; child with a command: one J026 on the child (`auto-ready but its parent is not an open direction`), none on the direction.
- `test_auto_ready_under_a_paused_direction_warns`: direction with `kind="later"`: one J026 on the child, and none on the direction.
- `test_auto_ready_under_a_plain_parent_or_a_grandparent_warns`: parent without the label; and child, plain task, direction chain: one J026 each.
- `test_auto_ready_without_a_parent_warns`: `auto-ready but it has no parent`.
- `test_missing_parent_is_reported_once_as_j012`: `parent=sample_id(99)` with a command: `codes` is exactly `["J012"]`; with no command: `["J012", "J026"]` and the J026 message is the command one.
- `test_both_reasons_in_one_finding`: plain parent and no command: exactly one J026 with `; `.
- `test_closed_auto_ready_is_not_judged`: `done` task labelled `auto-ready`, no parent: no J026.
- `test_labels_are_exact_slugs`: `labels=["directions"]` and `["Direction"]`: no J024 to J026 (the second is J003).
- `test_newer_format_task_is_not_judged_but_can_be_a_parent`: a file with `"tadu": 3` under `open/` (as `tests/test_task_backlog_findings.py:50` writes one) is skipped (J002 only); a direction written that way as the parent of a valid auto-ready child still counts as an open direction.
- `test_doctor_exit_code_follows_severity`: `main(["doctor", str(root)])` with the `AGENTS.md` rule block line of `tests/test_task_backlog_findings.py:192` so no R finding intrudes: an agent-made direction exits 1 and prints `error J024`; a direction without `done_when` plus a failing auto-ready exits 0 and prints `warning J025` and `warning J026`; `--json` output of one of them parses with keys `code`, `severity`, `path`, `line`, `message`.

Unit tests, one file per unit, same style as the neighbours: `tests/test_has_acceptance_command.py` (the span cases above, without a backlog), `tests/test_is_open_direction.py` (open states, closed, kind later, no label). `tests/test_documented_codes.py:20` changes 62 to 65; `docs/doctor.md` gets the rows, or that test fails. Run the whole gate (`ruff`, `mypy`, `codeality-py check`, pytest with `--cov-fail-under=100`) once at the end, as the plan says; nothing here is run by this spec.

## Open questions for the owner

1. Should a direction with `kind` `later` count as not open for J026, as bot's design states? Recommendation: yes (this spec). The alternative, ignoring `kind`, would let doctor stay quiet about children of a paused direction that bot will not promote.
2. Should J024 apply to closed directions too, for audit? Recommendation: no. Closed tasks cannot be edited, so the error could never be cleared and doctor would stay red forever.
3. Should doctor also require `queue` `ready`, `kind` `task` or `created_by` `agent:...` on an `auto-ready` task? Recommendation: no. Those are bot's promotion rules; the label is a record that survives a later change, and doctor must stay a statement of the format.
4. Should a fenced command count as an acceptance command? Recommendation: no for now (one inline span per line, as bot's design words it: "a line with a backticked shell command"); revisit only if bot starts writing fenced `done_when`.
5. Which release carries both features? Recommendation: one minor release after both specs ship, as the plan says (`v0.3.0`), so bot pins one minimum version (`~/p/bot/...design.md:270-271`).
