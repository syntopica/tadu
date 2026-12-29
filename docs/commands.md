# Command reference

Every `tadu` command, its options and its exit status. For what the files look like, see the
format specs ([format 1](../spec/todo-format-v1.md), [format 2](../spec/todo-format-v2.md),
[both](../spec/shared-format.md)); for
the checks `doctor` runs, see [doctor.md](doctor.md).

- [Conventions](#conventions)
- Set up: [`init`](#init) · [`sync`](#sync) · [`migrate`](#migrate)
- Read: [`list`](#list) · [`show`](#show) · [`changes`](#changes) · [`next`, `inbox`, `urgent`](#next-inbox-urgent) · [`ready`](#ready) · [`prime`](#prime) · [`similar`](#similar) · [`feed`](#feed)
- Write: [`add`](#add) · [`mark`](#mark) · [`close`](#close) · [`reopen`](#reopen) · [`set`](#set) · [`claim`](#claim) · [`move`](#move)
- Sources: [`adopt`](#adopt) · [`settle`](#settle) · [`release`](#release)
- Facts: [`fact`](#fact) · [`finding`](#finding) · [`check`](#check) · [`assessment`](#assessment)
- Maintain: [`doctor`](#doctor) · [`archive`](#archive) · [`fmt`](#fmt)
- Integrate: [`board`](#board) · [`mcp`](#mcp) · [`hook claude`](#hook-claude) · [`hook codex`](#hook-codex)

## Conventions

**One format's options.** `add`, `mark` and `close` refuse, with exit `2`, an option only the
other backlog format takes, such as `--no-id` on a task backlog or `--type` on `TODO.md`; the help
marks them `format 1:` or `format 2:`.

**Config files.** Options you would give every time can live in a [config
file](workspace-and-board.md#config-files); a flag on the command line always wins. Every command
takes `--config FILE`, to read that file instead of the user's, and `--no-config`, to read no
config file at all, before or after the command name. A record command takes them before its
subcommand: `tadu fact --no-config list`. `--no-json` turns off a `json = true` a file set, on every
command here with `--json` but the record commands. A config file that cannot be used exits `2`; one
named with `--config` is read and checked even by a command that takes nothing from it.

**Dry run first.** Every command that writes (`init`, `sync`, `add`, `mark`, `close`, `reopen`, `set`,
`claim`, `move`, `adopt`, `settle`, `release`, `archive`, `fmt`, `migrate`) prints what it would change and
changes nothing until `--write`; as an [MCP tool](agents.md#mcp-server) or a call of the board it
writes at once unless `preview` is true. It validates before writing, so none can produce a file `doctor` would reject,
except `migrate`, which keeps every item and lists the tasks to fix. In a task backlog, a command
that adds, changes or closes a task also says on standard error, dry run included, what
[`doctor`](doctor.md) will report because of that change and did not report before, such as
`tadu add: note: tadu doctor will report J008: category 'nope' is not declared in tadu.json`. The
change is still made, and the exit status does not change. An agent's own `direction` (`J024`) is
refused instead. Like the
commands of a `TODO.md` backlog, those of a task backlog hold an exclusive lock on the repository
directory (POSIX) while they read and write, so two of them never interleave. They refuse a backlog
folder that is a symbolic link or has one inside, since what it points to may belong to another
repository, with a lock of its own; so do the commands of a fact collection. A command stopped
halfway (Ctrl-C, a killed process, a crash) leaves a state `doctor` reports, and running the same
command again finishes it (see [Half-done writes](doctor.md#half-done-writes)).

**Exit status.** `0` on success. `1` when `doctor` found an error (format 1 `add`, `mark`,
`claim` and `close` run it after writing and exit with its status), or `show` found no item or could not read
its history. `2` when the command refuses: invalid input, a target it will not
touch, or a change that would break the format; nothing is written then. The exceptions are a command
that writes several files or publishes one ([`move`](#move), [`adopt`](#adopt), [`fmt`](#fmt)) and a disk
that fails or refuses during a write: part of the change can be done, the message says which file
failed, and running the same command again finishes it. So an item nobody has is `1`
for `show`, which found nothing, and `2` for a command that was to change it or list its children.
A dry run is refused as the write would be. It does not run `doctor`, so in format 1 it can exit `0`
where the write makes the change and then exits `1`. Its status does not say that something would
change: to check in CI that every task file is in its canonical form, look for `J004` in `tadu doctor`.

**Output.** What a command was asked for, and what a write did or would do, goes to standard output.
Refusals, notes, counts, "more items follow" and repositories that could not be read go to standard
error, so `--json` output can be piped as it is.

**Which repositories.** The record commands (`fact`, `check`, `finding`, `assessment`) work on the collections of one
checkout, chosen with `--dir`. Every other command but `adopt`, `settle`, `release`, `board`, `mcp` and `hook` takes repository roots as
paths (default `.`; `set`, `claim`, `reopen` and `move` take them as `--root`), or `--workspace DIR` for every
repository of a [workspace](workspace-and-board.md); giving both exits `2`. A repository is
named by its directory, unless another path given has a directory of the same name: then both
are named by their full path, so `~/acme/api` and `~/globex/api` never look alike. A directory
given twice is read once. A repository that cannot be read is reported on standard error and does
not change the exit status.

**One repository.** `--repository KEY` names one of them: its workspace key, the name its items
carry, or its full path. A reading command then reads only it. A writing command changes exactly
one repository: the only one given, or the one `--repository` names; with several and none named
it exits `2` and lists them. `show` and `list --parent` also take a task as `repository:id`, the way
`list` prints it; a command that changes a task takes its id alone. Through a workspace, a change also needs the repository's
[`access`](workspace-and-board.md#who-may-change-what) to allow it.

**Same everywhere.** Every command here but `adopt`, `settle` and `release`, which run programs and use the
network, the record commands (`fact`, `check`, `finding`, `assessment`), and `board`, `mcp` and `hook`, is also an [MCP tool](agents.md#mcp-server) and a call of the
[board](workspace-and-board.md#changing-items-on-the-board), with the same arguments under the same
names (`--due-before` is `due_before`), checked the same way, since both run the command itself.

**Closed items.** Reading commands include the done and cancelled items of the last
`--done-days` days (default 14): entries of `TODO_LOG.md` and of the log's archived years
(`docs/todo-log/YYYY.md`) dated on or after that day and not before the log's `tadu:log` marker,
or tasks of `.tadu/closed/` and `.tadu/archive/`. Cancelled items are hidden unless asked for.

**Output of the reading commands.** Lines for people, `--json` for one JSON object per item (the keys are in the
[shared spec](../spec/shared-format.md#tadu-list---json)). `prime` prints text only and `feed` JSON only. `list --compact` omits the raw `text` document from JSON, preserving every other key. Use this for inventory queries and `show` for details; full JSON remains unchanged. A task of a task backlog prints by
its shortest unique id prefix (`t-8c41d2e7`), unique among all the tasks read from, closed and archived
ones too, and any command takes such a prefix of at least 10 characters; an ambiguous prefix is refused
with the candidates listed. A control character in stored text is
printed as `\u001b`, in lines and in JSON alike, so a record cannot send a sequence to the terminal. A character the output's encoding cannot
hold, such as `日` in Latin-1, is printed the same way, as `\u65e5`. On Windows, output sent to a file or a program is
UTF-8, unless `PYTHONIOENCODING` names another encoding.

**Environment.**

| Variable | Effect |
| -------- | ------ |
| `TADU_ACTOR` | who `add` records as `created_by` when `--created-by` is not given. It chooses nobody's work: `next`, `inbox` and `ready` act for `--person` or the config files' `me` |
| `TADU_CONFIG` | the user's [config file](workspace-and-board.md#config-files), instead of `config.toml` in tadu's config directory |
| `TADU_CACHE_DIR` | where the item cache lives (default: the system's cache directory for tadu: `$XDG_CACHE_HOME/tadu` or `~/.cache/tadu` on Linux, `~/Library/Caches/tadu` on macOS, `%LOCALAPPDATA%\tadu\Cache` on Windows) |
| `TADU_NO_CACHE` | set to turn the item cache off |
| `TADU_STATE_DIR` | where [`settle --write`](#settle) saves its last result and [`move`](#move) notes where a task goes (default: the system's state directory for tadu: `$XDG_STATE_HOME/tadu` or `~/.local/state/tadu` on Linux, `~/Library/Application Support/tadu` on macOS, `%LOCALAPPDATA%\tadu` on Windows) |
| `TADU_GITHUB_CLIENT_ID`, `TADU_GITHUB_CLIENT_SECRET` | the GitHub App of a [team board](team-board.md); the secret is read from the environment only |

The item cache keeps what was parsed from each task file, outside the repository. Every run still
checks each file's size, inode and timestamps and rebuilds only what changed, so an edit, a
`git checkout` or a pull is always seen; files changed in the last two seconds are re-read until
they are older. It also remembers, per checkout, which fact collections git history deleted, so
`doctor` reads only the commits added since. Files unused for 14 days are removed. It holds plain
JSON, never code; delete it at any time.

---

## init

Start a backlog in a repository that has none.

```bash
tadu init                 # print the plan
tadu init --write         # a task backlog: .tadu/tadu.json and the rule block
```

For a `TODO.md` backlog instead, in a repository that has neither:

```bash
tadu init --format 1 --write   # TODO.md, TODO_LOG.md and the rule block
```

| Option | Meaning |
| ------ | ------- |
| `--format {1,2}` | `2`: a task backlog, one JSON file per task (default); `1`: `TODO.md` and `TODO_LOG.md` (default where `TODO.md` is the backlog) |
| `--file FILE` | instruction file for the rule block (default `AGENTS.override.md`, then `AGENTS.md`, then `CLAUDE.md`) |
| `--write` | apply instead of printing the diff |

`init` adds the rule block (as [`sync`](#sync) does), then creates `.tadu/tadu.json`, or in format 1
`TODO.md` with the state legend and `TODO_LOG.md` with a log marker dated today. With `--write` it
prints one line per file and the next command to run. An existing backlog file is left untouched,
so it also completes a half-adopted repository; an existing rule block is updated as `sync` would.
A directory or a dangling symlink in place of a file is refused before anything is written, with
exit status `2`. So are a `.tadu/` that is a symbolic link, an instruction file that is or points
to a file of the backlog, `--format 2` where there is a `TODO.md` ([`migrate`](#migrate) converts it), `--format 1` where there is a
task backlog, and a backlog written by a newer tadu.

`init` writes no history index and claims no history coverage. To recover the open work buried in
past agent conversations instead, use the `tadu-create` [skill](agents.md#skills).

## sync

Write the maintenance rule into the repository's agent instruction file. See
[agents.md](agents.md#the-rule-block) for the block itself.

```bash
tadu sync .           # print the diff
tadu sync . --write   # apply it
```

| Option | Meaning |
| ------ | ------- |
| `--file FILE`    | instruction file, relative to the repository root (default `AGENTS.override.md`, then `AGENTS.md`, then `CLAUDE.md`) |
| `--agent NAME` | write the agent's own instruction file instead: `gemini`, `copilot` or `cursor` (see below) |
| `--adopt-legacy` | replace an older, unmarked section headed "Continuous TODO" |
| `--write` | apply instead of printing the diff |

- A repository with `.tadu/tadu.json` gets a block that names only the task backlog (format 2);
  any other gets the block for both formats. Both carry the v7 marker.
- The block sits between `<!-- tadu:rule v7 -->` and `<!-- /tadu:rule -->` marker lines; only the
  text between them changes. Markers count only as a whole line outside a fenced code block, so
  quoting them in prose or in an example is safe. A file that ends inside an open code fence is
  refused, exit `2`, as the block would become part of the code.
- With no instruction file present, `sync` (and `init`) creates `AGENTS.md`. Otherwise it prefers `AGENTS.override.md`, `AGENTS.md`, then `CLAUDE.md`, matching Codex's precedence. A pre-existing block in `CLAUDE.md` does not hide a later `AGENTS.md`. Sync separate files explicitly with `--file`; no existing content in the other file is removed. Claude Code can instead import `AGENTS.md` from `CLAUDE.md` or use its built-in AGENTS.md support.
- `--agent` writes the file an agent reads besides, or instead of, `AGENTS.md`: `gemini` is
  `GEMINI.md`, `copilot` is `.github/copilot-instructions.md` and `cursor` is
  `.cursor/rules/tadu.mdc`, created with `alwaysApply: true` front matter so the rule loads in
  every chat. Missing folders are created on `--write`. `--file` and `--agent` together are
  refused; `--agent` wins over a `file` set in a config file. `doctor` checks only `AGENTS.override.md`, `AGENTS.md` or `CLAUDE.md`, the first there is, so run `sync --agent NAME --write`
  again after upgrading tadu. [agents.md](agents.md#other-agents) says which agent reads what.
- The write goes to a temporary file in the same directory that then replaces the target, and
  only when the file still holds what `sync` read: an edit made meanwhile is kept and `sync` exits
  `2`. Line endings (LF or CRLF) and file mode are kept.
- A block that differs from the current one only in blank lines or soft line wrapping, as a
  Markdown formatter such as Prettier with `proseWrap` leaves it, counts as up to date.
- It exits `2` for a root that is not a directory, a file that resolves outside the root,
  unbalanced markers and a file that is not valid UTF-8.
- `--adopt-legacy` ends the legacy section at the next Markdown heading of any level, the next
  line starting with `<!--`, or the end of the file. Use it only when that section holds nothing
  but the standard rule; otherwise run plain `sync --write` and keep the repository's own lines
  by hand under a "TODO conventions specific to this repository" heading after the block.

## migrate

Convert a format 1 backlog into a task backlog (format 2), or move a task backlog that is still in
`todo/` to `.tadu/` (see [Moving a backlog out of `todo/`](#moving-a-backlog-out-of-todo)).

```bash
tadu migrate            # print the plan
tadu migrate --write    # write .tadu/, then remove the converted files (git keeps them)
```

- Converts `TODO.md`, `TODO_LOG.md` and the log's archived years (`docs/todo-log/YYYY.md`), in
  that order. Archived entries become closed tasks in `.tadu/closed/`; `tadu archive` moves them
  once `tadu.json` has an archive policy.
- An item keeps its `ID:` as the task id; an item without one gets an id derived from its file,
  position and title, so converting twice gives the same ids. An id used twice keeps its first
  task. An `ID:` that is not a task id (`t-` and a UUID4), such as `SHOP-12`, stays in the notes.
- Legacy items convert to valid tasks: a title over 200 characters, or written as a bold lead
  sentence, keeps its first sentence and moves the rest into the notes; a done or cancelled item
  with no day, result, evidence or resolution gets the migration day and a "legacy item migrated
  without a recorded ..." line; a dated open item keeps its day as `created`.
- The plan lists any task that still fails the checks, so nothing is lost silently.
- Fields are read as `doctor` reads them: a field line starts a paragraph, and only the first
  line of a name counts. Each one lands in the task key that holds it: `Kind:` is `kind`,
  `Check on:` is `check_on` and `Not before:` is `defer_until`. What no key can hold stays in the
  task's notes as its own line: a value that does not parse, a repeated field and `Queue: ready`
  on an item that is not pending. A fenced code block goes to the notes line by line: a line in it
  that looks like a field or a `- Files:` bullet is text.
- A migration never drops text. A block of `TODO.md` outside every item (text after an item, a
  `###` subsection, a section without items) becomes a pending task holding the block whole in
  its notes, untriaged, for a person to sort or merge; the plan lists each block with its file
  and line number. In `TODO_LOG.md`, each block written outside the dated
  entries, such as a prose entry of an old log, becomes a closed task holding the block whole in
  its notes; only what is sure becomes a key: the title is its heading (or first line), and
  `closed` the day its heading gives (a month or a year gives its first day, and the note says so,
  as it does that the log recorded no state or evidence). The plan lists these blocks.
- The category of a task is the item's `**Category:**`, else its `##` section. A year, such as
  `## 2024`, is a section in `TODO.md` and only a date in the log. Text between a section's heading
  and its first item opens the notes of that item's task, and no line of it is read as a field.
  An item whose own category differs from its section keeps the section's name in its notes, as
  `Section: Launch week`. Two names that make one slug, such as `C#` and `C++`, stay two
  categories: `c` and `c-2`.
- A `Depends on:` that says more than its task ids stays in the notes whole, besides giving
  `blocked_by`, and an entry without a closing day says in its notes that it is closed on the
  migration day.
- The header of each file (its title, the quoted summary such as a history coverage note, the log
  marker) is kept verbatim in `.tadu/tadu.json` as `x-format-1-header`.
- The files are written into a staging folder (`.todo.migrating/`) and renamed to `.tadu/` at once,
  so an interrupted run leaves no half-written `.tadu/`. It refuses a repository that has no
  `TODO.md`, with exit status `2`, and one whose `.tadu/` folder is not a task backlog
  (`.tadu/ already exists; move it away first`). A `.todo.migrating/` that holds anything a
  migration does not write there is refused too, as is a repository where git has unmerged backlog
  files or ignores only some of the paths the tasks go to. A backlog with an item a stopped close left both open and closed
  (`T005`) is refused until that close is finished, or the task would be migrated twice.

A file edited while it is converted is kept and `migrate` exits `2`: run it again to bring the edit in.

Run `tadu sync . --write` afterwards to update the agent rules.

### Moving a backlog out of `todo/`

tadu 0.2 and older kept the task backlog in `todo/`. Every command still reads and writes a backlog
there, and `doctor` reports it (`C008`); a new one goes to `.tadu/`. `tadu migrate --write` moves it:

- the whole folder is renamed, with every file in it, and `TODO_HISTORY_INDEX.jsonl` becomes
  `.tadu/history-index.jsonl`. Nothing inside the files changes, so the format is still 2;
- commit the old and the new paths together. Git records the files as renamed, so
  `show --history` and `changes` go on across the move;
- a task that comes back to `todo/` later, as when a branch made before the move is merged, moves
  too when `migrate` runs again; one `.tadu/` already holds, equal, is removed;
- when `TODO.md` or `TODO_LOG.md` is there too, what it holds is brought in as below. Both steps are
  checked first, and a dry run shows both;
- until then, tasks in both folders stop every command but `migrate`, because no answer from one of them would
  be complete;
- it moves nothing and exits `2` when the same task differs between the two folders, when the two
  history indexes differ, or when a `tadu.json` left in `todo/` says something the one in `.tadu/`
  does not: merge those by hand. The same goes when `.tadu/` holds something else, when either folder
  is a symbolic link or has one inside, when git has unmerged tasks, and when git ignores a file in
  one of the two folders and not in the other, so that nothing leaves the repository or enters it
  unseen.

An older tadu does not see a backlog in `.tadu/`: its reading commands show no tasks, and `add`
refuses. Upgrade tadu on every machine first, and change the paths `todo/` that hooks, CI jobs and
formatter excludes name.

### Completing a migration

A migration only ends once nothing of the Markdown files is missing from `.tadu/`, and then they are
removed. Run on a task backlog with `TODO.md`, `TODO_LOG.md` or an archived year still beside it (a migration that
stopped, by this tadu or an older one; files edited or added since; a file written by hand next to
`.tadu/`), `tadu migrate` completes it:

- each item becomes its task, or merges into the task already made of it: a task's own values are
  never replaced, and what the item holds that the task lacks (a line edited since, a value the
  task changed since) is added to its notes under a line saying where it came from;
- a `Kind:`, `Check on:` or `Not before:` line an older migrate left in the notes becomes its key,
  tasks take back the IDs an older migrate lost, and the headers are added to `tadu.json`;
- text of `TODO.md` outside its items becomes pending tasks to triage, as in a first migration, and
  a task file a newer tadu wrote is left as it is, keeping the Markdown files; a completion that
  stops is finished by running it again;
- a task file that cannot be read stops it before anything is written, as the item may be in it. So
  do two files that hold the same id: keep one of them first.

### Recovering what an older migrate lost

An older tadu's migrate, whose files are gone, lost more: an `ID:` line with another line right
below it (how `tadu close` writes a log entry), so the task got a new id, its `ID:` line stayed in
its notes (`doctor` reports `J022`) and whatever named it points at nothing (`J012`); the `Kind:`,
`Check on:` and `Not before:` fields, left as note lines; the words of a `Depends on:`, a value it
could not parse, the first of a repeated field, the prose entries of the log and the headers.
`tadu migrate --recover` brings them back from git:

```bash
tadu migrate --recover          # lists each change
tadu migrate --recover --write
```

| Option | Meaning |
| ------ | ------- |
| `--recover` | complete the migration from git, as below |
| `--from REV` | the commit to read `TODO.md` and `TODO_LOG.md` from; default: the commit before the migration (the one that first added `.tadu/tadu.json`; failing that, the one before the latest commit that deleted them) |

It completes the migration as above, but for what happened since: a task deleted since is not made
again, and a value changed since stays without a note, as the change was yours. A task takes its
real ID back in the folder it is in now (`open/`, `closed/` or `archive/`) and every relation naming
the lost id follows; a real ID another task file has is refused and named, and so is an id
`doctor`'s `J005` or `J007` makes ambiguous.

- A recovery is done once per commit. Before it writes anything else, `.tadu/tadu.json` marks it
  pending (`x-format-1-recovering`), and `doctor` warns about it (`C005`) until a run of it
  finishes; a recovery that stops, at any point, or refuses something is therefore never silent,
  and running it again finishes it. A recovery from another commit waits until the pending one is
  finished.
- Once it finishes, the commit moves to `x-format-1-recovered`, and running it again from that
  commit (by any name) changes nothing, so a task, a note or a header it brought and you removed
  since stays removed; to redo a finished one, drop its commit from that list.
- Like every command it is a dry run until `--write`.

---

## list

Print backlog items as lines or JSON, filtered.

```bash
tadu list shop
```

```text
shop:TODO.md:10 [backlog] high **Checkout:** Reject duplicate webhook deliveries.
shop:TODO.md:14 [in_progress] - **Checkout:** Add the gift note field.
shop:TODO.md:16 [backlog/decision] high **Checkout:** Decide whether guest checkout keeps the phone field mandatory.
shop:TODO.md:26 [blocked] high **Shipping:** Switch to live carrier rates.
shop:TODO.md:38 [backlog/waiting] - **Shipping:** Carrier sends the production API key.
```

Each line is `repository:path:line [column] priority title`: `-` for no
priority (a task without a decided one shows `untriaged`),
`due YYYY-MM-DD` after the priority when the item has a due date, and the item's kind in the
brackets when it has one (`[backlog/decision]`). A task of a task backlog prints as
`repository:t-8c41d2e7 [column] priority title`. The title is the item's first paragraph, so a
hard-wrapped item shows whole; a title over 160 characters is cut to 157 plus `...` here (`--json` and `show` stay full).

**Filters** (all combine):

| Option | Keeps |
| ------ | ----- |
| `--project`, `--org`, `--role` | items of a workspace project, organization, or organization role |
| `--assignee ID` | items assigned to that person |
| `--column` | `backlog`, `ready`, `in_progress`, `blocked`, `done` or `cancelled` |
| `--priority`, `--min-priority` | that priority, or that priority and above (`untriaged` tasks count as above normal) |
| `--kind` | `task`, `decision`, `waiting`, `later`, or `unclassified` (no `Kind:`); a task backlog has it as its `kind` key, with `check_on` and `defer_until` for `Check on:` and `Not before:`, so all of this works the same there |
| `--label` | items with that label |
| `--category`, `--type` | any of the given, comma-separated |
| `--milestone` | items of that milestone (format 2) |
| `--parent ID` | the children of a task, one level only (format 2). `ID` is a task id, a unique prefix of 10 characters or more, or the key `list` prints (`shop:t-8c41d2e7`, which also keeps to that repository) |
| `--text REGEX` | case-insensitive match over title and text |
| `--due-before DAY`, `--due-within N`, `--overdue` | due before a day, within N days (overdue included), or before today |
| `--check-before DAY` | items to look at again before that day |
| `--include-cancelled` | keep cancelled items |
| `--open` | open items only; closed ones are not even read, so it is the fastest query for pending work |
| `--history` | closed items of all time instead of `--done-days`; cancelled ones still need `--include-cancelled` |
| `--view NAME` | a saved view of the workspace; filters given beside it win (needs `--workspace`) |

A closed child follows `--done-days`, `--history` and `--open` like any other item, so
`tadu list --parent ID --history --include-cancelled` lists every child a task ever had. A prefix
that names no task or several exits `2`; a full id is taken as given, so one with no children, or that no
task has, prints nothing.

**Order and paging.** `--sort file|priority|due|closed` orders the items. At most `--limit` print
(default 100, `0` for all), from `--offset`; when more match, a note on standard error says how
many and how to get them, so a long answer is never cut short silently. A pipe such as
`tadu list | grep` sees only that page: add `--limit 0`.

## show

Print one item by its key: its full text, then the relations that point at it (what it blocks,
its duplicates, what was discovered from it).

```bash
tadu show t-8c41d2e7
tadu show k-ea8beda0ec594e11 --json
tadu show t-8c41d2e7 --history
```

| Option | Meaning |
| ------ | ------- |
| `--json` | the same object as `list --json` |
| `--history` | also each change git recorded to the item (below) |
| `--field NAME` | only the history's changes of this field; repeat or comma-separate |
| `--since DAY`, `--until DAY` | only the history's commits from, or up to, this day (`YYYY-MM-DD`) |
| `--author TEXT` | only the history's commits whose author name contains it |
| `--done-days N` | how far back closed items are read for the relations that point at the item (default 14; `--history` reads them all) |

A task id may be a unique prefix of at least 10 characters. An item without an `ID:` field has a
derived `k-` key, which `list --json` shows; it changes when the item's title or file does. Exit
status `1` when no item has the key, or a prefix matches several tasks.

A closed item is found however long ago it closed. When the key names nothing among the open items and
those of the last `--done-days` days, `show` reads every closed item, and then the relations and the
short ids cover them all. Otherwise a closed item outside those days is not listed as pointing at this
one; `--history` reads everything. A prefix is always compared with every task, open, closed and archived.

### History

`--history` prints each change git recorded to the item, newest first, uncommitted changes on
top:

```text
2026-11-18 05:21  35857cd4fc  Ana  Close the webhook fix
  file: TODO.md → TODO_LOG.md
  state: in_progress → done
  day: none → 2026-11-18
  + - Result: A replayed delivery returns 200 without a second row
  + - Evidence: pytest tests/test_webhooks.py passes

2026-11-18 05:21  dc0244ad55  Ana  Start the webhook fix
  state: pending → in_progress
```

Each change is the commit's date, short id, author and subject, then the fields that changed
(`field: before → after`) and the other lines added (`+`) or removed (`-`).

- **Markdown items** are followed by their text through `TODO.md`, `TODO_LOG.md` and the log's
  archived years, so closing, archiving, a title edit or an `ID:` added later does not lose them.
  An item without an `ID:` is matched to its earlier version by its title or by the lines it
  kept; a rewrite that changes both in one commit starts its history there. Each change costs
  one `git log -S` search in the file the item is in: well under a second for a log of a few
  hundred kilobytes, seconds for one of megabytes with thousands of commits.
- **Task files** are followed through `open/`, `closed/` and the archive's year and month
  folders, so closing and archiving show as changes of their `file`. Keys are compared one by
  one; `notes`, `done_when` and `evidence` show as lines. A task that `tadu migrate` made goes on
  with the history of the Markdown item it came from (`format: 1 → 2`). One `git log` over the
  file's few possible paths finds every change.
- **Merges** appear when they left the item unlike every parent (a conflict resolved by hand, or
  two branches' edits combined), compared with their first parent; otherwise the branches' own
  commits show the changes.
- **JSON**: with `--json` the object gains `shallow` (whether the clone is shallow) and a
  `history` list. Each entry has `commit`, `short`,
  `parents`, `date`, `author`, `subject` (`null` for uncommitted changes), `merge`, `created`,
  `path`, `changes` (`field`, `before`, `after`), `lines` (`op`, `field`, `text`), `before_text`
  and `after_text`.
- It exits `1` when the checkout is not a git repository or git is not installed. A shallow
  clone's history stops at its oldest commit, which is noted on standard error.

### Filtering the history

```bash
tadu show t-8c41d2e7 --field state --field assignee     # who took it, and when it moved
tadu show t-8c41d2e7 --since 2026-11-01 --until 2026-11-30
tadu show t-8c41d2e7 --author ana --json
```

Each filter implies `--history`, and they combine:

- `--field NAME` keeps the commits that changed one of the fields named, showing only those
  changes. Names are those the history prints: `state`, `assignees`, `priority`, `due`, `title`,
  `labels`, `file` (where the item is), and any other field or task key; `assignee` and `label`
  name the list fields. A Markdown item's other lines are the field `text`; a task's `notes`,
  `done_when` and `evidence` lines are fields of those names. `--field` repeats, or takes a
  comma-separated list. `not_before` is another name of a task's `defer_until`.
- `--since` and `--until` keep the commits from and up to those days, both included, by the
  commit's own day (its author date where it was made). Uncommitted changes count as today. A first day
  after the last exits `2`.
- `--author TEXT` keeps the commits whose author name contains the text, in any case;
  uncommitted changes have no author and are left out.

With `--json` the `history` list holds the entries kept, with only the changes and lines of the
fields asked for. The MCP `show` tool and the board's History section filter by the same rules.

## changes

What changed across the backlog in a range of days, for a retro or a status report: what was
closed and by whom, what was reopened, started, blocked, created or edited.

```bash
tadu changes                                   # the last 14 days
tadu changes --since 2026-11-01 --until 2026-11-30
tadu changes --event closed,reopened --author ana
tadu changes --workspace ~/work --json
```

```text
tadu changes: 2026-11-01 to 2026-11-30 · 10 changes

Closed (1) · Ana 1
  2026-11-05  Ana  shop:t-3f2a1b4c  Ship the export.

Cancelled (1) · Ana 1
  2026-11-07  Ana  shop:t-3f2a1b4c  Ship the export.

Reopened (1) · Bob 1
  2026-11-06  Bob  shop:t-3f2a1b4c  Ship the export.  (state: done → pending)

Started (1) · Ana 1
  2026-11-03  Ana  shop:t-3f2a1b4c  Ship the export.

Blocked (1) · Bob 1
  2026-11-04  Bob  shop:t-3f2a1b4c  Ship the export.

Created (2) · Ana 2
  2026-11-01  Ana  shop:t-3f2a1b4c  Ship the export.
  2026-11-01  Ana  shop:t-55161023  Write the docs.

Changed (2) · Bob 2
  2026-11-02  Bob  shop:t-3f2a1b4c  Ship the export.  (priority: none → high)
  2026-11-02  Bob  shop:t-55161023  Write the docs.  (notes: 2 added, 1 removed)

Removed (1) · Bob 1
  2026-11-08  Bob  shop:t-55161023  Write the docs.
```

| Option | Meaning |
| ------ | ------- |
| `--since DAY`, `--until DAY` | the first and last day, both included (`YYYY-MM-DD`); by default today and the 14 days before the last day |
| `--event KIND` | only these kinds of change (below); repeat or comma-separate |
| `--author TEXT` | only commits whose author name contains it, in any case |
| `--field NAME` | only changes of these fields, as [`show --history`](#filtering-the-history) filters them |
| `--json` | one JSON object per change, newest first |

Each change is one item in one commit, grouped by kind, with how many and who made them:

| Kind | The commit |
| ---- | ---------- |
| `closed`, `cancelled` | moved the item to done, or to cancelled, or added it in that state |
| `reopened` | moved it from done or cancelled back to an open state |
| `started`, `blocked` | moved it to in progress, or to blocked |
| `created`, `migrated` | added it, still open; `migrated` when `tadu migrate` made it a task file |
| `changed` | changed anything else: a field, its text, its file, or its state back to pending |
| `removed` | deleted it from the backlog |

- A reopened item shows how its state went; a changed one, the fields that changed (all but
  its file) and, per field, how many lines it added and removed (`notes`, `done_when` and
  `evidence` of a task, `text` of a Markdown item).
- Days are the commits' own days (their author date where they were made), as for
  `show --history`. Only commits are read, not uncommitted changes.
- Both formats are read, and a range across `tadu migrate` too: the migration's tasks show as
  `migrated`, not as new tasks beside removed items. A Markdown item is followed into the log
  and the archived years like its history is; a task file through every folder.
- A merge shows only the changes it made itself; the branches' commits show theirs.
- One `git log` per repository walks back to the first day, and only the files each commit
  changed are read, so the cost follows the commits in the range, not the size of the backlog:
  a two-week range reads in well under a second on backlogs of thousands of items.
- With `--json` each object is a [history entry](#history) plus `repository`, `project`, `key`
  (the task id or `ID:`, `null` for an item without one), `title` and `event`.
- A repository git cannot read is reported on standard error and the others are still read.
  A first day after the last, or a bad workspace, exits `2`.

## next, inbox, urgent

Three commands answer what people ask of an agent. Each reads open items only, most pressing
first (priority, then the earliest date, then started before ready before backlog; an `untriaged` task
goes between high and normal, a `TODO.md` item without a priority last), takes
repository paths or `--workspace` and `--json`, and prints items as `list` does. On standard
error each says what else is open and which command lists it, so an agent that runs one finds the
others.

| Request | Command | Lists |
| ------- | ------- | ----- |
| "Work alone, I'll be away" | `tadu next` | the tasks and unclassified items [`ready`](#ready) lists, except those assigned only to someone else |
| "What's waiting for me?", "I'm here" | `tadu inbox` | decisions, `waiting` and `later` items whose `Check on:` day or `Due:` deadline has come, any other item whose `Check on:` day has come, and the person's blocked tasks |
| "What's urgent?" | `tadu urgent` | items of urgent or high priority, and items whose `Due:` or `Check on:` is tomorrow or earlier (`--days N` widens the window) |

```bash
tadu inbox shop --person ana
```

```text
Decide: choices a person must make
shop:TODO.md:16 [backlog/decision] high **Checkout:** Decide whether guest checkout keeps the phone field mandatory.

Chase: waiting on others, follow-up due
shop:TODO.md:38 [backlog/waiting] - **Shipping:** Carrier sends the production API key.

Blocked: tasks that cannot go on
shop:TODO.md:26 [blocked] high **Shipping:** Switch to live carrier rates.
```

- `inbox` and `urgent` group items under headings that say who acts: Do, Decide, Chase, Check and
  Blocked. With `--json` each object adds a `section` key (`do`, `decide`, `chase`, `check` or
  `blocked`) to the `list` keys.
- With `--workspace` and a configured [provider](workspace-and-board.md#sources), `inbox` also
  prints at most one line on standard error about the last [`settle --write`](#settle) on this
  machine: it never ran, it failed, it is more than a day old, or how many source links need a
  person. Standard output is the same with or without it.
- `next` and `inbox` act for `--person ID`, else the workspace's `me`: an item assigned only to
  others is left out, and an unassigned one is anyone's. Without a person every item counts, and
  the inbox has no blocked tasks, since nobody is named on them.
- What waits on others is `tadu list --kind waiting`; what to check is the inbox's Check section,
  or `tadu list --check-before DAY`.
- The line `next` prints on standard error counts each open item it does not list once. `to decide`,
  `to chase` and `to check` count what `inbox` lists; a `later` item whose day has not come is `kept
  for later`, a `waiting` one is `waiting with no follow-up due`, and a blocked item whose
  `Check on:` day has come is `blocked with a check due`. `waiting on another task` has an open
  `blocked_by` task, `under a deferred parent` waits with its parent, and `deferred to a later day`
  has a day ahead.

## ready

Print the open items that can start now, whoever acts on them, most urgent first: pending and
in-progress items with no open `blocked_by` task and no `defer_until` (`TODO.md`: `Not before:`)
ahead, except `waiting` and `later` ones. A task whose `parent` is deferred, by a future
`defer_until` or by kind `later`, waits with it at any depth;
`--with-deferred-children` lists those children anyway. Takes repository paths or
`--workspace`, `--json`, `--limit` and `--offset`.

## prime

```bash
tadu prime
```

Print a short briefing for an agent starting a session: how many items are open, the first five
tasks [`next`](#next-inbox-urgent) gives, how many wait on a person (`inbox`) and how many are urgent
or due by tomorrow (`urgent`), then the commands of the workflow for the backlog's format: `claim`,
`close --id` and `set` for a task backlog, `close --match` and `mark` for `TODO.md`. Unlike the
rule block `sync` writes, it is computed from the backlog each time. Takes repository paths or
`--workspace`, and `--person`.

On a checkout that holds [fact](#fact) collections it then prints one line per collection, sorted by
directory: `Facts <name> (<dir>): N current, N retracted, N stale, N claimed.` and the command
`tadu fact list --current --dir <dir>` to read them. A collection with findings or checks gets a second
line with their counts and commands, and one with [assessments](#assessment) a line that says so,
without numbers. A checkout without a collection prints nothing
more.

## similar

```bash
tadu similar "reject repeated webhook calls"
```

Print the open and closed items of all time most like the text, best first, each with the share
of words they have in common (0 to 1). Words are compared without case, accents or English
endings, in any script that puts spaces between them. Run it before adding an item: deciding whether one of them
is the same work is the agent's call. `--limit` (default 5) and `--open` narrow it; `--json`
prints one JSON object per item, the `list` keys and its `overlap`.

## feed

The recently-done feed: done and cancelled items of the last `--done-days` days (default 14),
newest first by their closing date, one JSON object per line with the same keys as `list --json`.
Items closed on the same day keep their repository and log order.

---

## add

Add one open item: on a task backlog a task file, otherwise an item in `TODO.md`. Like every
writing command it prints the change and writes only with `--write`, then runs `doctor`.

```bash
tadu add --title "Raise the acquirer limit or split large charges." --category Checkout \
  --kind decision --priority urgent \
  --note "Raising the limit needs a contract change; splitting ships today." --write
```

```text
- [ ] **Checkout:** Raise the acquirer limit or split large charges.

  ID: t-636b2853-f622-4fd9-accd-34ce0ce32741

  Kind: decision

  Priority: urgent

  Raising the limit needs a contract change; splitting ships today.
```

**In `TODO.md` (format 1)** the item goes last in its `## --category` section (created at the end
of the file when missing, and the title gets the `**Category:**` prefix), else at the end. It gets
a new `ID:` unless `--no-id`, then the fields given, then one paragraph per `--note`. Without
`--kind` the item is left unclassified.

| Option | Field |
| ------ | ----- |
| `--kind` | `Kind:` — `task`, `decision`, `waiting` or `later` |
| `--priority` | `Priority:` — `urgent`, `high`, `normal` or `low` |
| `--assignee` | `Assignees:` — person ids; repeat or comma-separate (also spelled `--assignees`) |
| `--due`, `--check-on`, `--defer-until` | `Due:`, `Check on:`, `Not before:` — `YYYY-MM-DD` (`--defer-until` is also spelled `--not-before`; two different days are refused) |
| `--label` | `Labels:` — slugs; repeat or comma-separate (also spelled `--labels`) |
| `--queue` | `Queue:` — `backlog` or `ready` |
| `--estimate` | `Estimate:` — minutes |

A value the fields table does not allow, a blank or multi-line argument, a category containing
`*` and a note that would read as a field, a list item or a fence exit `2` before anything is
written. A `TODO.md` with irregular line endings or an unclosed fence is refused, and so is a
change that would give `doctor` an error. The write is atomic, under an exclusive lock on the
repository (the same as `close`), and only when the file did not change since it was read.

Of the options of a task backlog, each `--done-when` is a `Done when:` paragraph and `--blocked-by`
(whole task ids) a `Depends on:` paragraph, as `tadu migrate` reads them back. `--type`, `--milestone`, `--parent`, `--discovered-from`,
`--created-by`, `--related` and `--link` have no place in `TODO.md` and are refused, never dropped.

**On a task backlog (format 2)** `add` first shows similar open and closed tasks, then writes
`.tadu/open/<id>.json` with `created` and `created_by` (`--created-by`, or `$TADU_ACTOR`).

```bash
tadu add --title "Reject duplicate webhook deliveries" --category billing --type bug --priority high --write
```

`--category` and `--type` take slugs declared in `tadu.json` (`general` and `untriaged` are
always allowed), and `--category` also takes a category's name: `--category "Launch week"` writes
the slug `tadu.json` declares under that name, else `launch-week`, and says so. `--priority` also takes `untriaged`, and `--milestone`, `--due`, `--defer-until`,
`--queue`, `--estimate`, `--parent` and `--discovered-from` set the keys of those names.
`--kind` and `--check-on` are stored as `kind` and `check_on`. `--no-id` is refused. These
options take one value each time and repeat for more: `--label` and `--assignee` (a person id or
`agent:<name>`; both also comma-separate), `--blocked-by`, `--related`, `--note` (one Markdown
line; `""` is a blank line), `--done-when` and `--link`. Task ids may be unique prefixes.

## mark

Set one open item's state or fields, in either format.

```bash
tadu mark --match "over 10,000 EUR" --state blocked \
  --note 'Blocked on the decision "Raise the acquirer limit or split large charges".' --write
tadu mark --match "over 10,000 EUR" --state pending --note "Decided: split charges above 10,000 EUR." --write
tadu mark --id t-8c41d2e7 --kind decision --priority high --write
```

- `--id KEY` picks the item by its key: its `ID:` or task id (a unique prefix of 10 characters or
  more will do), or the `k-` key `list --json` gives over the same repositories. `--match TEXT`
  picks the one open item whose first line (a task's title) contains it instead. No match or
  more than one exits `2` and lists the candidates.
- `--state` is `blocked` (`[!]`), `pending` (`[ ]`) or `in_progress` (`[~]`); it is optional when a
  field is given. `--note` adds a paragraph at the end
  of the item, and blocking needs one, since a blocked item names its blocker.
- `--priority untriaged` is for tasks; `TODO.md` refuses it. `--kind`, `--priority`, `--assignees`, `--due`, `--check-on`, `--defer-until`, `--labels`,
  `--queue` and `--estimate` set fields, checked as `add` checks them. An existing field line is
  replaced in place; a missing one is added as the item's last paragraph. A field cannot be
  cleared this way.
- It prints the diff, writes only with `--write`, and has the same checks, lock and refusals as
  `add`.
- On a task backlog the mark becomes [`set`](#set) changes of the open task: `blocked` takes the
  note as its `blocker` and leaving blocked drops it, another note is added to the notes, and
  the fields set the keys of those names;
  use `set` for the task's other keys, such as its type.

## close

Close one open item with its proof: into `TODO_LOG.md` (format 1), or into `.tadu/closed/`
(format 2).

```bash
tadu close --match "Fix the header" --evidence "tests/test_header.py passes" --result "The logo shows again" --write
```

```text
- [x] 2026-10-19 — **Frontend:** Fix the header
  - Result: The logo shows again
  - Evidence: tests/test_header.py passes
```

| Option | Meaning |
| ------ | ------- |
| `--id KEY` | the item's key, as [`mark`](#mark) takes it |
| `--match TEXT` | the one open item whose first line (format 2: title) contains it |
| `--evidence TEXT` | close as done (`[x]`) with this `Evidence:` |
| `--decided ANSWER` | format 2: close a decision as done, with the answer as its result (its evidence then only says so: "Decided; the answer is the result.") |
| `--resolution TEXT` | close as cancelled (`[-]`) with this `Resolution:` |
| `--duplicate-of ID` | format 2: cancel as a duplicate of that task |
| `--superseded-by ID` | format 2: cancel as replaced by that task |
| `--result TEXT` | the `Result:` line (format 2: with `--evidence` only, and the title by default) |
| `--category`, `--title` | format 1: the entry's category and text |
| `--date DAY` | the closing day (default today) |
| `--write` | apply instead of printing the diff |

One of `--id` or `--match`, and one of `--evidence`, `--decided`, `--resolution`, `--duplicate-of`
or `--superseded-by`, is required. A blank value is refused in both formats.

**Format 1.** The item is removed from `TODO.md` with its indented continuation lines and written
into `TODO_LOG.md` as a dated entry; `close` prints the diff of both files, and after `--write`
runs `doctor` and exits with its status.

- The category is `--category`, else a `**Category:**` prefix the item already has, else the `##`
  section the item sits in, else `General`. `--title` takes the place of the whole title and may
  name a category of its own. Continuation lines of the item are kept under the
  entry, before `Result:`.
- The entry goes under the `## YYYY` heading of its date, into the `### YYYY-MM` section, else a
  `###` section headed by that very day, else a new section; missing headings are created.
  Whether it goes at the top or the bottom of its section follows the order the log already
  keeps its dates in; with no clear order it is appended.
- No match, or more than one, exits `2` and lists the candidates with their line numbers. Blank or
  multi-line values exit `2`. Each file keeps its own line endings; a file mixing CRLF and LF, or
  holding a bare CR or a Unicode line separator, is refused, and so is an item whose indentation
  leaves a code fence open, or a log that leaves one open where the entry would go.
- A close whose result would give `doctor` an error the files did not already have is refused
  before anything is written. An item that was the last one leaves `TODO.md` with its legend.
- `TODO_LOG.md` is written first, then `TODO.md`, each atomically, under an exclusive lock on the
  repository directory (POSIX) and only when neither file changed since it was read. If the
  second write fails, the message names the line to delete by hand.
- A close stopped between the two writes (Ctrl-C, a killed process, a crash) leaves the item in
  both files, which `doctor` reports as `T005`. Run the same close again to finish it: the item
  is removed from `TODO.md` and nothing is logged twice. The entry already written is the record,
  so its date, title and category stay; evidence the new run gives that the entry lacks is added
  as another `Evidence:` line, and a `Result:` the entry has none of, goes in before its proof, and
  text the item gained since where the item has it. Run on another day than the entry's, it adds that day as
  `Close run again: YYYY-MM-DD`, as the entry keeps its own. A close asking for another state, or
  another `Result:` or `Resolution:` than the entry has, is refused and names what is recorded, so
  nothing is replaced; so is an item with the `ID:` of an entry about something else. Items without
  an `ID:` cannot be matched and are closed as usual.

**Format 2.** `close` appends `closed`, `result` and `evidence` (or `resolution`) and moves the
file to `closed/`. Evidence the task already holds stays, before the new line. Closing only adds lines, so it merges with edits made on other branches. It
reports each task that waited on the closed one and changes none of them: when nothing else blocks
a blocked one, the line ends with the `tadu set` command that moves it to pending.

A decision somebody made is done, not dropped: close it with `--decided` and the answer, or with
`--evidence` and `--result` when the decision is recorded somewhere else, such as a commit.
`--resolution` is for a decision nobody needs any more, and `close` says so when it is used on one.

```bash
tadu close --id t-5b1e8d3c --decided "Split charges above 10,000 EUR." --write
```

The closed file is written before the open one is deleted; a close stopped in between leaves
both, which `doctor` reports as `J007`, and other commands on that task say so. Run the same close
again (by `--id` or `--match`) to finish it, on the same terms as a format 1 close: the closed
file's `closed` date, `result` and `resolution` stay, new evidence is appended, a result that was
only the default (the title) takes the one given, and another state, result, resolution or
duplicate is refused. An open copy edited since is refused too, with the keys that differ.

## reopen

Bring a done or cancelled task back to pending (format 2), when it was closed by mistake or closed
the wrong way.

```bash
tadu reopen t-8c41d2e7 --reason "The retry path still fails" --write
```

The file moves from `closed/` or `archive/` to `open/`. What it was closed with leaves its keys and
goes to the end of its `notes`, so nothing recorded is lost:

```text
Reopened 2026-11-20: The retry path still fails
- Was done, closed 2026-11-18.
- Result: Duplicate deliveries are rejected
- Evidence: pytest tests/test_webhooks.py passes
```

- `--reason` is required and takes one line. `--root DIR` names the repository, or `--workspace`
  and `--repository`. The task is given by its id or a prefix of it, as [`set`](#set) takes it.
- The task comes back as `pending`, whatever it was before; `started` and the assignees stay. Take
  it with [`claim`](#claim), or close it again the right way.
- It reports the open tasks that wait on this one without being blocked, and those this one still
  waits on, and changes none of them.
- An open task is refused, and so is a `TODO.md` backlog, whose log only grows: add a new item
  there that names the closed one.
- The open file is written before the closed one is deleted. A reopen stopped in between leaves
  both, which `doctor` reports as `J007`; run it again with the same reason to finish it.

## set

Change fields of a task (format 2).

```bash
tadu set t-8c41d2e7 due=2026-11-20 "labels+=webhooks" --write
```

`key=value` sets a key, `key+=v` and `key-=v` add to and remove from a list, `key=` removes the
key. To replace a list, give its first entry with `=` and each other one with `+=`
(`"notes=First." "notes+=Second."`); a JSON array is refused. Several values for a list are separated
by commas, except in `links`, `files`, `notes`, `done_when` and `evidence`, whose entries may hold
one: give those one at a time. A relation can lose the id of a task that no longer exists (`J012`), but never gain one. A change
that leaves the task as it was says so and does not write the file. Moving to `in_progress` sets
`started` once. `set` never changes `tadu`, `id`, `started`, `closed` or `moved_to`, and neither closes a task
nor reopens one: that is `close`, so a closed task always has its proof, and [`reopen`](#reopen).
The other keys of a closed or archived task can be corrected with it, `result` and `evidence`
included, as long as the task stays a valid closed one.
`--root DIR` names the repository (default `.`), or `--workspace` and `--repository`. In
`TODO.md` use [`mark`](#mark), which sets the fields an item has.

A task id may be given as any unique prefix of 10 characters or more, and that is how the
reading commands and the messages of the commands that change tasks print it. `--json` and file paths
give the full id.

## claim

Take an item: add the person to its assignees and start it, in either format; a task also gets
`started`.

```bash
tadu claim t-8c41d2e7 --as agent:claude --write
```

It refuses a blocked, deferred (`defer_until`, `Not before:`) or closed item, and one someone
else has in progress unless `--force`, which makes the claimer its only assignee. A claim checks the
current backlog, so agents on different branches can still claim the same item; what they wrote may
need resolving when the branches merge. The key is as [`mark`](#mark) takes it; `--root DIR` names the
repository, or `--workspace` and `--repository`.

## move

Move open tasks to the backlog of another repository (both in format 2).

```bash
tadu move t-8c41d2e7 --to ../shop --category orders --label shop --write
tadu move t-8c41d2e7 t-3b52f0c9 --workspace . --repository api --to shop --write
```

Each task goes to the other backlog's `open/` with its state, notes and dates, and with a new id, so
no id is in two repositories. Here it moves to `closed/` as `cancelled`, with where it went:

```json
"resolution": "Moved to shop.",
"moved_to": {
  "task": "t-3f0b7c52-6d1e-4a94-8b27-0c9de4f1a683",
  "repository": "shop"
}
```

- `--to` is the repository that gets the tasks: its root, or with `--workspace` its key there, and
  then the workspace must let you write to both. `--root DIR` (default `.`), or `--workspace` and
  `--repository`, names the one they are in. A task is given by its id or a prefix of it, as
  [`set`](#set) takes it.
- With several tasks, one refused task stops them all, and nothing is written.
- `--label NAME` records a name for the other repository. Without it only the new ids are recorded,
  so a public backlog never names a private repository by accident.
- `--category`, `--type` and `--milestone` replace those of every task given. A name the other
  backlog does not declare is refused, with the declared ones; `--milestone ''` leaves the
  milestone out.
- Relations hold only inside one backlog. Those between the tasks given are kept, with the new ids,
  and so are those to a task moved there before. A `blocked_by`, `parent`, `related` or other
  relation to a task that stays is refused: move that task too, remove the relation with
  [`set`](#set), or give `--drop-relations` to leave it out there (the closed task here keeps it).
  A blocked task that would be left without a `blocked_by` needs a `blocker` first. An open task
  that stays and names a moved one in `blocked_by` or `parent` is refused too, with or without
  `--drop-relations`, since it would wait on a cancelled task.
- The link of a task [adopted](#adopt) from a source follows it. Give the `--workspace` it was
  adopted in, with `--repository` and `--to` as keys of it: `--write` then publishes the changed
  link to the workspace's remote, as `adopt` does. When the push is refused, the task is written
  there and still open here, and the same command finishes the move.
- A moved task cannot be [reopened](#reopen) here: work on it where it is now, or move it back.
- The tasks are written there before they are closed here. A move stopped in between leaves them in
  both backlogs; `doctor` reports `W005` when it is given both repositories, or their workspace, and
  running the move again with the same options finishes it. When it stopped later, with a task
  in `open/` and `closed/` here, `doctor` reports `J007`, and the same command finishes it. A copy
  changed since is refused, not overwritten.
- After a stop, a move of the same task to a third repository is refused while the copy in the
  second exists. tadu notes where a move goes in its state directory (`TADU_STATE_DIR`), so a move
  stopped on another machine is not known on this one.
- It is also an [MCP tool](agents.md#mcp-server) and a
  [board](workspace-and-board.md#changing-items-on-the-board) action, between repositories the
  server was started with. An adopted task moves only on the command line, and a board with
  `--auth github` refuses every move.

## adopt

Turns one item of another system, a *source* such as a mail, into a task and links the two. It
needs a [workspace with a provider](workspace-and-board.md#sources).

```bash
tadu adopt mail:a1 --workspace ~/work/acme-workspace --repository shop --title "Prepare the quote"
tadu adopt mail:a1 --workspace ~/work/acme-workspace --repository shop --title "Prepare the quote" --write
tadu adopt mail:a1 --workspace ~/work/acme-workspace --repository blog --task t-9f1c2a7e --write
```

`SOURCE` is `PROVIDER:ID`. It prints the source's title and its parts, the separate things it asks
for (the first 20), since completing a source completes all of them. A dry run already fetches the
workspace and the repository and runs the provider's program. `--title` adds a task and
takes the field options of [`add`](#add), but for `--no-id`; `--task` links an existing open task
and takes none of them. Nothing from the source is written to the task: the only thing added to it
is a mark, a random `urn:uuid:` in `links`. The task file is yours to commit. With `--title` the
new task's ID is drawn when it is written, so the `task` and `path` a dry run prints are not those
of the real write.

In a partial clone (`git clone --filter=blob:none`), `adopt`, `settle` and `release` fetch the few
files they need from the remote, with a limit of 60 seconds for each and without asking for a
password. A file that cannot be fetched is an error, never read as one that is not there. The
commands that read history (`show --history`, `changes`, `doctor`) leave the fetching to git. It
stops when an HTTP server sends nothing for a minute, and has no limit over ssh. It may ask for a password in a terminal, and never in `tadu mcp`, a hook or a
pipe.

With `--write` it writes the task first, then commits the link on the workspace's remote branch and
pushes it, leaving the working tree alone; the commit is signed when `commit.gpgSign` is set. When the link is not published, or that is not known, it
exits `2` with the task written: run it again with `--task ID`. Adopting a source that already has a
link adds the task to it and stores the current revision. After the push it asks the provider again
and warns on standard error if the source was completed meanwhile.

It refuses, writing nothing: an unknown provider; a source that is not open; a repository that is
not in the workspace, has no checkout or no remote here, or is `read` only; a `TODO.md` backlog; a
`--task` that is not found or not open, in this checkout or on the remote (one the remote does not
have yet is accepted); a workspace repository without a git identity; and any
invalid file in `source-links/`.

`--json` prints one object: `source` (as given), `state`, `title`, `parts` (the first 20),
`parts_left_out` (how many more there are), `repository`, `task`, `path` and `written`.
`--workspace` is not read from a config file. Exit `0` or `2`.

## settle

Completes each adopted source whose tasks are all done. It needs a
[workspace with a provider](workspace-and-board.md#sources).

```bash
tadu settle --workspace ~/work/acme-workspace
tadu settle --workspace ~/work/acme-workspace --write
tadu settle --workspace ~/work/acme-workspace --json
```

For every link not released it reads the tasks, asks the provider and applies the first row that
matches:

| Source | Tasks | `code` | Needs a person |
| ------ | ----- | ------ | -------------- |
| provider failed, or `unknown` | any | `provider_failed` | yes |
| `missing` | any | `missing` | yes |
| `completed` | all done or cancelled | `settled` | no |
| `completed` | any other | `tasks_not_closed` | yes |
| `open`, revision differs from the link | any | `held` | yes |
| `open` | any cancelled | `cancelled` | yes |
| `open` | any unreadable | `unreadable` | yes |
| `open` | any open, or not on the remote yet | `waiting` | no |
| `open` | all done | `due` | yes |

A task counts as done only on the remote: settle asks each repository's remote for its default
branch (or uses the workspace's `branch`), fetches it and reads the task there, with its mark. A
task closed but not pushed is still open. The workspace file and the links are read from the
workspace's remote too, so a clone that was never pulled decides the same.

A `due` source is completed only with `--write` in a workspace the provider's `auto` lists;
otherwise it is reported. Before each completion settle fetches the workspace and that link's
repositories again, asks the provider again, reads the workspace once more, and completes only if
the link is unchanged and still due. A dry run also fetches and asks the provider for each source;
it never asks it to complete one. settle writes nothing in any repository.

With `--write`, settle saves on this machine, per workspace, when it ran, whether it `ran` (exit
`0` or `1`) or `failed` (exit `2`), and how many entries it reported and how many need a person:
no ID, name or message. A dry run saves nothing. When the state directory cannot be written,
settle says so on standard error and exits as it would have. A run stopped by an error or by Ctrl-C
saves `failed`; one killed by SIGTERM or SIGKILL saves nothing, so the previous result stays until
the next run or until it is more than a day old. [`inbox`](#next-inbox-urgent) with
`--workspace` reads it.

After asking to complete, the `code` can also be:

| `code` | Meaning | Needs a person |
| ------ | ------- | -------------- |
| `completed` | the provider completed the source | no |
| `held` | the link or the source changed during the run; nothing was done | yes |
| `refused` | the provider refuses, with its reason | yes |
| `outcome_unknown` | the provider failed while completing; the next run will tell | yes |

An entry of `source-links/` that is not a valid link is reported as `invalid`, with
`source-links/<name>` as its source, and two active links for one source are `invalid` too. For two
links, merge their `tasks` into one file, delete the others and push: deleting one as it is can
drop a task that is still open. Fix an invalid file, or upgrade tadu if a newer one wrote it, and
delete it only if its tasks no longer matter. An invalid file does not stop the other links. A
source it names is `held`, and so is one whose turn comes after a file that cannot be read appears
during the run.

It prints one line for each link that is not `settled` or `waiting`, with the tasks of those that
need a person. `--json` prints one object for every link, those two included: `source`, `code`,
`person`, `detail` and `tasks` (each `repository task-id`), with the source and the tasks unaltered.

Exit `0` when nothing needs a person, `1` when something does, and `2` when it could not run: the
workspace cannot be fetched or read, or your config cannot be used. When the workspace is lost
between two completions it completes no more, prints what it had, and exits `2`.

---

## release

Stops following a source: the source stays as it is, and its link no longer counts.

```bash
tadu release mail:a1 --workspace ~/work/acme-workspace
tadu release mail:a1 --workspace ~/work/acme-workspace --write
```

It marks the source's link `released` with today's date, commits that on the workspace's remote
branch and pushes it, leaving the working tree alone. A dry run still fetches, which updates
remote-tracking branches and nothing else. It neither needs nor asks a provider, so you can release a
source after removing its provider from your config. The tasks keep their marks, which mean nothing
without the link. Adopting the source again starts a new link.

It refuses, changing nothing: a source with no active link, or with two, and any invalid file in
`source-links/` ([what to do](#settle) about those is the same as for `settle`). When the release is not published, or that is not known, it exits `2`. Run it again
without `--write` first: the dry run lists the tasks the link holds now. No active link means the
release was published (the message names the day); tasks you do not expect mean the source was
adopted again, and `--write` would release that new link. `--json` prints one object: `source` (as
given), `released` (the day), `tasks` (each `repository task-id`) and `written`.
`--workspace` is not read from a config file. Exit `0` or `2`.

---

## doctor

Check repositories against their format; it never writes. See [doctor.md](doctor.md).

```bash
tadu doctor
tadu doctor --workspace ~/work
```

It checks the roots given (default `.`). With `--workspace` it checks the files of every
repository checked out on this machine, then the workspace's items as a whole; with
`--repository` only that repository's files. `--json` prints one JSON object per finding. Exit
status `0` when there are no errors (warnings alone still exit `0`), `1` when at least one error
is reported.

## archive

Move old closed tasks to `.tadu/archive/YYYY/`, or `YYYY/MM/` for a busy year, as the archive
policy in `.tadu/tadu.json` says (format 2). Without a policy nothing moves. Files move unchanged;
the archive year and month come from each task's `closed` day. When closed tasks are due to move
and the command has not run, `doctor` says so (`C006`); `tadu archive --write` moves them.
A task with files in several folders (`J007`) is left where it is and named on standard error.

A policy that `doctor` rejects (`C002`) moves nothing and exits `2`. A closed task whose file `doctor`
rejects (`J003`) stays where it is, and does not count towards `keep_closed`.

## fmt

Rewrite task files that are not in canonical form (format 2), as `doctor` reports with `J004`,
and the fact, finding, check and assessment files of the checkout's collections (`V003`). It works
under each collection's lock, and refuses a file that changed while it ran.

---

## board

Serve a kanban page of one repository, or of every repository of a workspace, read-only unless
`--allow` says more. See [workspace-and-board.md](workspace-and-board.md).

```bash
tadu board                      # the repository, or the workspace, in this directory
tadu board --workspace ~/work   # the ones of another directory
```

| Option | Meaning |
| ------ | ------- |
| `--workspace DIR` | the directory with a `tadu-workspace.toml`, or a repository with a backlog (default: the config file's workspace, else the current directory) |
| `--host` | address to bind (default `127.0.0.1`) |
| `--port` | port to bind; `0` for any free port (default: one derived from the directory's path) |
| `--done-days` | closed items shown (default 14; the page can change it) |
| `--auth {token,github}` | who may open the page: `token` (default), the one person who has the printed URL, or `github`, a team signing in with GitHub, which needs a workspace (see the [team board guide](team-board.md)) |
| `--public-url URL` | with `--auth github`: the https address people open; may include a subfolder |
| `--sign-in-limit LIMIT` | with `--auth github`: sign-ins started or finished per address (default `10/minute`; such as `5/minute;50/hour`, or `off`); beyond it `429` with `Retry-After` |
| `--idle-timeout TIME` | with `--auth github`: how long an unused session lasts (default 14 days; such as `8h`) |
| `--proxy-hops N` | with `--auth github`: read the client's address from this many trusted reverse proxies (default 0) |
| `--allow` | what the page may do: `read` (default), `write` (add, mark, close, reopen, set, claim and move items) or `admin` (also `sync`, `init`, `archive`, `fmt` and `migrate`) |

Each option but `--allow` can also be set in a [config file](workspace-and-board.md#config-files)
(`[board]`); `--public-url`, `--sign-in-limit`, `--proxy-hops` and `--idle-timeout` need
`--auth github`, and a config file that sets them without it stops the board, naming the file.

## mcp

Serve the commands as [Model Context Protocol](https://modelcontextprotocol.io) tools over
standard input and output: the reading ones by default, and the writing ones with `--allow write`
(or `admin`, as for `board`). Takes repository paths or `--workspace`. Tool calls ignore config
files (they run with `--no-config`). When a checkout of the scope holds a fact collection it also
offers the read-only tools `fact_list` (`current`, `stale`, `claimed`, `topic`, `subject`) and
`fact_show` (`id`), both with `repository` to read the checkout of one. They read the checkouts of the scope, whatever the working directory, and ignore
config files: `fact_list` joins the output of every checkout, `fact_show` answers from the one
checkout that holds the id. See
[agents.md](agents.md#mcp-server).

## fact

When to use a fact, a check, a finding or an assessment: [records.md](records.md#which-record-to-use).

Verified facts in a collection (a directory with `tadu-facts.json` inside a git checkout; `--dir`,
default `facts`). Every subcommand that changes files is a dry run until `--write`; exit 1 means
the format refused the change, exit 2 a usage or scope error (no git checkout, no manifest, an
unknown or ambiguous id, a newer format).

- `fact init` creates an empty manifest. A place `doctor` would report (`K002`), such as inside another
  collection, `.tadu/`, or a directory that holds a backlog, exits 2.
- `fact add --topic T --subject S --predicate P --value V --as-of DATE --title T --statement LINE
  --by WHO [--supersedes ID] [--source-kind KIND source options]` writes a `claimed` fact. It prints
  the facts with the same subject and predicate first. `--value` is read by the predicate's type.
- `fact source ID KIND source options [--replace INDEX]` adds a source to a claimed fact, or with
  `--replace` puts it in the place of a wrong one, given by the number `fact check` prints; a file's
  `sha256` is computed. Source options: `--root --path --page --reference --issuer --citation --article
  --version-date --url --court --date --ecli --number --paragraph --retrieved --channel --id --from
  --attested-by --quote`; each kind takes only its own fields.
- `fact set ID key=value ...` changes keys of a claimed fact. A list takes one text or a JSON
  array, and money is written `12.50 EUR`.
- `fact check ID` prints one line per source (index, kind, hash, quote, reason, problem code) and
  writes nothing. It exits 1 when `fact verify` would refuse a source: its file differs, is missing or is
  outside its root, or the quote is not in it.
- `fact verify ID --by PERSON` seals a claimed fact and moves it to `closed/`. It re-runs the checks
  and refuses (exit 1) when a document's hash differs (V008), its file is missing or outside its
  root (V009, V020) or its quote is not found (V019), when the fact has no source, when PERSON is
  blank or `agent:<name>` (a person must verify), or when `supersedes` does not name a current
  verified fact of the same subject and predicate. It records `checks` on every document and every
  ruling with a path and hash; a quote that cannot be checked (no `pdftotext`, V010) is recorded as
  `unchecked` with its reason. `verified` is today and `seal` covers the final content.
- `fact refute ID --resolution TEXT` closes a claimed fact shown false (it needs at least one
  source); `fact drop ID --resolution TEXT` closes one that no longer matters. Neither seals.
- `fact list [--current] [--stale] [--claimed] [--topic T] [--subject S] [--person P] [--json]` lists one
  collection when `--dir` is its directory, and every collection of the checkout when `--dir` is any
  other directory of it (default `.`; a manifest that does not load is skipped with one warning on
  stderr). A stale fact is a current one past its review date, so
  without a status option it shows current facts (stale ones labelled `stale`, retractions
  `retracted`) and claimed facts; `--current` shows the same without claimed facts, `--stale` only
  stale facts, `--claimed` only claimed ones, and options combine. A line
  gives id, status, topic/subject/predicate, value, date, `verified_by`, and `[attested]` for a fact
  that rests on an attestation. Sorted by topic, subject, predicate and date. `--json` prints the
  stored objects plus `status`, sorted by id. `--person` keeps the facts that the `person_rules` of
  their collection give that person.
- `fact show ID` prints one fact, its statement, its successors and predecessor, its persons, the
  [findings](#finding) that rest on it, and the
  `path:line` of each `[[fact:ID]]` citation in the files the collections' `scan` globs select
  (relative to the checkout root, minus `scan_exclude`; files over 2 MB, not UTF-8 or reached
  through a symlink that leaves the checkout are skipped). A hit in a file whose first line is
  `<!-- tadu:frozen -->` is listed and marked `(frozen)`.
- `fact cite ID` prints `[[fact:<full id>]]`. An unknown or ambiguous id (candidates listed) is
  exit 2. These three read only and take no lock.
- Rerunning `verify`, `refute` or `drop` finishes a move that stopped half-way (the fact in both
  `open/` and `closed/`) and changes nothing else; when the open copy was edited since, it refuses
  (exit 1) and leaves both files.

`--by` (also `--as`) is declared attribution: tadu cannot authenticate who ran the command. The
same holds for `verified_by`: tadu cannot tell a person from an agent that types a person's name; it
only refuses the `agent:` prefix.

`doctor` reads the documents a collection's `scan` selects for `[[fact:ID]]` citations (D001 to D004)
and for the `tripwires` of current facts (D005); a line may carry `<!-- tadu:allow ID -->` for a fact,
and a file whose first line is `<!-- tadu:frozen -->` is skipped. A tripwire is a Python regular
expression matched per line, case-insensitive; give both word orders, for example
`(awaiting|pending).{0,80}(letter|report)|(letter|report).{0,80}(pending|awaited)`. A pattern that
repeats a group holding a repeat, such as `(a+)+$`, can hang the scan, so it is refused (V021, and
`fact set` exits 1): write `(a++)+` (possessive) or `(?>a+)+` (atomic group) instead. Only the first
2000 characters of a line are matched.

What this cannot catch: prose that contradicts a fact in words no tripwire anticipates, prose that
cites a fact and still misstates it, and an assertion with no citation at all. Citations make the
drift visible; they do not prove the surrounding sentence. The format is in
[facts-format.md](../spec/facts-format.md).

## finding

Conclusions in a fact collection, and the facts and checks each one rests on. When a fact under a
finding is superseded, retracted, refuted, dropped, edited or goes stale, `doctor` says so (N001 to
N003). `--dir` follows the [fact](#fact) commands, changes are dry runs until `--write`, and ids may
be unique prefixes.

- `finding add --topic T --subject S --statement LINE... --strength
  firm|medium|arguable|risk|context --by WHO [--fact ID]... [--check ID]... [--person P]...
  [--favours P] [--missing LINE]... [--corrects ID] [--correction LINE] [--note LINE]...
  [--link TEXT]...` writes a finding. It needs at least one fact or check. `--by` also counts as the
  first review.
- `finding set ID key=value ...` changes keys; `key=` removes an optional one. A list takes one text
  or a JSON array, `key+=value` adds to it and `key-=value` removes an item given whole or by a
  unique beginning. `id`, `created*`, `reviewed*` and `seen` cannot be set.
  An `x-` key holds one text: `x-clause=7`.
- `finding review ID --by WHO` prints one line per fact and check: unchanged, edited, past its date,
  or superseded with the old and the new value. With `--write` it puts each successor in place of the
  fact it supersedes and records the review. It refuses (exit 1) when a fact was retracted, refuted
  or dropped, or two facts supersede it: change the finding, or add another with `--corrects`. A
  review does not silence N002; only a newer fact does.
- `finding list [--topic T] [--subject S] [--person P] [--review] [--all] [--json]` lists the findings
  that hold and those to review; `--review` only the latter, `--all` the corrected ones too.
- `finding show ID` prints the finding, the state of everything under it, and what it corrects or is
  corrected by.

If the conclusion survives a change, run `review`. If its wording changes, run `set` and then
`review`. If it was wrong, run `add --corrects`.

```bash
tadu finding add --topic housing --subject deposit-return --strength firm --favours tenant \
  --statement "The tenant can claim the whole deposit back." \
  --fact f-3b1e6a52 --check c-81f2d6b0 --by agent:claude --write
tadu finding list --review
```

## check

What was looked for, how, and what came out, so nobody repeats a search that found nothing.

- `check add --topic T --subject S --question LINE --how LINE... --status
  answered|not-found|unanswered|pending --by WHO [--result LINE]... [--checked DATE]
  [--evidence ROOT:PATH]... [--person P]... [--note LINE]... [--link TEXT]...` writes a check. Any
  status but `pending` needs a result; `--checked` defaults to today. Evidence must exist.
- `check set ID key=value ...` changes keys as `finding set` does. After repeating a check, set
  `status`, `result` and `checked`; a different outcome asks for a review of the findings on it.
- `check list [--topic T] [--subject S] [--person P] [--status STATUS] [--json]` lists checks.
- `check show ID` prints a check and the findings that rest on it.

`how` is text for a person or an agent: no command runs it.

```bash
tadu check add --topic housing --subject landlord-objection --status not-found \
  --question "Did the landlord object to returning the deposit?" \
  --how 'Search the mailbox for "deposit", 2026-03-01 to 2026-04-30' \
  --result "No objection in the mailbox." --by agent:claude --write
```

## assessment

The whole cycle, with an example, is in [records.md](records.md#the-life-of-an-assessment).

What each model thinks of a fact, finding or check, so that records that are not clear can be worked
on later and a better model can look again. tadu calls no model, and an assessment never verifies a
fact. `--dir` follows the [fact](#fact) commands, changes are dry runs until `--write`, and ids may
be unique prefixes.

- `assessment brief ID` prints one self-contained text: what the verdicts and the percentage mean,
  the record, the full content of each fact and check it rests on, the evidence numbered `E1`, `E2`
  and so on (a file, a folder, missing on this machine or different from the recorded hash), the
  other records of the collection on the same subject or topic, and a JSON form. Those are named by
  id, topic, subject and, for a fact, title, without what they say, so the model can ask for one
  that may contradict the record: the same subject first, at most 30, without closed or replaced
  ones. It never mentions an opinion. When the record or something under it is not committed, a
  note on stderr says so. For a web chat, paste it, attach the files it lists and ask for the form
  back.
- `assessment add --answer FILE --by WHO [--model M] [--new-maker] [--outdated]` records the filled
  form; `-` reads it from standard input, and `--model` replaces the model in it. It refuses (exit 1)
  a key outside the form, a record that changed since the brief (`--outdated` keeps the opinion as
  one of the earlier text), and a maker the collection does not know yet, naming the known ones
  (`--new-maker`).
- `assessment settle ID --as fixed|stands|invalid|reopened --reason LINE --by WHO` closes a doubt or
  disagreement, or sets any assessment aside as `invalid`. ID is the assessment's, as `show` prints
  it. An `agent:<name>` is refused for an objection to a verified fact.
- `assessment list [--group G]... [--kind fact|finding|check] [--topic T] [--subject S] [--person P]
  [--without MODEL [--since DATE]] [--limit N] [--offset N] [--all] [--json]` prints the size of each
  group (`disagree`, `doubt`, `recheck`, `open`, `agreed`) and then the records, worst first, 20 at a
  time, each with its current opinions and open objections. `--all` or `--group agreed` shows the
  agreed ones. `--without` takes `<maker>/<model>` or a maker and keeps the records it has not really
  looked at; `--since` ignores its looks before a day.
- `assessment show ID` prints every opinion of one record, oldest first, with its settlements. ID is
  the record's or that of one of its assessments.

Two roles keep opinions independent. Whoever organises reads `assessment list` and chooses. Whoever
judges gets only briefs, in a new conversation, and is not told why those records were chosen. Keep
verdicts out of commit messages and task titles. The groups, the fingerprint and the settlements are
in [facts-format.md](../spec/facts-format.md#an-assessment).

```bash
tadu assessment brief n-5d0c7a1e --dir facts > brief.txt
tadu assessment add --answer answer.json --by agent:reader --write
tadu assessment list --group disagree --group doubt
tadu assessment settle a-7c1e4b90 --as stands --by agent:reader --write \
  --reason "The signed inventory, page 2, gives the day."
tadu assessment list --all --without example-labs/reader-6
```

## hook claude

A Claude Code `PostToolUse` hook that runs the doctor checks after an agent changes the backlog.
See [agents.md](agents.md#claude-code-hook).

## hook codex

The hooks of the Codex plugin. On a prompt that asks about the backlog it adds the briefing of
[`prime`](#prime); after a shell command or a patch that changes the backlog it runs the doctor
checks. It changes nothing. See [agents.md](agents.md).
