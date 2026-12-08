# Spec: `tadu list --parent ID`

Status (2026-12-08): design draft, no code written. The citations in "Current behaviour" were checked by the author; the independent second pass that re-verifies every citation and attacks the design was cut short by a usage limit and has not been completed for this file. Re-check the `path:line` citations before implementing.

Backlog item: "Filter tadu list by parent with --parent ID". Done when: `tadu list --parent <id> --json` prints exactly the open and closed children of that task (with `--open`, only open ones), covered by a test. Consumer: syntopica/bot directed work discovery, section "Changes to Tadu" (`~/p/bot/docs/superpowers/specs/2026-12-01-directed-work-discovery-design.md:223-226`). Companion spec: [doctor-direction-auto-ready-labels.md](doctor-direction-auto-ready-labels.md). The existing plan is `docs/superpowers/plans/2026-12-01-direction-labels.md`, Task 1.

## Summary

Add one filter to `tadu list`: `--parent ID` keeps the cards whose `parent` relation is that task. It is declared once as a `Param`, so the command line, the MCP `list` tool and the board's `/api/op/list` all get it with no extra code. The argument is resolved the way `tadu show` resolves a key (full id, unique prefix of 10 characters or more, or the repository-qualified key `list` prints), so a value copied from `list` output works. Which closed children appear is decided by the existing `--done-days`, `--history` and `--open` flags and by the cancelled-card rule, not by the new filter. No format change, no new doctor code.

## Current behaviour

How a list call runs, end to end:

- `list` is declared once in `tadu/list_operation.py:12-57`. Its `Param` tuple drives argparse (`tadu/add_operation_parser.py:27-37`, `tadu/param_arguments.py:15-27`), the MCP tool schema (`tadu/operation_tool.py:21-29`, `tadu/tool_params.py:16-21`) and the board call (`tadu/board_call.py:46-47` runs `run_operation`, the same path as MCP).
- The filters the user types are split in two. `filter_from_args` (`tadu/filter_from_args.py:13-28`) builds a `CardFilter` (`tadu/card_filter.py:13-27`): project, org, role, assignee, column, priority, kind, label, due-before, check-before, include-cancelled, open. `query_from_args` (`tadu/query_from_args.py:15-28`) builds a `ListQuery` (`tadu/list_query.py:13-26`): categories, types, milestone, text, due-within, overdue, min-priority, sort, limit, offset. `--milestone` is the closest model for `--parent`: `tadu/list_operation.py:33`, `tadu/list_query.py:18`, `tadu/query_from_args.py:20`, `tadu/query_matches.py:33`.
- `run_list` (`tadu/run_list.py:27-47`) picks `done_days` at line 29 (`--history` gives days since 1970, `--open` gives -1, else `--done-days`, default 14 at `tadu/shared_params.py:7-12`), loads cards at line 31, builds the query at line 39, selects at line 40 (`tadu/select_cards.py:23`), computes short keys at line 41, pages at line 42 (`tadu/card_page.py:19-25`), prints at line 43. A `WorkspaceError` raised while loading prints `tadu list: <message>` and returns exit 2 (`tadu/run_list.py:36-38`). Repository problems go to stderr and do not change the exit code (`tadu/run_list.py:46`, `tadu/print_problems.py`).
- Open versus closed is decided before any filter runs. `load_cards` turns `done_days` into a cutoff, `date.max` when negative (`tadu/load_cards.py:28`). `read_task_items` reads `open/` always and reads `closed/` and the archive years from the cutoff year on only when the cutoff is not `date.max` (`tadu/read_task_items.py:31-33`); a closed task is kept when its `closed` date is on or after the cutoff (`tadu/read_task_items.py:37-38`). So with the default call, a closed child is listed only if it closed within the last 14 days, and with `--open` closed tasks are never read. `--history` sets the cutoff to 1970-01-01 (`tadu/history_days.py:8-10`), so all of `closed/` and `archive/` is read.
- Then `card_matches` (`tadu/card_matches.py:12-36`) drops cancelled cards unless `--include-cancelled` or `--column cancelled` (`:31-33`), and, when `CardFilter.open` is set, any card whose state marker is `x` or `-` (`:34`). `--open` and `--history` are mutually exclusive (`tadu/list_operation.py:38-44`). The cancelled rule applies under `--history` too.
- A task backlog item carries its relations. `task_item` stores `extras.relations = task_relations(task)` (`tadu/task_item.py:54`). `task_relations` returns `(key, target)` pairs for the single keys `parent`, `discovered_from`, `superseded_by`, `duplicate_of` first and the list keys `blocked_by`, `related` after (`tadu/task_relations.py:10-14`, `tadu/task_field_kinds.py:18-19`). The target is the full stored id (a parent is stored in full, `tadu/new_task.py:24`, `:34-37`). The pairs survive the item cache (`tadu/item_record.py:37-41`, `tadu/record_item.py:42-72`). A Markdown (format 1) item has the default `TaskExtras()` with `relations == ()` (`tadu/task_extras.py:24`), so it can never match a parent.
- An item's key is the full task id for a task file (`tadu/task_item.py:57`). `list` prints the short form: `short_keys` shortens each id to the shortest unique prefix of at least 10 characters (`tadu/short_keys.py:5`, `:8-30`), and a line is `<repository>:<short key> [column] priority title` (`tadu/format_card_line.py:31-32`). `--json` prints the full key and the relations as `{"kind", "key"}` objects (`tadu/card_json.py:17`, `:42`); `--compact` only drops `text` (`tadu/compact_card_json.py:15`).
- `tadu show` already accepts the printed form. `cards_by_key` (`tadu/cards_by_key.py:13-27`) strips a `<repository>:` prefix (`:20-23`), prefers an exact key, and otherwise matches a `t-` prefix of 10 characters or more (`:25-27`). `shown_card` reports no match and ambiguity on stderr (`tadu/shown_card.py:14-26`). `locate_task` (`tadu/locate_task.py:24-26`) words the too-short case: `<key>: give a task id, or at least its first 10 characters`.
- A config file may set only `workspace`, `done_days`, `view`, `json`, `sort` and `limit` for `list` (`tadu/config_settings.py:17`), and MCP calls pass `--no-config` (`tadu/operation_argv.py:45`). A filter such as `--parent` is therefore never defaulted from a config file; a saved `--view` carries a `CardFilter` only (`tadu/list_view.py:15-27`), so `--parent` is not part of a view.
- Nothing filters by parent today: `docs/commands.md:277-290` (the filter table) has no such row, and `--parent` exists only on `add` (`docs/commands.md:590`, `tadu/task_link_params.py`).

