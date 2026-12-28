Copied from spec/todo-format-v2.md; the spec is authoritative.
# tadu format v2: one JSON file per task

Format 2 stores each task in its own JSON file under `.tadu/`. It exists because a single
growing `TODO.md` makes agents read only part of the backlog, and conflicts when several agents
work on parallel branches. The measurements behind it are in
[`bench/format-study/REPORT.md`](../bench/format-study/REPORT.md).

A repository uses format 2 when it has `.tadu/tadu.json`; otherwise it uses format 1
([`todo-format-v1.md`](todo-format-v1.md)). Every tadu command accepts both. `tadu migrate`
converts format 1 to format 2. Workspaces, config files and the JSON output are the same for both:
see [`shared-format.md`](shared-format.md). The machine-readable schemas are
[`task.v2.schema.json`](task.v2.schema.json) and [`config.v2.schema.json`](config.v2.schema.json).

## Layout

```
.tadu/
  tadu.json                    format version, categories, types, milestones, policies
  open/<id>.json               pending, in_progress and blocked tasks
  closed/<id>.json             done and cancelled tasks
  archive/YYYY/<id>.json       optional: old closed tasks, moved whole
  archive/YYYY/MM/<id>.json    ...in month folders for a busy year
  history-index.jsonl          optional: the conversations already reviewed
```

- The file name is the task id. The folder follows the state: closing moves a task from `open/`
  to `closed/`, and reopening moves it back.
