# Direction labels Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Give tadu what bot's directed work discovery needs: `tadu list --parent ID`, and doctor checks for the `direction` and `auto-ready` label conventions.

**Architecture:** `--parent` is one more `ListQuery` criterion, matched against the relations a task item already carries. The label checks are one more per-task finding function that needs the whole backlog (a parent's state), so it runs from `task_set_findings` beside the blocking checks.

**Tech Stack:** Python 3, pytest, ruff, mypy, codeality-py.

**Spec:** `~/p/bot/docs/superpowers/specs/2026-12-01-directed-work-discovery-design.md`, section "Changes to Tadu (syntopica/tadu)". Format spec: `spec/todo-format-v2.md`.

## Global Constraints

- One exported unit per file, one responsibility; helpers get their own file and an explicit import (codeality-py enforces it).
- Coverage stays at 100% (`--cov-fail-under=100`).
- English everywhere; Conventional Commits; author `me@cristiandeluxe.dev`, existing user.name; no assistant attribution.
- Commit and push to `main` after `git pull --rebase origin main`; the lefthook pre-push gate must pass.
- Never edit `todo/` files by hand: close the two tasks with `tadu close --id ... --evidence ... --write`.
- Do not change the AGENTS.md rule blocks (`tadu/rule_block_v6*.md`).
- Label names are exact: `direction`, `auto-ready`. Codes: J024 error, J025 warning, J026 warning.
- A direction is owner-made when `created_by` is absent or does not start with `agent:`.
- An acceptance command is a backticked, non-empty span in a `done_when` line.

## Review Focus

- `--parent` with an id that has no children: prints nothing, exits 0.
- `--parent` with `--open`: closed children are left out.
- A direction with no `created_by` key: owner-made, no J024.
- A closed direction: its open `auto-ready` children get J026; the closed direction itself gets no J024/J025.
- A format 1 (`TODO.md`) backlog with `--parent`: no match, no error.

---

### Task 1: `tadu list --parent ID`

**Files:**
- Modify: `tadu/list_operation.py` (the `Param` list, after `milestone`)
- Modify: `tadu/list_query.py`, `tadu/query_from_args.py`, `tadu/query_matches.py`
- Test: `tests/test_list_parent.py` (new)

**Interfaces:**
- Produces: CLI flag `--parent ID` (exact full id); `ListQuery.parent: str | None = None`.

- [ ] **Step 1: Write the failing tests** in `tests/test_list_parent.py`, building a format 2 backlog with `task_backlog(tmp_path, [...])` and `sample_task`, and calling `tadu.cli.main(["list", <root>, "--parent", <id>, "--json"])`:
  - `test_parent_lists_only_its_children`: tasks 1 (parent), 2 and 3 (`parent=sample_id(1)`), 4 (no parent), 5 (`parent=sample_id(4)`); output ids == ids of 2 and 3.
  - `test_parent_with_open_leaves_out_closed_children`: child 2 pending, child 3 `done`; with `--open`, only 2.
  - `test_parent_without_children_prints_nothing`: exit 0, empty stdout.
  - `test_parent_on_a_format_1_backlog_matches_nothing`: the `repo()` TODO.md fixture style from `tests/test_run_list.py`; exit 0, empty stdout.
- [ ] **Step 2: Run** `pytest tests/test_list_parent.py -q`. Expected: FAIL (`unrecognized arguments: --parent`).
- [ ] **Step 3: Implement.** `Param("parent", "text", "children of this task id")`; copy `args.parent` in `query_from_args`; in `query_matches` add `query.parent is None or ("parent", query.parent) in extras.relations`.
- [ ] **Step 4: Run** `pytest tests/test_list_parent.py -q`, then the whole gate (`ruff check tadu tests && ruff format --check tadu tests && mypy tadu && codeality-py check && pytest --cov=tadu --cov-fail-under=100 -q`). Expected: all pass.
- [ ] **Step 5: Commit, push, close.** `git commit -m "feat(list): filter by parent with --parent"`; pull --rebase, push; `tadu close --id t-12282e0e --evidence "<sha>: tests/test_list_parent.py passes" --write`, commit the closed task file with `chore(backlog): ...` and push.

### Task 2: Doctor checks for `direction` and `auto-ready`

**Files:**
- Create: `tadu/task_label_findings.py`, `tadu/is_open_direction.py`, `tadu/has_acceptance_command.py`
- Modify: `tadu/task_set_findings.py` (call it inside the per-file loop)
- Modify: `spec/todo-format-v2.md` (code table rows J024-J026, and a short "Label conventions" paragraph near the labels key)
- Test: `tests/test_task_label_findings.py` (new)

**Interfaces:**
- Consumes: `TaskFile`, `Finding`, `OPEN_TASK_STATES`, `task_str`, `task_strings`.
- Produces:
  - `is_open_direction(task: dict[str, object]) -> bool`: state in `OPEN_TASK_STATES`, `"direction"` in `labels`, and `created_by` absent or not starting with `agent:`.
  - `has_acceptance_command(lines: tuple[str, ...]) -> bool`: some line matches `` `[^`]+` ``.
  - `task_label_findings(file: TaskFile, by_id: dict[str, TaskFile]) -> tuple[Finding, ...]`.

- [ ] **Step 1: Write the failing tests** in `tests/test_task_label_findings.py`, in the style of `tests/test_task_contradiction_findings.py` (`task_backlog_findings(task_backlog(tmp_path, tasks), TODAY)`, filter by code):
  - `test_agent_made_direction_is_an_error`: open task, `labels=["direction"]`, `created_by="agent:bot"`, `done_when=["x"]`: one J024, severity `error`.
  - `test_direction_without_done_when_warns`: open, `labels=["direction"]`, no `done_when`: one J025.
  - `test_owner_direction_without_created_by_is_fine`: open, `labels=["direction"]`, `done_when=["`make check` passes"]`: no J024/J025.
  - `test_auto_ready_under_open_direction_with_command_is_fine`: direction 1 as above; task 2 `labels=["auto-ready"]`, `parent=sample_id(1)`, `done_when=["`pytest` passes"]`: no J026.
  - `test_auto_ready_without_command_warns`: same, `done_when=["it works"]`: one J026.
  - `test_auto_ready_under_closed_direction_warns`: direction 1 `done`; task 2 as in the fine case: one J026 on task 2, and no J024/J025 on task 1.
  - `test_auto_ready_under_plain_parent_warns`: parent without the `direction` label: one J026.
  - `test_empty_backticks_are_not_a_command`: `done_when=["run `` then"]` on an auto-ready child: one J026.
- [ ] **Step 2: Run** `pytest tests/test_task_label_findings.py -q`. Expected: FAIL (no J024-J026 found).
- [ ] **Step 3: Implement** the three files. `task_label_findings` checks only open tasks. Messages: J024 `direction made by <created_by>: only a person declares a direction`; J025 `direction has no done_when`; J026 `auto-ready but <reason>`, where the reason is `its parent is not an open direction` or `done_when has no backticked acceptance command`. Wire it into `task_set_findings`. Add the three rows to the code table in `spec/todo-format-v2.md`, plus the paragraph: a task labelled `direction` is a goal a person declares (`created_by` absent or not `agent:`), with a `done_when`; `auto-ready` marks a task an agent moved to `ready` itself under an open direction, with a backticked acceptance command in `done_when`.
- [ ] **Step 4: Run** the test file, then the whole gate (as in Task 1). Expected: all pass.
- [ ] **Step 5: Commit, push, close.** `git commit -m "feat(doctor): check the direction and auto-ready label conventions"`; pull --rebase, push; `tadu close --id t-8b9d01f6 --evidence "<sha>: tests/test_task_label_findings.py passes" --write`, set its category to a declared one first if doctor reports J008 (`tadu set t-8b9d01f6 category=cli --write`), commit and push.

### Task 3: Release

- [ ] **Step 1:** Cut `v0.3.0` with the `brp-release` skill (minor: two features). Expected: tag pushed, changelog lists both features.
- [ ] **Step 2:** Confirm the installed CLI has the flag: `tadu list --help | grep -- --parent` (the uv tool is an editable install of this checkout).