### Where the existing plan is wrong or incomplete

- Task 1 says `--parent ID` takes an "exact full id". That makes `tadu list --parent shop:t-8c41d2e7` (copied from the output of `tadu list`) match nothing without an error, because the printed key is a prefix and the stored relation is a full id. `show`, `close`, `set` and the MCP `id` parameter all accept prefixes and the qualified key (`tadu/shared_params.py:30-38`). This spec resolves the prefix.
- The plan's relation test, `query.parent is None or ("parent", query.parent) in extras.relations`, is correct as far as it goes: `extras.relations` does hold `("parent", full_id)` tuples. It does not look at `related` or `blocked_by` because the key is part of the tuple.
- The plan's test `test_parent_with_open_leaves_out_closed_children` is vacuous. `sample_task(3, "done")` closes on 2026-11-01 (`tests/sample_task.py:12-13`), which is outside the default 14-day window, so the child is absent without `--open` as well; and `--open` never reads `closed/` (`tadu/read_task_items.py:33`). Nothing in the plan proves that a closed child is listed at all, which is half of the done condition. The tests below use `closed=day(-1)` and `--history`.
- The plan never mentions that cancelled children are hidden by default (`tadu/card_matches.py:31-33`), nor that "the open and closed children" in the done condition is true only with `--history` for old closed ones. See Open question 1.
- The plan builds the format 1 test from `repo()` in `tests/test_run_list.py:9-13`, a helper local to that test module, not a shared fixture (`tests/conftest.py` does not define it). Copy it or build the file inline.
- The plan has no test for the two new error paths (ambiguous prefix, unknown prefix). The project gate is `--cov-fail-under=100`, so they would fail the gate.

## Spec text change

`docs/commands.md`, the filter table of `## list`, new row after line 283 (`--milestone`):

```markdown
| `--parent ID` | the children of a task: items whose `parent` is that task, one level only. `ID` is a full task id, a unique prefix of 10 characters or more, or the key `list` prints (`shop:t-8c41d2e7`, which also limits the answer to that repository). Closed children follow `--done-days`, `--history` and `--open` like any other item, and a cancelled child needs `--include-cancelled`. A task backlog only; a `TODO.md` item has no parent |
```