- A project has only `open/` and `closed/` unless `tadu.json` sets an archive policy (below).
- `history-index.jsonl` has the records of format 1's
  [`TODO_HISTORY_INDEX.jsonl`](todo-format-v1.md#todo_history_indexjsonl).
- tadu 0.2 and older kept this folder in `todo/`, and the index at the repository root. A reader
  accepts both places and writes to the one in use; `tadu migrate` moves an old one to `.tadu/`. Tasks
  in both folders are an error, never read as one backlog.
- Nothing is ever deleted. A closed task stays the record that the work was done, or why it
  was dropped; the duplicate check and history questions search it.

## A task file

```json
{
  "tadu": 2,
  "id": "t-8c41d2e7-0a6b-4f3c-b5d8-2e9f1a7c6b43",
  "title": "Add an MCP adapter as an optional extra",
  "state": "blocked",
  "category": "board",
  "type": "feature",
  "priority": "normal",
  "labels": [
    "mcp",
    "agents"
  ],
  "milestone": "v0-2",
  "created": "2026-11-04",
  "created_by": "ana",
  "assignees": [
    "ana"
  ],
  "estimate": 240,
  "blocked_by": [
    "t-3f2a9c1e-7b4d-4e8a-9c21-5d6e7f8a9b0c"
  ],
  "notes": [
    "Core keeps no dependencies, so the adapter ships as an extra.",
    "",
    "Smallest next step: expose list and show as read-only tools in an mcp extra."
  ],
  "done_when": [
    "`pip install tadu[mcp]` serves list and show, read-only"
  ]
}
```

## Fields

Keys appear in this order, the canonical order. A key of this table without a value is
left out, never written as `null`, `""` or `[]`; any other key keeps its value, empty or not.

| key | value | required | meaning |
|---|---|---|---|
| `tadu` | `2` | yes | format version of this file |
| `id` | `t-` and a lowercase UUID4 | yes | stable identity; equals the file name |
| `title` | one line, at most 200 characters | yes | what to do |
| `state` | `pending` `in_progress` `blocked` `done` `cancelled` | yes | lifecycle; format 1's `[ ]` `[~]` `[!]` `[x]` `[-]` |
| `category` | slug declared in `tadu.json`, or `general` | yes | product area; `general` = not decided |
| `type` | slug declared in `tadu.json`, or `untriaged` | yes | kind of work (`bug`, `feature`, ...) |
| `priority` | `urgent` `high` `normal` `low` `untriaged` | yes | `untriaged` = not decided; it sorts between high and normal |
| `kind` | `task` `decision` `waiting` `later` | | the next move: work to do, a choice a person must make, something another person or organization owes, not now; absent = unclassified (format 1's `Kind:`) |
| `labels` | slugs | | topics and epics; two have a meaning, see [Label conventions](#label-conventions) |
| `milestone` | slug declared in `tadu.json` | | release or milestone |
| `created` | date | set by `tadu add` | day recorded |
| `created_by` | person id or `agent:<name>` | set by `tadu add` when it knows the actor | who recorded it; absent = not recorded |
| `started` | date | set by tadu | first day in progress; never moved back |
| `due` | date | | deadline |
| `defer_until` | date | | not before this day: left out of `tadu ready`, `next`, `inbox` and `urgent` until then (format 1's `Not before:`) |
| `check_on` | date | | the day to look at it again, to chase, revisit or verify it; not a deadline (format 1's `Check on:`) |
| `queue` | `backlog` `ready` | | ready = can start now; it says nothing about a task that is not pending, which may keep it |
| `assignees` | person ids or `agent:<name>` | | who works on it |
| `estimate` | whole minutes, 1 to 999999999 | | effort |
| `parent` | task id | | epic or larger task |
| `blocked_by` | task ids | | tasks that must close first |
| `related` | task ids | | same subject, no order |
| `discovered_from` | task id | | the task whose work revealed this one |
| `blocker` | one line | blocked needs it or `blocked_by` | an outside condition (a decision, a vendor) |
| `unblock` | one line | | the smallest action that would unblock it |
| `notes` | Markdown lines | | description, context, next step |
| `done_when` | Markdown lines | | acceptance criteria, usually one per line |
| `links` | URIs | | pull requests, issues, documents |
| `closed` | date | done or cancelled | day closed |
| `result` | one line | done | what changed |
| `evidence` | Markdown lines | done | the test, command, commit or PR that proves it |
| `resolution` | one line | cancelled | why it no longer applies |
| `superseded_by` | task id | | what replaced it, usually on a cancelled task |
| `duplicate_of` | task id | cancelled only | closed as a duplicate of this task |
| `moved_to` | object | cancelled only | where `tadu move` took it: `task`, the id it has in the other backlog, and optionally `repository`, a one-line name for it; no other key |
| `files` | paths | | files the work touched |
| `x-...` | anything | | team extensions, kept untouched |

Dates are real calendar days written `YYYY-MM-DD`; slugs are lowercase letters, digits and hyphens.
One-line values and the elements of Markdown lines hold no line break: neither `\n` or `\r` nor
the characters Unicode also breaks lines at, U+000B, U+000C, U+001C to U+001E, U+0085, U+2028 and
U+2029.

**Markdown lines.** `notes`, `done_when` and `evidence` store Markdown as an array with one line
per element, `""` for a blank line, read back with `"\n".join(...)`. Any Markdown round-trips,
lists and fenced code included. Two branches that edit lines apart from each other merge, where a single
string with `\n` escapes would conflict. The writer trims blank lines at the start and the end;
a list with no line of text is refused, so blank evidence is no evidence.

**Rules tied to the state.** `done` needs `closed`, `result` and `evidence`; `cancelled` needs
`closed` and `resolution`; `blocked` needs `blocker`, `blocked_by` or both. An open task has none
of `closed`, `result`, `resolution`, `superseded_by`, `duplicate_of`, `moved_to`, and only a cancelled
task has `duplicate_of` or `moved_to`. Every other combination is valid and kept: `evidence` on an open task, `result` or
`evidence` on a cancelled one, `resolution` or `superseded_by` on a done one.

**Form.** The same task always gives the same bytes: canonical key order, unknown keys after the
known ones and `x-` keys last, both sorted by name, the keys inside a value (an `x-` object, `moved_to`)
in the order they were written, two-space indent, one array element per line,
UTF-8, final newline; a checkout may turn the LF line endings into CRLF. JSON nested deeper than 200 levels is not read, whatever key holds it.
Nor is a file that gives a key twice, as a merge that keeps both sides of a conflict can: a rewrite
would drop one of the two values. Nor one with half of a surrogate pair (an escape such as `\ud800`
alone), which UTF-8 cannot hold. Nor one with `NaN` or `Infinity`, which are not JSON, or a number a
64-bit float does not hold exactly as written, such as one of 25 decimals: keep it as text.
There is no `updated` field: every parallel edit would conflict on it, and git already records it;
`tadu show ID --history` reads it there.

## `.tadu/tadu.json`

```json
{
  "tadu": 2,
  "categories": { "board": "Board", "docs": "Docs" },
  "types": ["bug", "feature", "chore", "test", "docs", "refactor", "perf", "security", "design"],
  "milestones": { "v0-2": { "name": "0.2", "due": "2026-12-15" } },
  "stale_after_days": 14,
  "archive": { "after_days": 180, "keep_closed": 500, "month_folders_min": 10 }
}
```

- `tadu` and `categories` (slug to display name) are required. `general` is always allowed.
- `types` defaults to bug, feature, chore, test, docs, refactor, perf, security; `untriaged` is
  always allowed.
- `milestones`: slug to `{name, due}`; a task's milestone must be declared.
- `stale_after_days` (default 14): doctor warns about a task in progress for longer.
- `archive` (optional): `after_days` archives tasks closed longer ago than that, `keep_closed` keeps
  at most that many in `closed/`. Either rule, or both. `month_folders_min` (default 10): a year
  gets month folders only when its months would average at least that many tasks, counting months
  that have tasks, so a quiet year stays one folder. Archiving uses the `closed` date in the file,
  never file times.
- Any other key is an error, except `x-` keys. `tadu migrate` keeps the headers of `TODO.md`,
  `TODO_LOG.md` and the log's archived years verbatim as `x-format-1-header` (file name to lines); `tadu migrate --recover`
  marks the commit it is recovering from as `x-format-1-recovering` until it finishes (doctor's
  C005), then records it in `x-format-1-recovered`, so that it is never redone.

## Relations

A task stores its outgoing relations; `tadu show` computes the reverse ones, so a relation lives in
one file and cannot drift out of sync.

| stored | meaning | shown on the other task |
|---|---|---|
| `blocked_by` | must close first | blocks |
| `related` | same subject | related (linked from) |
| `discovered_from` | found while doing that task | discovered |
| `parent` | part of that task | children |
| `superseded_by` | replaced by (cancelled) | replaces |
| `duplicate_of` | the same work (cancelled) | duplicates |

`tadu ready` lists what can start now, whoever acts on it: `pending` and `in_progress` tasks that no
open `blocked_by` task and no future `defer_until` holds back. A `blocked_by` task that is missing or
in an unknown state counts as open. It leaves out open [directions](#label-conventions), tasks of kind
`waiting` (someone else acts) and `later` (not now), and the children, at any depth, of a `parent` with a
future `defer_until` or of kind `later` (`--with-deferred-children` lists them). `tadu next` lists
what an agent can take alone: the same tasks without those of kind `decision` and those assigned only
to others. In a `TODO.md` backlog both follow the same rules with `Not before:` and `Kind:`.

Closing a task reports each task that waited on it and changes none of them: the agent decides
whether a freed task moves to `pending`. Until it does, doctor lists it (J014).

## Label conventions

Labels are free slugs, but two mean the same in every backlog. `doctor` checks the open tasks that
carry them (J024 to J026).

- `direction`: a goal a person declares, such as "Every command has a test". Its title states the
  goal and its `done_when` says when it is reached. An agent never writes this label. A direction is
  open while its state is and its `kind` is not `later`; it is not work to start, its children are: `ready`
  and `next` leave it out, and `claim` refuses it to an `agent:`.
- `auto-ready`: a task an agent moved to `queue` `ready` without asking a person. Its `parent` is an
  open direction, and a line of its `done_when` holds the command that checks it between backticks.

`created_by` is a record, not proof of who wrote a task: anyone can pass `--created-by`.

## Ids

Files store the full id, 122 random bits, generated on any branch without coordination; short
stored ids would collide (with 8 hex digits, a 10% chance at 30,000 tasks). Commands show the
shortest unique prefix of at least 10 characters, `t-` and 8 hex digits (`t-8c41d2e7`), and accept one. It is
unique among the tasks of every folder, closed and archived ones too. A prefix that
matches several tasks is refused with the candidates listed, never guessed. Two branches creating
the same id would create the same file: git reports the conflict and doctor reports J007.

## Commands

Every command that writes is a dry run until `--write`. The same change called as an MCP tool or
from the board is written at once, unless the call asks for a `preview`.

Every write goes through the same validation, so none can produce a file doctor would reject, with
one exception: `tadu migrate` keeps every item, also one that makes an invalid task, and lists what
to fix. A change is refused when it adds a relation to the task itself or a `blocked_by` that closes
a cycle, or makes an open `direction` whose `created_by` is an agent. A change that is allowed but that
doctor will report, such as an undeclared category or a claim of a `later` task, is written, and the
command names the finding.

| command | what it does |
|---|---|
| `tadu init` | creates `.tadu/tadu.json` and the agent rule block |
| `tadu migrate` | converts `TODO.md`, `TODO_LOG.md` and the log's archived years (`docs/todo-log/YYYY.md`) into task files, then removes them (git keeps their history); run beside a task backlog with them still there, it completes the migration and removes them; moves a task backlog from `todo/` to `.tadu/`; `--recover` brings back, from that history, what an older tadu's migrate lost |
| `tadu add --title T --category C --type Y --priority P` | shows similar open and closed tasks first, then writes `open/<id>.json` with `created` and, when `--created-by` or `$TADU_ACTOR` names the actor, `created_by`; `--kind K` and `--check-on D` set `kind` and `check_on`, `--defer-until D` (or `--not-before D`) sets `defer_until`, and an option the task cannot hold is refused |
| `tadu set ID key=value ...` | changes fields; `key+=v` and `key-=v` for lists, `key=` to remove; moving to `in_progress` sets `started` once |
| `tadu mark (--id ID \| --match TEXT) ...` | changes an open task as `set` does, with the options format 1 has; `--state blocked` takes `--note` as the `blocker` |
| `tadu claim ID --as WHO` | sets the assignee, `in_progress` and `started` at once; refused for a blocked, deferred or closed task, or one someone else has in progress (`--force` takes it over) |
| `tadu close --id ID --evidence E` | appends `closed`, `result` (default: the title) and `evidence`, moves the file to `closed/`, reports the tasks that waited on it; `--resolution R`, `--duplicate-of ID` or `--superseded-by ID` cancel instead. Run again on a task a stopped close left in `open/` and `closed/`, it finishes that close: the closed file is kept and gains only new evidence. `--decided ANSWER` closes a task of kind `decision` as done: the answer is its `result` |
| `tadu reopen ID --reason WHY` | brings a done or cancelled task back to `open/` as `pending`; its `closed`, `result`, `evidence`, `resolution`, `superseded_by` and `duplicate_of` move to the end of its `notes`, after the day and the reason. Run again on a task a stopped reopen left in two folders, it finishes that reopen. A task that was moved is refused |
| `tadu move ID... --to REPOSITORY` | writes open tasks to the backlog of another repository, each under a new id derived from the old one, then closes them here as `cancelled` with `moved_to`; `--label NAME` records a name for that repository, and without it none is written. Relations between the moved tasks, or to one moved there before, take the new ids. Refused for a relation to a task that stays (`--drop-relations` leaves it out there), a task that one left open here names in `blocked_by` or `parent`, one whose category, type or milestone the other backlog does not declare (`--category`, `--type`, `--milestone` replace them), and one linked to an adopted source unless `--workspace` names the workspace of the link, which then follows the task. Run again after a stop, it finishes that move |
| `tadu archive` | applies the archive policy, moving files unchanged |
| `tadu fmt` | rewrites files that are not in canonical form |
| `tadu list`, `show`, `ready`, `similar`, `feed`, `board` | read both formats |
| `tadu next`, `inbox`, `urgent`, `prime` | read both formats: what an agent can take alone, what waits on a person, what is pressing, and a short briefing of the backlog |
| `tadu changes` | what git recorded for the whole backlog between two days |
| `tadu doctor` | the checks below; it never writes |
| `tadu sync` | writes the agent rule block into the instruction file, or brings an older one up to date |
| `tadu mcp`, `tadu hook` | the commands as MCP tools; the checks and the briefing as hooks of an agent client |
| `tadu show ID --history` | each change git recorded to the task, in every folder it was in, and before a migration to the Markdown item it came from |

`tadu set` never changes `tadu`, `id`, `started`, `closed` or `moved_to`, and does not close or reopen a task:
that is `tadu close`, so a closed task always has its proof, and `tadu reopen`. It does change the
other keys of a closed or archived task, its `result` and `evidence` included, so a mistake in the
record can be corrected; the result must still be a valid closed task, and git keeps what it said
before. A claim checks the current backlog. Agents on different branches can still claim the same task.
Conflicting assignments may require resolution when the branches merge.

## Doctor

`tadu doctor` runs these checks on a repository with `.tadu/tadu.json`. It also runs the history index
checks (H001 to H006), the rule block checks (R001 to R005) and the push checks (P001 and P002), and
reports a file it cannot read as E001, or as J001 when it is a task file: [docs/doctor.md](../docs/doctor.md) lists them. Format 1's
TODO and log checks do not apply.

| code | severity | finding |
|---|---|---|
| C001 | error | `.tadu/tadu.json` is missing while `.tadu/` holds task files |
| C002 | error | `.tadu/tadu.json` is not valid |
| C003 | warning | `archive/` holds tasks but there is no archive policy |
| C004 | warning | a `TODO.md` or `TODO_LOG.md` next to a task backlog is ignored; `tadu migrate --write` brings what it holds into `.tadu/` and removes it |
| C005 | warning | a `tadu migrate --recover` started and did not finish (it stopped, or refused something); run it again |
| C006 | warning | closed tasks are due to move under the archive policy; `tadu archive --write` moves them |
| C008 | warning | the backlog, or part of it, is still in `todo/`, or its history index at the repository root; `tadu migrate --write` moves it to `.tadu/` |
| J001 | error | a task file is not JSON (or is nested deeper than 200 levels, gives a key twice or holds half of a surrogate pair), not an object, or has no usable `tadu` version |
| J002 | warning | a task file from a newer format version: read, never rewritten |
| J003 | error | a task is invalid (missing key, bad value, state rule) |
| J004 | warning | a task file is not in canonical form; `tadu fmt` fixes it |
| J005 | error | the file name differs from the id |
| J006 | error | a task is in the wrong folder for its state, or its archive year or month is wrong, or a year mixes both layouts |
| J007 | error | two files have the same id; in `open/` and `closed/`, a close or a reopen stopped before deleting the file it moved: run it again to finish it |
| J008 | warning | a category not declared in `tadu.json` |
| J009 | warning | a type not declared in `tadu.json` |
| J010 | warning | an open task needs triage: priority `untriaged`, category `general` or type `untriaged` |
| J011 | warning | an unknown key (kept; probably a typo) |
| J012 | error | a relation points to a task that does not exist |
| J013 | error | a `blocked_by` cycle |
| J014 | warning | blocked, but no `blocked_by` task is open any more and no `blocker` is set |
| J015 | warning | pending or in progress while a `blocked_by` task is still open |
| J016 | warning | a `blocked_by` task was cancelled (block on its replacement when it has one) |
| J017 | warning | a line looks like a secret (private key, cloud or API key, token, password in a URL, credential assignment); the value is never shown |
| J018 | warning | in progress for longer than `stale_after_days` |
| J019 | warning | a milestone not declared in `tadu.json` |
| J020 | error | a relation points to the task itself |
| J021 | warning | `duplicate_of` points to a task that is itself a duplicate |
| J022 | warning | the notes hold an `ID:` line of another id, the ID an older tadu's migrate lost; `tadu migrate --recover` gives it back |
| J023 | warning | keys of an open task contradict each other or its state, as format 1's F004: `defer_until` or `check_on` after `due`, in progress while `defer_until` is ahead or `kind` is later, `queue` ready on a waiting or later task |
| J024 | error | an open task labelled `direction` has a `created_by` that starts with `agent:`; only a person declares a direction |
| J025 | warning | an open task labelled `direction` has no `done_when` |
| J026 | warning | an open task labelled `auto-ready` has a `parent` that is not an open direction, no `parent`, or no backticked command in `done_when` |
| I001 | warning | a temporary `.<name>.<random>.tmp` file, or the `.todo.migrating/` folder, of a tadu write that stopped halfway |

## Versions

Every file carries its version. A reader upgrades older files through small steps, so a later tool
still opens a version-2 file; format 1 is Markdown and is converted once by `tadu migrate`. A tool
never rewrites a file with a newer version than it knows: it reads the keys it understands and
reports J002, so agents on different tadu versions cannot strip each other's fields. A newer
version in `.tadu/tadu.json`, also one written as `"3"` or `3.0`, is different: the whole backlog
moved to a format the tool does not know, so it stops before reading or writing anything and says
to upgrade. Unknown keys are kept on rewrite. The version only changes for a breaking change; new optional keys do not
change it.