`docs/commands.md`, after the paragraph that ends at line 290 (before "Order and paging"), add:

```markdown
To list every child of a task, closed ones of any age included, use `tadu list --parent ID --history --include-cancelled`. An `ID` that names no task, or a prefix that names several, exits `2` and lists the candidates; a full id with no children prints nothing and exits `0`.
```

`spec/todo-format-v2.md`, in "Relations", after the table and its first paragraph (after line 172), add:

```markdown
`tadu list --parent ID` lists the children of a task (the tasks whose `parent` is that id, one level), through the same flags as any list: closed children follow `--done-days`, `--history` and `--open`.
```

`tadu/list_operation.py:54-56`, the `describe` text the MCP tool shows an agent, gains one sentence: `` `parent` keeps the children of one task (its id or a unique prefix of 10 characters or more). ``

The `Param` itself:

```python
Param("parent", "text", "children of this task: its id, a unique prefix of 10 characters or more, or a key list prints", metavar="ID"),
```

placed after `milestone` at `tadu/list_operation.py:33`. No change to `tadu/config_settings.py:17`, which is correct as it stands: a filter stays out of config files.

## CLI interface

```text
tadu list [PATHS] --parent ID [--open | --history] [--include-cancelled] [--json] [--compact]
          [--sort ...] [--limit N] [--offset N] [other filters]
```

- Output: the unchanged `list` output, restricted. Lines are `<repository>:<short key> [column] priority title`; `--json` prints one `card_json` object per line (`tadu/card_json.py:13-48`), with the parent visible as `{"kind": "parent", "key": "<full id>"}` in `relations`. The JSON shape does not change.
- Order: the existing read order (open tasks first by priority, due and title, then closed ones newest first, `tadu/task_item_order.py:16-28`), or `--sort`. Paging is unchanged: `--limit` (default 100) and `--offset` apply after the filter, and the stderr note `tadu list: showing 1-2 of 5; 3 more: add --offset 2, or narrow the filter` appears when more match (`tadu/card_page.py:24`).
- Exit codes: `0` for any answer, including no children. `2` for a bad scope (existing) or an unresolvable `--parent`. `list` never exits `1`.
- Messages, verbatim, on stderr, each with exit `2` and nothing on stdout:

```text
tadu list: --parent t-9999: give a task id, or at least its first 10 characters
tadu list: --parent t-8c41d2e7: no item
tadu list: --parent t-abcdef12 is ambiguous: t-abcdef12-0000-4000-8000-000000000001, t-abcdef12-0000-4000-8000-000000000002
```

- MCP: `tools/list` shows `parent` as `{"type": "string", "description": ...}` in the `list` input schema (`tadu/param_property.py:20-33`); `tools/call` with `{"parent": "<id>"}` runs `list --no-config --parent=<id> ...` (`tadu/operation_argv.py:34-36`). The board posts the same arguments to `api/op/list` (`tadu/board_call.py:34-47`), though the board page itself calls only `changes` and `show` through it, so no board change is needed.
- Bot usage: `tadu list --parent <direction id> --open --json --compact --limit 0` from a repository, or with `--workspace`. The child's `labels`, `queue`, `kind`, `created_by` is not in the card JSON (see Open question 3); `labels`, `queue` and `kind` are.

### Resolution rule

Implemented in a new unit `tadu/resolve_parent.py`, `resolve_parent(cards, key) -> tuple[str | None, str]` (repository restriction, full id), raising a new `ListParentError` (own file) that `run_list` catches beside `WorkspaceError` at `tadu/run_list.py:36` and prints as `tadu list: <message>`, returning 2. It runs after `load_cards` and inside the same `try`.

1. A `<repository>:` prefix is split off exactly as `cards_by_key` does (`rpartition(":")`, `tadu/cards_by_key.py:20-23`). A qualified key keeps only children whose `card.repository` is that repository.
2. The candidate ids are the keys of the loaded cards plus the targets of their `parent` relations. Using the relation targets is what lets a closed or archived parent, whose card is not loaded under `--open`, still resolve from its open children.
3. An exact candidate wins. Otherwise a key that does not start with `t-` or is under 10 characters is refused with the first message above. Otherwise the candidates that start with it: one resolves; several are refused as ambiguous (sorted, comma-separated); none is refused as `no item`, unless the key is a complete id (matches `TASK_ID_PATTERN`, `tadu/task_id_pattern.py:7`), which is accepted and simply has no children.

`ListQuery` gains `parent: str | None = None` and `parent_repository: str | None = None`. `query_matches` adds two checks to the tuple at `tadu/query_matches.py:30-41`: `query.parent is None or ("parent", query.parent) in extras.relations`, and `query.parent_repository in (None, card.repository)`. `query_from_args` leaves both unset; `run_list` fills them with `dataclasses.replace(query, ...)` after resolving.

## Edge cases

- Full id of an open parent with children: its children print. With none: nothing, exit 0.
- Prefix of 10 or more characters: resolved as above. Prefix of 8 hex digits written `t-8c41d2e7` is 10 characters and is accepted. A shorter prefix, or an id without `t-`, is refused. The `k-` keys of format 1 are not task ids and are refused the same way.
- Ambiguous prefix: refused with the candidates, never guessed (the rule of `spec/todo-format-v2.md:176-180`). Two ids sharing 10 characters is the existing test fixture `tests/test_task_queries.py:112-126`.
- Unknown full id (valid shape, no such task): accepted, empty answer, exit 0. A typo in a full id is therefore silent; this is deliberate so that a direction that is closed, archived, or not loaded under `--open` is not an error for a polling consumer. Unknown prefix: exit 2.
- Parent is closed or cancelled: its open children still list, by relation target, also under `--open` (the parent is not read there but the children carry its id). This is the case bot needs for a closed direction.
- Parent in `archive/`: same; its closed children in `archive/YYYY` appear only when the cutoff reaches that year (`tadu/read_task_items.py:30-31`), in practice with `--history`.
- Parent id given with `--repository` or in a workspace: `--repository` narrows the cards before filtering (`tadu/load_cards.py:30-34`, `tadu/scope_workspace.py:30-33`), so children in other repositories are not seen. A relation cannot cross repositories anyway: doctor reports J012 for a target that is not in the same backlog (`tadu/task_reference_findings.py:22-24`).
- Several repositories given as paths, or a workspace: the filter applies to every loaded card. Ids are random UUIDs, so one id names one task; the qualified key `shop:t-...` restricts to one repository and is how a caller disambiguates the unlikely clash. A repository that fails to load is reported on stderr and the others are served (`tadu/workspace_cards.py:34-40`).
- Format 1 backlog (`TODO.md`): no relations, so no match. A full id gives an empty answer and exit 0; a prefix gives `no item` and exit 2, because format 1 items have no `t-` keys among the candidates. A mixed workspace lists only the format 2 repositories' children.
- `--open`: `done_days = -1`, `closed/` not read (`tadu/run_list.py:29`, `tadu/read_task_items.py:33`). Only pending, in progress and blocked children. `--open` with `--history` is an argparse error (`tadu/list_operation.py:38-44`), unchanged.
- Default scope (neither flag): open children plus children that closed within `--done-days` (14) days. Not all closed children. Old closed children need `--history` or a larger `--done-days`.
- `--history`: every closed child in `closed/` and `archive/`. Cancelled children still need `--include-cancelled` (`tadu/card_matches.py:31-33`); this is existing behaviour for every list call, and it is why the done condition's "closed children" means done children by default.
- Children of children are not listed: one level. A caller that wants a subtree walks it. No `--descendants` is added.
- A task whose `parent` equals its own id (J020) or points to a missing task (J012) is a doctor error; `list` does not care and matches by string.
- `related`, `blocked_by`, `discovered_from` to the same id do not match: the relation key is part of the tuple compared.
- `--limit` and `--offset`: applied after the parent filter and the sort, so `--limit 1 --offset 1` is the second child. The "more" note counts children only.
- Combination with other filters is a conjunction: `--parent X --label auto-ready --column ready` lists the ready auto-ready children of X.
- A child file that is invalid (J003) still loads as an item, with its problems (`tadu/task_item.py:67`); it matches if its `parent` is a readable string. A child from a newer format version (J002) is read as far as its keys are known and matches the same way.
- Cache: relations are in the cached item record (`tadu/item_record.py:40`), so a warm cache needs no invalidation and no version bump.
- A task whose own id is a prefix of another (cannot occur: ids have a fixed length) is not a concern.

## Tests to add

New file `tests/test_list_parent.py`. Fixtures to reuse: `sample_task` and `sample_id` (`tests/sample_task.py:1`, `:20`), `task_backlog` (`tests/task_backlog.py:8`), `local_today` (`tests/local_today.py:4`), the `day(offset)` helper pattern of `tests/test_task_queries.py:15-16`, the `out(capsys, ...)` helper of `tests/test_task_queries.py:34-36`, and `main` from `tadu.cli`. Build the backlog with: task 1 the parent, tasks 2 and 3 open children, task 4 a child `done` with `closed=day(-1)`, task 5 a child `done` with `closed=day(-60)`, task 6 a child cancelled with `closed=day(-1)`, task 7 with no parent, task 8 a child of task 7, task 9 `related=[sample_id(1)]` and `blocked_by=[sample_id(1)]` without a parent.

- `test_parent_lists_only_its_children_json`: `list ROOT --parent <full id> --json`, the keys equal ids 2, 3 and 4 (and not 5, 6, 7, 8, 9); proves "open and closed children" and that `related` and `blocked_by` do not match.
- `test_parent_with_open_leaves_out_closed_children`: with `--open` only 2 and 3.
- `test_parent_with_history_includes_old_closed_children`: with `--history` ids 2, 3, 4, 5; with `--history --include-cancelled` also 6.
- `test_parent_accepts_a_prefix_and_the_printed_key`: `--parent t-00000001` and `--parent shop:t-00000001` (label from the directory name, as `tests/test_task_queries.py:99-106`) give the same answer; `--parent elsewhere:t-00000001` exits 2 with `no item`.
- `test_parent_refuses_short_unknown_and_ambiguous_keys`: `t-0000` (too short), `t-99999999` prefix (`no item`), and the twin ids of `tests/test_task_queries.py:112-116` (`is ambiguous:`); each exits 2 and prints nothing on stdout.
- `test_parent_without_children_prints_nothing`: a full id with no children, and a valid-shaped unknown full id, exit 0, empty stdout.
- `test_open_children_of_a_closed_parent_are_found`: parent `done`, child pending; `--open --parent <parent id>` lists the child (the parent card is not loaded).
- `test_parent_on_a_format_1_backlog_matches_nothing`: a `TODO.md` repository (copy `repo()` from `tests/test_run_list.py:9-13`), full id exit 0 and empty; prefix exit 2.
- `test_parent_across_two_repositories`: two `task_backlog` roots passed together (labels are the directory names, `tadu/root_labels.py:9-21`); the qualified key restricts to one.
- `test_parent_pages_after_filtering`: `--limit 1 --offset 1` returns the second child and the stderr note.
- `test_parent_reaches_the_mcp_tool`: in `tests/test_operation_argv.py` (helper `argv`, line 8): `argv("list", {"parent": sample_id(1), "open": True})` contains `--parent=<id>` and `--open`; in `tests/test_operation_tool.py` or `tests/test_operation_tools.py`: `operation_tools("read")["list"]["inputSchema"]["properties"]["parent"]["type"] == "string"`.

Coverage must stay at 100 percent: the three error branches, the qualified-key branch and the closed-parent branch each have a test above. Docs: no doc test reads `docs/commands.md` filter rows, so nothing else breaks.

## Open questions for the owner

1. Should `--parent` imply `--history`, so that "children of X" is complete without further flags? Recommendation: no. Every other filter composes with the window flags, `--open` is the fast path bot needs, and an implied history would read `closed/` and `archive/` on each poll. Document the recipe (`--history --include-cancelled`) instead.
2. Should an unknown full id exit 2 instead of printing nothing? Recommendation: no, keep exit 0 for a complete id, because a closed direction under `--open` is not loaded and must not look like an error to a poller; keep exit 2 for prefixes and short keys.
3. Should the card JSON gain `created_by`, so bot can apply the "agent: is not an owner direction" rule from one `list` call? Today the card JSON has no `created_by` (`tadu/card_json.py:13-48`, `tadu/task_item.py:36-55`), so bot must read the file or `show`. Recommendation: file a separate backlog item; it changes the cached record shape (`tadu/item_record.py`, `tadu/record_item.py:13-28`) and the JSON contract, and is not needed by this filter.
4. Should a `--descendants` flag exist for subtrees? Recommendation: no, until a consumer asks.
