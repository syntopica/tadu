# Changelog

## Unreleased

### Added

- `server.json`, the manifest the [MCP Registry](https://registry.modelcontextprotocol.io) reads, checked
  against the package version and the README before every release. A release publishes it there.

### Changed

- Workspaces, config files and the `--json` output have
  [a spec of their own](https://github.com/syntopica/tadu/blob/main/spec/shared-format.md), which the
  specs of both formats link. They were part of the format 1 spec.

### Fixed

- On Windows, a `backlog` of a workspace repository that starts at the root of the drive, such as
  `/abs`, is refused as it is on other systems. It was taken for a path inside the repository.
- On Windows, a task file that another command moves while the tasks are being listed is left out, as
  on other systems. It was still taken for a file in its old place.

## 1.0.1 (2026-12-27)

### Fixed

- `tadu migrate` makes a year heading of `TODO.md`, such as `## 2024`, the category of its tasks. It
  took the heading for a year of the log: the tasks went to General and the heading was lost, as was a
  `### 2025-05` in `TODO.md`, without a word in the plan.
- `tadu migrate` copies a fenced code block of an item into the task's notes as it is written. A line in
  the block that looks like a field or a log bullet, such as `- Files: a.py`, left it and became a value
  of the task, and several blank lines became one.
- `tadu migrate` keeps the text a section holds before its first item as text. A `Priority: high` there
  replaced the item's own priority, and the text became the blocker of a blocked item.
- `tadu show --history` with a `--since` after its `--until` prints the reason and exits `2`. It ended in
  a traceback.

## 1.0.0 (2026-12-27)

The first stable release: no 1.x release will break the commands, their exit statuses, the `--json`
output, the task and facts formats or the MCP tools. [What stays
stable](https://github.com/syntopica/tadu/blob/main/docs/stability.md) says exactly what that covers,
how something is retired and how long `TODO.md` backlogs are supported.

### Compatibility

- `state` in the output of `list --json`, `show`, `next`, `inbox`, `urgent`, `similar` and `feed` is
  `pending`, `in_progress`, `blocked`, `done` or `cancelled`. It was the marker character of a
  `TODO.md` item, also for tasks.
- The first day an item can start is `defer_until` in every output, and `not_before` is gone from it.
  It is the MCP argument of `add` and `mark` too; a call with `not_before` and the option
  `--not-before` still work.
- `mark --state open` is refused: the name is `pending`.
- `tadu init` starts a task backlog (`.tadu/`, format 2). `--format 1` starts a `TODO.md`, and a
  repository that has one stays on it.
- On Windows, output sent to a file or a program is UTF-8 instead of the system's code page, which made
  `--json` with an accented letter invalid. `PYTHONIOENCODING` still chooses another encoding.
- `tadu fact check` exits `1` when `fact verify` would refuse a source. It always exited `0`.
- `tadu init --format 1` is refused where there is a task backlog, and `tadu fact init` in a place
  `doctor` would report as `K002`.
- A pattern of `person_rules` in `tadu-facts.json` with a repeated group that can match one text in several
  ways, such as `(a|aa)+`, is refused as `K001`, because it can hang, and the collection is not read until
  it is changed. Run `tadu doctor` with the new version once; here `a+` matches the same text.
- An MCP tool called with `json` true answers with the JSON alone as its first text, and with notes and
  errors in a second one. They came joined.

### Added

- `tadu move ID... --to REPOSITORY` moves open tasks to the backlog of another repository. Each gets
  a new id there, and the one here is closed as cancelled with where it went in the new field
  `moved_to`. Relations between the moved tasks are kept; one to a task that stays is refused, or
  left out with `--drop-relations`. With `--workspace`, the link of an adopted source follows its
  task. It is also an MCP tool and, except with `--auth github`, a board action.
- `add` and `set` take a category by its name in a task backlog too: `--category "Launch week"`
  writes the slug declared under that name, else `launch-week`, and says which.
- `tadu board` in a repository shows its backlog, without a `tadu-workspace.toml`. `--workspace` takes
  such a directory too, here and in every other command.
- The MCP tools `fact_list` and `fact_show` take `repository`.
- `doctor` reports a `tadu move` that stopped before closing the task (`W005`) when it is given both
  repositories, or their workspace.

### Changed

- `doctor`, `prime`, `similar` and lists over many repositories are faster. `doctor` no longer
  walks the whole git history on each run: it keeps what it found and reads only new commits.
- Item cache files unused for 14 days are removed.
- `tadu --help` says what tadu is for, the first commands to run and every command in its group;
  `tadu` alone prints it too. A command's own help says what the command does.
- `tadu init --write` prints one line per file and the next command, instead of the whole rule block.
- `doctor` prints an undeclared category or type (`J008`, `J009`) once per backlog, with how many
  tasks have it. `--json` still has one finding per task.
- `J018` says when the task was first started, which is what it measures.
- `next`, `inbox`, `urgent` and `list --min-priority` treat an `untriaged` task as the
  specification says: between high and normal. They put it last, or left it out, before.
- `similar`, and `add`, match more forms of a word: `update` and `updating`, `battery` and
  `batteries`, `process` and `processes`.

### Fixed

- `tadu migrate --write` works on Windows. It ended in a traceback.
- `tadu migrate` and `--recover` refuse a backlog with one task ID in two files. They deleted the open
  copy with its edits.
- `tadu migrate` keeps a `history-index.jsonl` in `todo/` that differs from `TODO_HISTORY_INDEX.jsonl`,
  and a `.todo.migrating/` folder that holds anything else. It replaced the first and deleted the second.
- `tadu migrate` keeps two categories whose names make one slug apart, such as `C#` and `C++`. It
  refuses when git has an unfinished merge of `TODO_LOG.md`, the history index or an archived year,
  and when git ignores only `.tadu/closed/`.
- `tadu migrate` on a backlog in `todo/` with a `TODO.md` beside it shows both steps in its dry run, and
  moves nothing when the second would be refused. An archived year left by a stopped migration is
  reported (`C004`) and brought in.
- The board's "Open in editor" link has forward slashes on Windows, as a URL needs.
- `doctor` and `fmt` accept task files with CRLF line endings, which Git for Windows writes. Each one had
  a `J004` warning.
- Outside a terminal (`tadu mcp`, hooks, pipes) git never asks for a password when a partial clone
  lacks an object: the command reports the failure instead of waiting for an answer. An HTTP
  server that sends nothing for a minute ends the fetch too.
- A tripwire that repeats alternatives that can start alike, such as `(a|aa)+`, is refused (`V021`):
  it could hang `doctor`.
- A tripwire that repeats the same thing twice in a row, such as `a*a*`, is refused too.
- `P001` no longer reports a workflow whose `push` trigger names only release branches, also when
  the trigger is written on one line, quotes its keys or leaves out branches with `!`.
- `V007` sees a fact collection that a merge itself deleted, or whose folder starts with a space.
  `git replace` and the `GIT_*_PATHSPECS` variables no longer change what tadu reads from git.
- Outside a terminal git opens no password window either.
- `next` and `ready` over many repositories no longer hold a task back for a blocker of another
  repository with the same ID.
- `reopen` keeps evidence whose first line is empty, `claim` refuses `assignees` that are not a
  list instead of dropping them, and a change to an archived task leaves it in the archive.
- `list --text` with an invalid pattern exits 2 with a message instead of a traceback.
- `add` shows up to three similar tasks even when less similar ones rank above them.
- `verify`, `refute` and `drop` of a fact, run again after an interruption, finish when the claimed
  fact held empty values.
- Two backlogs of one repository, one reached through a link, no longer share an item cache.
- `doctor` keeps the `V007` findings it already has when git then fails on another deleted fact
  collection.
- The Claude Code plugin declares the version of tadu. It still said 0.1.0.
- No command that saves, closes, reopens or moves a task replaces another file at its destination: it
  refuses, in the dry run too. Before, the file there was lost. An edit made while the command writes is
  kept and reported instead of deleted, for tasks, facts and `TODO.md`.
- A close, reopen, move or fact transition that stopped halfway is finished only when nothing else
  changed in the copy left behind. An edit to it, or evidence added since, was dropped.
- `--match` on a task left in both `open/` and `closed/` follows the rules of `--id`. It skipped them and
  could replace the closed file.
- `tadu move` counts only the files of `open/`, `closed/` and `archive/` as tasks. A backup copy elsewhere
  under `.tadu/` stopped it, or was taken for the task.
- The `fact` commands refuse a fact in a file with the name of another, which they used to write over.
- `set` refuses a JSON array for a list field. It stored the array as one entry and dropped the
  entries the field held.
- `set` takes one link or path at a time for `links` and `files`, as `add` does. It cut one with a comma
  in two.
- A task file with `NaN`, `Infinity` or a number with more digits than tadu can write back is an error
  (`J001`) and no command changes it. `fmt` rounded the number, or wrote a file that is not JSON.
- `check set` and `finding set` refuse `key+=` and `key-=` without a text, which emptied the list. These
  commands and `fact source` refuse a list field that holds something else instead of replacing it.
- `reopen` refuses a task whose `result` or other closing field is not text. It dropped the value.
- `mark --note` takes a note such as `[2]`.
- The commands of a task backlog and of a fact collection refuse a folder that is a symbolic link or has
  one inside, and `doctor` reports it as `J027`. They wrote to what the link pointed to, outside the
  repository or in a backlog that another command had locked.
- `sync` and `init` refuse an instruction file that is, or points to, a file of the backlog, and a
  dangling symlink. They put the rule block in `tadu.json`, or wrote a file elsewhere in the repository.
- Two `fmt` commands no longer wait for each other forever. `fmt` holds the lock of the backlog, then that
  of each fact collection, one at a time.
- `move` refuses an adopted task without the mark its source link expects, and stops when the link was
  changed or removed meanwhile. It moved the task, or put back a link somebody had deleted.
- `migrate` and `migrate --recover` refuse a `.tadu/` that is a symbolic link.
- A board people sign in to does not show a repository whose backlog is, or holds, a symbolic link that
  leads out of its checkout, and reads no `evidence_roots`. Someone who could push to one repository
  could read other files of the server.
- Its answers name a repository where they named a directory of the server. The details of an internal
  failure go to the server's own log. They could reach the person who made the request.
- It makes a proposal only while the repository's name on GitHub still leads to the repository it shows,
  and merges only the commit it made. A name that had changed hands got the proposal, and a commit pushed
  to the branch meanwhile was merged with it.
- It refuses a request from its own address over `http://` when it is served over `https://`.
- A rewritten or moved task, fact or instruction file keeps its permissions, and a new file has those the
  umask gives. A file only its owner could read became readable by everyone.
- Only its owner can read the item cache.
- tadu reads the real history of a repository that uses `git replace`, `migrate --recover` included, and
  the `GIT_*` variables of a hook no longer lead it to another repository.
- An option is taken only by its whole name. `--prio high` worked while no other option began the same
  way, so a new option could break a script.
- `list --json` and the other JSON outputs give the priority `untriaged` of a task. They gave `null`.
  `list --priority`, `--min-priority`, `mark --priority` and a saved view take it too.
- `tadu next` and `tadu ready` leave out an open `direction`, and `claim` refuses it to an agent. A
  command that would make an agent's own `direction` (`J024`) refuses it; it wrote the task and then said
  that doctor would report it.
- A `blocked_by` task in a state tadu does not know holds back the task that waits on it.
- `--not-before` and `--defer-until` given together with different days are refused. The last one won.
- `tadu doctor` over several repositories reports one with tasks in both `.tadu/` and `todo/` as `C009`.
  It used `C007`, which means a newer format.
- On a team board, a fact collection or record file reached through a symbolic link that leads out of the
  checkout is left out. The board showed it.
- The short id a command prints, and the prefix it takes, is unique among open, closed and archived tasks.
  A prefix unique among the open ones could name an archived one to another command.
- `tadu init` refuses a backlog written by a newer tadu whatever `--format` says, and holds the lock of
  the other commands that write.
- A file or folder the system refuses to read or write ends a command with one line and exit `2`, instead
  of a traceback.
- The agent hooks recognize a tadu command that has `--config` or `--no-config` before its name.
- `tadu show --field not_before` finds the changes of a task's `defer_until`.
- `tadu show` with a `--since` later than its `--until` exits `2`, as `changes` does. It printed no changes.
- The documentation said that git reports two agents claiming one task on two branches as a conflict. That
  is not guaranteed, and it says so now.
- `tadu changes` places a commit by the day its author wrote it, as `show --history` does. A commit
  whose committer date is days before its author date could be left out of the period.
- `tadu changes` reports a task added and closed in the same commit as `closed`. It said `created`, so
  finished work was missing from the list of finished work.
- `show --history` follows a task into `.tadu/archive/` and back whatever its notes say, tells of a
  file brought back and not committed yet, and reads subjects with control characters and
  repositories that log in another encoding. Each of these lost or garbled events.
- A `TODO.md` that starts with a byte order mark lost its first item in every command, `migrate`
  included, which then removed the file. The item is read now.
- `tadu move` refuses while an open task of the source cannot be read, naming the file, as that task
  may wait on one that leaves. It moved without a word.
- A file named with `--config` is read and checked by every command. A missing or invalid one was
  ignored by the commands that take no option from it.
- A category given by its name is found even when the name could be a slug itself: with
  `"ops": "Support"` declared, `support` is written as `ops`. It was stored as `support`, undeclared.
- A command that changes a task and is given `shop:t-8c41d2e7` says to give the id alone with
  `--repository`. It said the id was too short.
- `tadu doctor` given one directory twice checks it once.
- The MCP tools say in their description which arguments exclude each other, such as `id` and `match`
  of `close`. A model learned it from the refusal.
- `tadu assessment add --answer -` reads UTF-8 on Windows too, whatever the system's code page.
- After a file is moved into place its directory is flushed as well, so a power failure does not undo
  the move after the old copy is gone. On Windows, an empty `.tadu/` no longer stops `migrate`.

## 0.3.0 (2026-12-26)

### Compatibility

- The task backlog is in `.tadu/` instead of `todo/`, and its history index is
  `.tadu/history-index.jsonl`. A backlog in `todo/` still works, with a `C008` warning until
  `tadu migrate --write` moves it. tadu 0.2.0 and older see no tasks in `.tadu/`: upgrade tadu on
  every machine, and change the paths `todo/` in hooks, CI jobs and formatter excludes, before
  moving a backlog. See
  [Moving a backlog out of `todo/`](docs/commands.md#moving-a-backlog-out-of-todo).
- Tasks in both folders stop every other command until `tadu migrate --write` brings them together.
- The rule block is v7. Repositories synced with an older one get an `R004`
  warning until `tadu sync . --write` updates them.
- `[providers]` in the default config file breaks tadu 0.2.0 and older for the commands that read
  config files (`list`, `show`, `next`, `ready`, `inbox`, `urgent`, `prime`, `similar`, `feed`,
  `doctor`, `init`, `sync`, `board`, `mcp`): they exit 2 on the unknown table unless run with
  `--no-config`. Upgrade tadu on every machine that reads that file before adding it.

### Added

- `tadu adopt PROVIDER:ID`, `tadu settle` and `tadu release`: link a task to the item it came
  from, such as an email, and complete that item through a provider program once its tasks are
  done, or give the link up. `tadu inbox` counts the sources waiting on a person. See
  [Sources](docs/workspace-and-board.md#sources).
- `tadu reopen ID --reason TEXT` brings a done or cancelled task back to pending and keeps what it
  was closed with in its notes (format 2; also an MCP tool).
- `tadu close --decided ANSWER` closes a decision as done with the answer as its result (format 2).
  `close --resolution` on a decision now says that it records it as dropped.
- `[providers]` in the config file names the provider programs and the workspaces where `settle`
  may complete their items.
- In a task backlog, `add`, `set`, `mark`, `claim`, `close`, `reopen` and `adopt` say on standard
  error which `doctor` findings the change causes, such as an undeclared category or a claimed
  `later` task. Findings the task had before are not repeated, and the exit status is as before.
- `doctor` warns when a push that changes only `.tadu/` starts a GitHub Actions workflow (P001) or
  can deploy a linked Vercel project (P002). [docs/doctor.md](docs/doctor.md#enforce-it) has the
  setting for each, and for Cloudflare, which `doctor` cannot see.
- `tadu list --parent ID` lists the children of a task (also `parent` in the MCP `list` tool).
- The labels `direction` (a goal a person declares) and `auto-ready` (a task an agent moved to
  ready under one) have a documented meaning, and `doctor` checks open tasks that carry them. J024
  is an error, so a backlog with an open direction made by an agent now fails: take the label off
  with `tadu set ID labels-=direction --write`. J025 and J026 are warnings.

- `tadu fact`: verified facts in a collection (`tadu-facts.json` and one JSON file per fact, inside
  a git checkout). A fact carries machine-checkable evidence (file hash and quote, statute,
  ruling, url, message, attestation), is verified by a person and sealed, and is corrected only by
  a new fact that supersedes it. A wrong source of a claimed fact is replaced with
  `fact source ... --replace INDEX`. `fact list`, `show` and `cite` read; `doctor` adds the K, V and D
  findings (seals checked against git history, stale facts, citations of facts that are no longer
  current, tripwire sentences); `prime` and the MCP server (`fact_list`, `fact_show`) read
  collections. A repository without a collection behaves exactly as before. See
  [facts-format.md](spec/facts-format.md) and its JSON schemas.
- A fact collection's `scan` and `scan_exclude` accept `<root>:<glob>`, which reads documents under
  a declared evidence root, so `doctor` and `fact show` check reports kept outside the checkout
  or ignored by git.
- `tadu finding` and `tadu check`: two more records in a fact collection. A finding is a conclusion
  and the facts and checks it rests on; `doctor` asks for its review when one of them is superseded,
  retracted, refuted, dropped, edited or goes stale (N001 to N004), and `finding review` shows what
  changed. A check is a question, how to repeat it and what came out, "not there" included; tadu
  never runs what it says.
- `persons` and `person_rules` in `tadu-facts.json` say whom facts are about without touching a fact
  file. `fact list`, `finding list` and `check list` take `--person`; K004 names the facts no rule
  matches. An older tadu rejects a manifest with these keys (K001) and skips the collection, so
  upgrade every machine first.
- `tadu assessment`: what each model thinks of a fact, finding or check, one file per opinion in
  `assessments/`. `brief` prints a self-contained text to judge a record without seeing what others
  said, `add` records the filled form, `settle` closes or reopens an objection, and `list` shows what
  needs another look, worst first. A doubt or disagreement stays until someone settles it, also after
  an edit; only a person settles one about a verified fact. An assessment never verifies a fact.
  `doctor` adds A001, and the fingerprint has test vectors in `spec/assessment-seen-vectors.json`.
  Collections without assessments read and print as before. `--group` can be repeated, and `show`
  takes an assessment's id as well as the record's. A brief also names the other records on the same
  subject or topic, so a judge can ask for one that may contradict what it reads.
- [docs/records.md](docs/records.md): which record to use when, one example with a task, a fact, a
  check, a finding and an assessment, and the life of an assessment.

### Fixed

- In the board's New item form, a category typed before another repository is chosen shows in that
  repository's field, instead of being sent unseen.
- A board whose first load failed and then worked with Reload also notices that the session ended.
- On the board, two items with the same ID in two repositories are told apart: a click, a drag,
  a key or the detail acts on the card it was used on.
- On the board, a change refused after its dialog was dismissed with Esc says so in a notice.
- On the board view, a redraw (a reload, a click on a card) leaves every column scrolled where it
  was.
- In the board's search box, `is:mine` stays as text when nobody is `me`.
- On a board with `--auth github`, `next`, `inbox` and `urgent` answer for the signed-in person,
  or for nobody in particular, and never for the operator's `me`.
- A team board opens no issue when the checkout differs from GitHub (409, as for a pull request),
  so an issue never shows lines that were not pushed.
- A team board that gets no answer from GitHub to a commit or a merge looks whether it was made,
  and otherwise says that it may have been, instead of proposing the change again.
- `tadu close --title` keeps the item's own category and replaces the whole title, not only its first
  line.
- `tadu close --date` with an older day puts a new year or month after the newer ones in a log that
  is newest first.
- Finishing a close that stopped adds the text the item gained whole, with its blank lines and
  fences.
- `tadu adopt` and `tadu release` sign the commit of a link when `commit.gpgSign` is set, and publish
  it when the push prints more than 1 MiB.
- `tadu doctor` reports a checkout git refuses to read (`E002`), such as one owned by another user in
  a CI container. Its facts went unchecked with exit status 0.
- `tadu doctor` reports a task file outside `open/`, `closed/` and `archive/` (`J006`), a task folder
  it cannot list (`E001`), and a lost `todo/tadu.json` in a repository with facts (`C001`). It also
  checks the other repositories when one is in a newer format (`C007`), takes a closed item inside a
  code fence of `TODO.md` for text, and prints every finding on one line, whatever a key holds.
- `tadu list` and the other reading commands say that a task folder cannot be read instead of leaving
  its tasks out.
- `tadu show --history` follows a task reopened from the archive, a multi-line item of a file with
  CRLF line ends, and a `TODO.md` with a textconv diff driver.
- `tadu changes` gives every change for a first day before 1970, and the same answer with git's
  `diff.relative` on.
- tadu reads the repository of the folder it is given when `GIT_DIR` and the like point elsewhere, as
  in a git hook.
- Closing a task adds to the evidence it holds. It replaced it without a message.
- `tadu close` no longer takes a `TODO.md` item for one already logged because both have the same
  `ID:`. The second item was removed and logged nowhere; now it is refused with both named.
- `tadu close` refuses to put an entry into a code fence `TODO_LOG.md` leaves open, where no command
  would read it.
- `tadu set KEY+=`, `close` and `reopen` refuse a list field that holds something else, such as
  text, instead of dropping it.
- `tadu migrate` keeps a `TODO.md` or `TODO_LOG.md` edited while it ran, and exits 2. It removed the
  file with the edit. It also keeps the leading dot of the paths in `Files:`, and names a task file
  it cannot read when it completes a migration.
- Commands that change a file that is a symbolic link change the file it leads to. They replaced
  the link with a copy.
- `add`, `mark` and `close` name a `TODO_LOG.md` that is not UTF-8 instead of stopping with a
  traceback.
- In a `TODO.md` backlog, `close --id`, `mark --id` and `claim` find the item once they hold the
  lock. Two agents closing at the same moment could close, mark or claim another item than the one
  named.
- `tadu mark` takes the lock of a task backlog, as every other change does. Marks made at the same
  moment could lose one another's change without a message.
- `tadu prime` and the Codex prompt briefing give a task backlog without tasks its own workflow,
  not the commands of a `TODO.md` one.
- `tadu similar` finds titles written in any script with spaces between words, and with or without
  their accents. It read the letters a to z only.
- `tadu sync` refuses an instruction file that ends inside an open code fence, exit 2. It wrote the
  rule block into the code, where tadu does not see it, and `doctor` then reported it as malformed.
- `doctor` no longer reports a history index record that holds a line separator such as U+2028.
- `tadu migrate` dropped the heading of a section whose items name another category; each such task
  now keeps it in its notes.
- `doctor`, `check set`, `finding set` and `finding review` no longer stop with a traceback on a
  record whose `record` or `subject` holds something else; `doctor` reports it.
- A task file that holds another task's id, as a copy made by hand does, is no longer changed:
  `set`, `mark`, `claim`, `close` and `reopen` wrote over the file of that other task and lost it.
- `close`, `claim` and `reopen` no longer stop with a traceback on a task file without `id`,
  `state` or `closed`.
- `tadu migrate` no longer makes a file name of an `ID:` that is not a task id: `ID: a/b` stopped it
  halfway and `ID: ../../../x` could write outside the repository. The line stays in the notes.
- Commands print a character the output's encoding cannot hold as `\u65e5` instead of stopping, and
  `tadu mcp` answers in ASCII JSON whatever that encoding is.
- `tadu mcp` answers a `tools/call` whose name is not text with an error instead of ending.
- A submodule under `source-links/` no longer stops `tadu settle`.
- A task id, slug, actor or link that ends in a newline, and `evidence`, `notes` or `done_when`
  with only blank lines, are now J003 errors; the JSON schema says the same. Before, `doctor`
  passed them, and the writer then dropped the blank list.
- `tadu close` refuses a blank `--evidence`, `--resolution`, `--result`, `--duplicate-of` or
  `--superseded-by` in format 2, as it did in format 1.
- `tadu set` and `tadu close` refuse a relation to the task itself and a `blocked_by` that closes a
  cycle, which `doctor` would then report as J020 and J013.
- A rewrite (`fmt`, `set`, `claim`, `close`) keeps an `x-` or unknown key whose value is empty, and
  writes unknown keys sorted by name, so the same task always gives the same bytes. `doctor` asks for
  `tadu fmt` (J004) once where a file holds unknown keys in another order. `tadu set ID x-key=` still
  removes the key.
- Every command prints a control character of a stored record as visible text (`\u001b`), so a title,
  or an answer pasted from a model, cannot send a sequence to the terminal.
- `doctor` checks the documents and quotes of claimed facts too, as warnings (V008, V009, V010, V019,
  V020). Before, only `fact check ID` said that a claimed fact quotes what its document does not say.
- `tadu claim`, `set`, `close` and `mark` say which task file is not readable JSON and exit 2, where
  they printed a traceback.
- `tadu board` lets 128 connections wait instead of 5, so its page no longer loads slowly or stops
  halfway on a busy machine.
- `tadu fmt --write` could overwrite a fact, finding or check saved while it ran: it read each file
  twice and compared the second text. It now compares the text it parsed, and holds the collection's
  lock. `finding set`, `finding review` and `check set` had the same double read.
- `tadu show` finds an item closed before the `--done-days` window, where it said there was no such
  item unless `--history` was given.
- `tadu doctor` reports a `todo/` folder that holds task files but no `tadu.json` (C001) and checks
  those files. Before, it checked the folder as a `TODO.md` backlog, so C001 never showed.
- `tadu archive` exits 2 for a policy `doctor` rejects, where `keep_closed: -1` moved every closed
  task, and leaves invalid task files out of its count, as C006 does.
- `tadu claim --force` takes over a task in progress and nothing else. A blocked task whose blocker
  contains the words "in progress by" could be claimed with it.
- A `*`, `?` or `[` in a task key given to `set`, `claim` or `close` is an ordinary character, not a
  pattern that can match another task.
- The MCP instructions and docs/agents.md tell an agent to add a decision to the `blocked_by` of the
  task it holds up, as the rule block and `prime` do, so that closing the decision reports the task.
- `tadu set ID "related-=<id>"` removes the id of a task that no longer exists, which `doctor` reports
  as J012 and which no command could take out.
- `tadu add` on a path that is not a directory says so, whatever its options. Before, an option only a
  task backlog takes was refused as if the missing path held a `TODO.md`.
- `tadu set` with nothing to change says `nothing to change` and leaves the file alone.
- `doctor` no longer asks to block a task on a `blocked_by` task that does not exist (J015 beside
  J012), and J006 for a year with mixed folders names the missing archive policy when there is none.
- `tadu archive` no longer replaces another copy of the task it moves: a task with files in several
  folders (J007) stays where it is and is named.
- A task file or `tadu.json` that gives a key twice, as a merge that keeps both sides of a conflict
  can, is refused (J001, C002). Before, the next `set`, `close` or `fmt` dropped the first value.
- A window of days longer than the calendar, such as `--done-days 999999` or an archive policy of
  `after_days` 999999, reaches to its end instead of stopping the command with a traceback.
- One broken link in a task folder, or a file another tadu process moves at that moment, no longer
  stops every command that reads the backlog; doctor reports the link (J001).
- A text that is not valid Unicode is refused (exit 2), and a task file with one is J001, instead of
  a traceback.
- `adopt`, `settle` and `release` work in a partial clone with git 2.43 (Ubuntu 24.04), which ends
  at a file it may not fetch instead of reporting it missing. They failed with "git cat-file gave
  an unreadable answer".
- In a partial clone, `adopt`, `settle` and `release` no longer let git fetch missing files without a
  time limit or ask for a password, and a file git cannot get is an error, not an absent file.
- `tadu changes` names a folder that does not exist and goes on, instead of stopping with a traceback.
- A `todo/tadu.json` with a newer version written as `"3"` or `3.0` is refused as a newer format too.
- `doctor` reports a `tadu.json` it cannot read, or one without categories, once, not again as an
  undeclared category, type or milestone of every task (J008, J009, J019, C003).
- The JSON Schemas refuse the same line breaks in one-line values as tadu does (U+2028 and the like),
  and tadu refuses one at the end of a value too.
- A file with JSON nested very deeply no longer stops every command with a traceback: JSON nested
  deeper than 200 levels is treated as text that is not JSON (`doctor`: J001, C002, H001, V001).

### Changed

- `next`, `inbox`, `urgent`, `prime` and the messages of `set`, `mark`, `claim`, `close` and `reopen`
  print the shortest unique prefix of a task id (10 characters or more), as `list` and
  `ready` already did; every command takes it back. `--json` and file paths keep the full id.
- Refusals and findings name the next step: `claim`, `set`, `mark` and `close` on a closed task give the
  `tadu reopen` command, the report of `close` gives the `tadu set` command that unblocks a task,
  `set` in a `TODO.md` repository names `tadu mark`, and a bad `$TADU_ACTOR` is named. Counts agree
  with their noun (`1 file`, not `1 file(s)`). Scripts that match the old wording need a look.
- `tadu mark --state` takes `pending`, the word the task files use; `open` stays as its older name.
- `tadu mark --kind` and `--check-on` also work on a task backlog, which refused them.
- `tadu close` refuses `--result` with `--resolution`, `--duplicate-of` or `--superseded-by` in
  format 2, where it dropped the text without a word: a cancelled task has no result.
- `tadu next` (and `prime` and `inbox`, which count its tasks) leaves out a task with an open
  `blocked_by` task and the children of a deferred parent, as `ready` does. `tadu ready` leaves out
  `waiting` and `later` items, and in a `TODO.md` backlog items whose `Not before:` day is ahead.
- The line `tadu next` prints on standard error counts `later` and `waiting` items whose day has not
  come as `kept for later` and `waiting with no follow-up due`, so `to check` and `to chase` agree
  with `inbox`, and it names `tadu list --open` when the inbox is empty. Standard output and
  `--json` keep their form.
- `tadu fact list --dir DIR` lists only the collection in `DIR` when `DIR` is one. Before, `--dir`
  only located the checkout and every collection was listed; pass any other directory of the
  checkout, such as its root, to list them all.
- The rule block tells agents to keep formatters and linters off the backlog
  files, listing them in `.prettierignore` and in hook and lint excludes, and
  that a commit changing only the backlog needs `tadu doctor .` and no other
  check.

### Docs

[Checking a backlog](docs/doctor.md#enforce-it) has a pre-commit snippet that runs only
`tadu doctor .` on a commit that changes nothing but the backlog, and a GitHub Actions
pattern that does the same for a push or pull request, with a job-level `if` so required
checks still report. tadu's own CI uses it.

## 0.2.0 (2026-11-22)

### Compatibility

Existing backlogs read as before: `list`, `show`, `feed` and `doctor` print the
same text and findings for files without the new fields, and every JSON object
keeps its keys and values, with `kind`, `check_on` and `not_before` added
(`null` when absent).

`tadu board` without `--auth github` behaves as before, messages included.
Workspace files keep loading; `github_id` and `github` are new optional keys.

- The rule block is v5. Repositories synced with an older one get an `R004`
  warning until `tadu sync . --write` updates them.
- Repositories given as paths whose directories share a name are named by their
  full path in `list`, `next`, `inbox`, `urgent`, `show` and `feed`, and in the
  derived `k-` keys of their items, so two checkouts named `api` stay apart. A
  directory given twice is read once.

### Dependencies

tadu now installs a few libraries with it, where a vetted library does the job
better than tadu's own code did; each was measured against what it replaces:
`cryptography`, `requests`, `requests-oauthlib`, `oauthlib`, Werkzeug and `limits`
for the board's GitHub sign-in, `filelock` to lock a backlog on Windows (it ran
unlocked there), and `platformdirs` for each system's cache directory (the item
cache moves to `~/Library/Caches/tadu` on macOS and `%LOCALAPPDATA%\tadu\Cache`
on Windows; Linux keeps `~/.cache/tadu`). Commands import only what they run.
The six sign-in libraries come only with the `github` extra (`tadu[github]`), so
a plain install brings two; `tadu board --auth github` without them says which one
is missing and stops. Each release attaches `tadu-requirements.txt` and
`tadu-github-requirements.txt` to its GitHub release, pinning tadu and every
dependency by hash for `pip install --require-hashes` (see the README).

### Added

- A workspace repository may set `branch`: the team board's pull requests, merges and commits
  for it target that branch instead of the GitHub default branch (docs/team-board.md,
  "Several branches").
- `tadu sync --agent gemini|copilot|cursor` writes the rule block into `GEMINI.md`,
  `.github/copilot-instructions.md` or `.cursor/rules/tadu.mdc` (with front matter that makes the
  rule always apply), creating missing folders. `docs/agents.md` lists which agent reads which file.
- `tadu close --superseded-by ID` cancels a task as replaced by another in one step, as
  `--duplicate-of` does for a repeat; `show` lists it under `replaces` on the task that took over,
  and the tasks that waited on it are told to block on the replacement instead.
- `tadu prime` prints a short briefing an agent reads when it starts: how many items are open,
  the first tasks `next` gives, how many wait on a person or are urgent, and the commands of
  the workflow for the backlog's format. It is also an MCP tool.
- `proposals = "pr" | "merge" | "direct"` on a `[[repository]]` of a team board's workspace:
  a change by someone who may push is merged at once (`merge`) or committed to the default branch
  (`direct`) instead of waiting as a pull request (`pr`, the default). A refused merge or commit
  falls back to a pull request; someone who may not push still gets an issue.
- A team board (`--auth github --allow write`) no longer writes the server's checkout: a
  change becomes a branch and a pull request, or an issue for someone who cannot push, opened
  with the person's own GitHub token; a checkout that differs from the default branch answers
  409. The GitHub App needs Contents, Pull requests and Issues write. Guide:
  `docs/team-board.md`.
- `doctor` (J017) finds more kinds of secret: GitLab, npm, PyPI, SendGrid,
  Shopify, Square, Twilio and Mailchimp tokens, Azure storage keys, passwords in
  URLs, and credentials whose name has a prefix (`aws_secret_access_key = ...`).
- `tadu board --auth github`: people sign in with GitHub and see only the items
  of the workspace repositories they can read on GitHub; repositories they
  cannot read are never scanned and leave no trace in the page's data. The
  app's client ID and secret come from `TADU_GITHUB_CLIENT_ID` and
  `TADU_GITHUB_CLIENT_SECRET`, and `--public-url` gives the address people
  open. The sidebar shows the signed-in login and Sign out. Guide:
  `docs/team-board.md`.
- Signing in is rate limited per address: `/auth/login` and `/auth/callback` 10
  times a minute each by default (moving window, the `limits` library), `429`
  with `Retry-After` beyond it. `--sign-in-limit` changes it (`5/minute;50/hour`,
  `off`); `--proxy-hops N` trusts that many proxies for the client's address in
  `X-Forwarded-For`.
- No HTTP request of the board follows a redirect to another host (the client
  secret and tokens stay on GitHub's origin), and credentials in `~/.netrc`
  never replace a person's token.
- Access is checked with each person's own token, mostly from their
  repository list (one request per 100 repositories), with ETags so unchanged
  answers are free `304`s, kept per session for 5 minutes (a "cannot read"
  for an hour), and GitHub is left alone for a minute after a failure.
- Each workspace repository is pinned to its GitHub repository id, learned into
  `tadu-workspace.github-ids.json` beside the workspace file so it survives
  restarts, or given as `github_id`: a rename is followed and warned about, and
  a name taken over by another repository hides it from everyone.
- Sessions last while they are used (14 days of inactivity ends them), GitHub
  App tokens are renewed with their refresh tokens, and sessions survive
  restarts: they are saved in `tadu-workspace.sessions.json`, each sealed with
  Fernet under a key derived (HKDF) from the person's session cookie, which the
  board never stores, so the file signs nobody in.
- The team board can be served on a subdomain, a domain of its own or a
  subfolder of another site: `--public-url https://example.com/tadu` takes a
  path, the proxy may keep or take away the prefix, `/tadu` is sent to
  `/tadu/`, and the cookies keep to the subfolder (`__Secure-` prefix,
  `Path=/tadu/`). The page's links to its scripts, stylesheet and data are
  relative. The guide has Caddy and nginx configurations for all three.
- Config files: options left off the command line come from the workspace's
  `tadu-workspace.local.toml` (for commands run on it), then the user's
  `config.toml` (`~/.config/tadu/config.toml` on Linux, `$TADU_CONFIG`, or
  `--config FILE`), with a `[defaults]` table and one table per command, such
  as `[board] public_url = "https://example.com/tadu"` or `[list] json = true`;
  the command line always wins, and `--no-config` reads neither. Settings only:
  where a command reads, how it prints, how the board serves; item selectors,
  contents and `--write` stay on the command line. Values are checked as the
  flags are. MCP tool calls ignore config files. `--auth token` on the command
  line drops the GitHub settings a file gives the board. A configured
  workspace never replaces the repository a command runs in: inside a
  repository with a backlog, `list`, `next` and the other reading commands
  keep to it.
- A link to a view of the team board (`#view=...`) opened while signed out
  opens that view after signing in with GitHub.
- When a team board session ends, the page empties and the sign-in page
  replaces it, without a stale board on screen or behind Back; signing out in
  one tab does the same in the board's other tabs of that browser.
- An open board page checks every 30 seconds, while visible, that it may
  still show what it shows (`GET api/session`: no backlog read, GitHub not
  asked, the session not kept alive): an ended session or a restarted token
  board clears it, and a board that stops answering clears it until it is
  back, when it reloads.
- `--idle-timeout DURATION` (or `idle_timeout` under `[board]`): how long
  a GitHub session lasts without activity, from `10m` to `365d` (default
  `14d`). Pressing, typing or scrolling on an open page is activity, reported
  at the page's next check; moving the mouse alone is not. The page warns 5
  minutes before the end, with a countdown, Stay signed in and Sign out; a
  shortened timeout ends longer saved sessions at the restart.
- Signing in with GitHub uses PKCE (S256) and GitHub's account picker
  (`prompt=select_account`); the sign-in cookie serves once.
  Signing out, or signing in again over a session, has GitHub revoke the
  session's token. Requests for the cards, the session check and sign-out
  from another origin of the same site (`Sec-Fetch-Site`, `Origin`) are
  refused. Someone who reads no repository of the workspace sees no saved
  view. A remote that is not a well-formed GitHub `owner/name` is no GitHub
  remote. Responses add `Cross-Origin-Opener-Policy` and
  `Cross-Origin-Resource-Policy`, and HSTS behind https; the request log
  escapes control characters, and a client that drops its connection
  leaves no traceback. `--proxy-hops` on a board that listens beyond
  loopback is warned about: a client reaching it directly would choose the
  address its sign-in limit counts.
- The test suite drives the board in a real Chromium through Playwright
  (`playwright install chromium`, or `TADU_TEST_BROWSER`).
- `--no-json` beside every `--json`, to turn off a `json = true` of a config
  file.
- `github_id` on a workspace `[[repository]]`: the GitHub id its remote must
  name on a board that signs in with GitHub.
- `github` on a workspace `[[person]]`: their GitHub login, which makes them
  `me` on a board they sign in to.

- `tadu show KEY --history` prints each change git recorded to a Markdown
  backlog item, newest first, with the fields that changed and the lines added
  or removed, uncommitted changes first; `--json` adds a `history` list. Items
  are followed through `TODO.md` and `TODO_LOG.md` by their text, so closing,
  a title edit or a later `ID:` does not lose them, and merges that combined or
  resolved changes are shown. A task file's history covers `open/`, `closed/`
  and the archive's year and month folders, compares its keys one by one, and
  goes on before `tadu migrate` with the Markdown item the task came from.
- The MCP `show` tool takes `history` (boolean) to add the item's history.
- `tadu changes`: what changed across the backlog in a range of days (the last
  14 by default), for a retro: each item's change in each commit, grouped as
  closed, cancelled, reopened, started, blocked, created, migrated, changed or
  removed, with who made them; `--event`, `--author`, `--field` and `--json`.
  Both formats, and ranges across a migration. The MCP `changes` tool and the
  board's Changes view show the same.
- `show --history` filters: `--field` (such as `state` or `assignee`),
  `--since`, `--until` and `--author`, each implying `--history`; the MCP
  `show` tool takes `field`, `since`, `until` and `author`, and the board's
  History section has the same filters, applied without reading git again.
  History lines in JSON name their `field`.
- The board's item detail has a folded History section with the same entries,
  read from git only when it is opened.
- Closed entries archived under `docs/todo-log/YYYY.md` are read with the log:
  `list --history`, `show` and the other commands find them within their date
  window, under the log's `tadu:log` marker. An archived entry's history runs
  from the archiving commit back through the log.
- `tadu migrate` also converts the log's archived years into closed tasks and
  removes them with `TODO.md` and `TODO_LOG.md`.
- One declaration per command drives the command line, the MCP tools and the
  board: the same arguments under the same names, the same choices and help,
  the same checks, since MCP and the board run the command itself.
- The MCP server offers every command as a tool: `ready`, `similar`, `feed`,
  `doctor`, `set` and `claim` are new, `list` takes all its filters, `show`
  and `similar` take `json`, `add` and `close` their format 2 options. Every
  tool takes `repository`, and a change takes `preview` to see it first.
- Permissions: `tadu mcp --allow` and `tadu board --allow` take `read` (the
  default), `write` (add, mark, close, set, claim) or `admin` (also sync, init,
  archive, fmt, migrate). A workspace repository can be limited with
  `access = "read"` or `"write"`, for every change made through the workspace:
  board, MCP or command line.
- The board can change items when started with `--allow write`: Start, Block,
  Unblock, Done, Cancel and Edit in the item detail, drag and drop of a card
  to another column, and New item, each previewed before it applies. Its data
  calls are `POST /api/op/<name>` with the tool's arguments, checked for the
  token header, the board's own Origin, JSON and size before anything runs.
- The board has Next, Urgent, Ready to start and Doctor views, asked of tadu
  itself; category, type, milestone and overdue filters; a Done in the last
  choice that reloads the window; and a task's category, type, milestone,
  `defer_until` and `started`, with its relations both ways, in the detail.
- The board's scope holds any mix of companies, projects and repositories,
  chosen in one Scope tree with search, counts, ticks (a ticked company holds
  its projects and repositories, later ones included), half-ticked parents and
  Only; the address keeps them (`#place=company:acme&place=repository:shop`).
- The board's filters are rules added from a + Filter menu (F): quick filters
  (Assigned to me, Waiting on me, Overdue, Unassigned, No priority) and the
  properties the items in view have, each value with its count, several values
  per rule, matched as *is any of*, *is not* or *is empty*. Each rule is a chip
  that edits or removes it. The search box turns typed filters
  (`assignee:ana`, `-label:x`, `is:overdue`...) into chips. The Changes view
  and an item's History use the same menu and chips, with a day-range button.
- `--repository KEY` on every command reads only that repository, or names the
  one a change is made to; writing commands take `--workspace` too.
- `mark` and `claim` work on both formats, and `mark`, `claim` and `close` take
  an item's key with `--id` (its ID, a task id prefix, or the `k-` key) on both.
- `similar --json`; `show --history --json` says whether the clone is
  `shallow`.

- Accessibility of the board: the page has one main landmark, the portfolio
  table's cells have their table roles and its list rows are list items, the
  Changes view's headings follow the page's, and the muted text colour meets
  WCAG AA contrast. axe-core finds nothing on any view, the detail, the
  filters, the scope picker or the change dialog.

- Development checks on Node.js (`package.json`, `npm ci`): jscpd looks for copied code in the
  whole repository and finds none; axe-core audits every state of the board page in jsdom
  (`pytest -m node`); and a test keeps every text colour at WCAG AA contrast in both themes.
- Format 2 tasks have `kind` (`task`, `decision`, `waiting`, `later`) and
  `check_on` (a date), the format 1 `Kind:` and `Check on:` fields, so
  `list --kind`, `--check-before`, `next`, `inbox` and `urgent` work the same on
  a task backlog. `tadu add` stores `--kind` and `--check-on`, and `tadu set`
  changes them. The schema and the rule block say so; the rule block records a
  decision with `tadu add --kind decision` in both formats. `next`, `inbox`
  and `urgent` leave a task out until its `defer_until`, as they do for
  `Not before:`. The item cache version is 3.

- `tadu migrate --recover` brings into a backlog an older tadu's migrate
  converted what that migrate lost, read from git: `TODO.md` and `TODO_LOG.md`
  from the commit before the one that deleted them, or `--from REV`. Tasks take
  back their `ID:` (renamed where they are, every relation naming the lost id
  updated), `Kind:`, `Check on:` and `Not before:` lines become keys, the
  dropped text is added to the notes, the log's prose entries become closed
  tasks and the headers go to `tadu.json`. A task deleted or a value changed
  since stays as it is. A recovery is marked pending in `tadu.json`
  (`x-format-1-recovering`) before it writes, and `doctor` warns about it
  (`C005`) until it finishes; a finished one is recorded
  (`x-format-1-recovered`) and never redone, so what it brought and was
  removed afterwards does not come back. `doctor` reports a task with a lost
  ID as `J022` (warning).
- `C006` (warning): closed tasks are due to move under the archive policy;
  `tadu archive --write` moves them. A warning, so a backlog waiting for its
  next archive run does not fail `doctor`.
- `J023` (warning): keys of an open task that contradict each other or its
  state, the checks format 1's `F004` makes: `defer_until` or `check_on` after
  `due`, in progress while `defer_until` is ahead or `kind` is later, and
  `queue` ready on a waiting or later task.
- `doctor` reports what a tadu command stopped halfway leaves behind:
  - `T005` (error): an open item in `TODO.md` whose `ID:` is on a closed
    `TODO_LOG.md` entry. Run the same close again to finish it. A reopened item
    needs a new `ID:`.
  - `L007` (warning): two `TODO_LOG.md` entries with the same `ID:`, as an
    older tadu left when a stopped close was run again.
  - `I001` (warning): a temporary `.<name>.<random>.tmp` file of an
    interrupted write, or the `.todo.migrating/` folder of an interrupted
    `tadu migrate`, in either format.

- The `Kind:` item field: `task`, `decision`, `waiting` or `later`. An item
  without it is unclassified (`kind` null); no kind is guessed from the text.
  `list --kind` (with `unclassified`), the `kind` key of `list --json` and of
  saved views, and list lines that show a kind as `[backlog/decision]`.
- The `Check on:` and `Not before:` date fields, apart from the `Due:`
  deadline: the day to look at an item again, and the day before which it
  cannot start. `list --check-before` and the `check_before` view key.
- `F004` warns about fields that contradict each other or the item's state:
  `Not before:` or `Check on:` after `Due:`, an item in progress whose
  `Not before:` is ahead or whose kind is `later`, and `Queue: ready` on a
  `waiting` or `later` item. `F001` and `F003` cover the new fields.
- `tadu next`, `tadu inbox` and `tadu urgent`: what an agent can do without a
  person, what waits on a person (decisions, checks and follow-ups whose day
  has come, blocked tasks), and what is urgent or due, grouped by who acts.
  Items whose `Not before:` is ahead are left out of all three.
- `tadu add` puts a new item into `TODO.md`, and `tadu mark` sets an open
  item's state (`blocked` with its blocker named, `open`, `in_progress`). Both
  print a diff and write only with `--write`.
- `tadu mcp`, a Model Context Protocol server on standard input and output with
  the tools `next`, `inbox`, `urgent`, `list`, `show`, `add`, `mark` and
  `close`, and instructions that tell an agent when to use them. No new
  dependencies.
- `list --open` and the `open` key of saved views leave out closed items.
- Board: a Kind filter, chip, grouping and detail field; a badge on decision,
  waiting and later items; a "Needs a person" sidebar section (Waiting on me,
  Decisions, Waiting on others, Later) with counts in the current scope.

### Changed

- A command stops, exit 2, on a backlog whose `todo/tadu.json` declares a format newer
  than it reads, and says to upgrade tadu, instead of misreading it or writing format 2 tasks
  into it. The Claude Code hook names the problem but still exits 0. Only the backlog the
  command reads counts: run inside such a checkout, a command that names another path still
  works, and a workspace command or the board reports that repository by key, as one it could
  not read, and serves the others.
- `tadu ready` leaves out the children, at any depth, of a parent task deferred by a
  future `defer_until` or by kind `later`; `--with-deferred-children` lists them anyway.
- `tadu sync` writes a rule block that names only the task backlog (format 2) into a
  repository that has `todo/tadu.json`, so its instruction file no longer teaches
  `TODO.md` and `TODO_LOG.md`. Other repositories get the block for both formats
  as before. Both carry the v5 marker, so no `R004` warning appears.
- Every command starts about twice as fast (~340 ms to ~150 ms): it imports only
  its own code, and `--version` reads the installed version only when asked.
- Big backlogs (measured with 27,500 tasks, `bench/format-study/bench_tadu.py`
  at scale L): `close` prints the few lines it changes instead of most of the
  log (60,644 lines before) and takes 3 s instead of 10; `list`'s default view
  and the board's data, on a Markdown backlog, parse only the log entries of
  the Done window (about 2.5x faster, same output); `add` and `mark` no longer
  check the unchanged log twice (about 2x faster).
- Remotes are read with `urllib.parse`: ssh and https remotes with a user or a
  port, `git://` and `git+ssh://`, and GitLab subgroups now link to their forge.

- `tadu mcp` serves only the reading tools unless started with
  `--allow write`.
- MCP tool arguments are named as the command options, and other common names
  are accepted too: `notes` for `note`, `assignee` for `assignees`, `key` for
  `id` (and `id` for `show`'s `key`), `as` or `person` for `claim`'s `who`, a
  plural such as `fields` or `links` for its list. One text given for a list
  is a list of it.
- `add`, `mark` and `close` refuse an option only the other backlog format
  takes (`--kind` on a task backlog, `--type` on `TODO.md`...) instead of
  dropping it in silence.
- `add` and `mark` take `--assignee` and `--label` as repeatable options that
  also comma-separate, on both formats; `--assignees` and `--labels` are the
  same options. `mark --estimate` must be a whole number.
- `mark` and `close` need `--id` or `--match`.
- `tadu doctor` without arguments checks `.`; `doctor --workspace` also checks
  the files of every repository, and no longer takes paths beside it. `sync`
  defaults to `.` like the others.
- The board's `/api/history` and `/api/changes` are replaced by calls of
  `show` and `changes`; `/api/cards` takes `?done_days=N`.
- `tadu changes` (and the board's Changes view) says, for a changed item, how
  many lines of each field the commit added and removed (`notes: 1 added,
  1 removed`), so an edit of notes no longer shows as a change of nothing.
- The board draws a task's words under their titles (blocker, notes, done
  when, result, evidence, links, files...) instead of its raw JSON, which
  stays folded under Task file.
- The board's History section offers fields changed after the item was
  created (not every field the creation set) and marks uncommitted changes;
  a field reads `done when`, not `done_when`.
- `tadu --help` lists the commands as reading, writing, setting up, then
  serving.
- The board's three scope pickers (company, project, repository) and the
  Scope & filters popover are replaced by the Scope tree, the Filter menu and a
  Display popover (grouping, order, the done window, empty columns and
  cancelled items). Saved views, starred and recent scopes and links from
  before keep working: one place becomes a scope of one, and a saved filter
  its rules (an organization or role saved alone is dropped).
- `tadu add` on a `TODO.md` backlog took the options of a task backlog and
  dropped them without a word. It now writes those format 1 has a spelling for
  (`--label` and `--assignee` join `Labels:` and `Assignees:`, `--defer-until`
  is `Not before:`, `--done-when` a `Done when:` paragraph, `--blocked-by` a
  `Depends on:` paragraph of whole task ids) and refuses the others with exit
  2: `--type`, `--milestone`, `--parent`, `--discovered-from`, `--created-by`,
  `--related` and `--link`. A script or agent that passed them to a format 1
  repository gets an error where it used to get an item without them.
- `J007` on a task in both `open/` and `closed/`, and any command given its id,
  say that a close stopped halfway and that running it again finishes it.
- `C004` also reports a `TODO_LOG.md` left next to a task backlog.
- `T001` beside a `todo/` folder without `tadu.json` says to run
  `tadu init --format 2 --write` again.

- Board: "Waiting on me" shows what `tadu inbox` lists for `me` (decisions,
  due follow-ups and checks, blocked tasks assigned to me) instead of only
  blocked items assigned to me.
- Board: the priority and kind badges are left out where the list already
  names them, when grouped by that attribute or filtered to one value of it.

### Documentation

- The README is now an overview: what tadu is, install, a quick start, how the
  files work, the commands at a glance, short guides and how to develop tadu.
  The full reference moved to `docs/`: `commands.md` (every command and
  option), `doctor.md` (checks, pre-commit and CI, finding codes), `agents.md`
  (rule block, MCP, Claude Code hook, skills) and `workspace-and-board.md`.
- The docs name `--root` of `set` and `claim`, and `file` as a `list --sort`
  order.

### Fixed

- A change the board or an MCP call made to a `TODO.md` backlog that `tadu doctor` then found
  errors in (exit 1, after writing) was shown as refused, and as a tool error: trying again
  made it twice. It is now done, with doctor's report; doctor's own exit 1 is no tool error
  either.
- A word after `--` that starts with `-` (`tadu set -- ID -x=1`, or a tool call's value) was
  refused as an unknown option.
- The board's Changes view read one day fewer than `tadu changes` for the same "last 14 days";
  its day ranges now count as the command and `--done-days` do.
- A Unicode digit such as `²` in a `Content-Length`, a `done_days`, an `Estimate:` or
  `estimate=` value, or an archive folder's name stopped the command (or the board's request)
  with a traceback; it now reads as no number.
- A command that failed unexpectedly under `tadu mcp` or the board stopped the server; the
  call now exits 70 with the traceback as its errors.
- The board's Edit dialog dropped a field emptied by hand without a word (`tadu mark` cannot
  remove a field): it now says so and changes nothing.
- In the board's Filter menu and scope tree, Tab closed the popup; it now reaches the ways of
  matching, Remove filter and Clear, and the popup closes when the focus leaves it.
- The board offered New item and drag and drop for a workspace repository with no checkout on
  this machine.
- A typed filter named after a JavaScript object property (`constructor:x`, `is:toString`)
  broke the search box.
- The board's calls failed in a browser with `403`: with `Referrer-Policy: no-referrer` a
  browser sends `Origin: null`, and some send no `Origin` at all on a call to the page's own
  server. The board now sends `Referrer-Policy: same-origin` and checks `Origin` and
  `Sec-Fetch-Site` when they are given. A Chromium test drives the page to catch such breaks.
- The board's layout: New item sits in the page head, so the toolbar fits on one line and
  the phone page no longer scrolls sideways; five columns fit a 1440 px screen; the change
  dialog dims the page behind it, gives whole lines to notes and evidence, shows only the
  fields of the chosen repository's format and no command-line hints; a task's detail leaves
  out Kind, Check on and Not before; the views drawn from a call list their rows like the
  other lists; the filters popover scrolls; summary chips never clip their count. Five board
  columns and the toolbar fit on one line from 1280 px; below 1100 px the summary chips wrap
  instead of scrolling out of sight.
- A row of the board's Changes view could be opened only with the mouse; its title is now a
  button.
- Board cards and list rows name a task by its id (`t-55161023`) instead of a file path cut
  off mid-id, so its due date stays in view; a phone card keeps its facts on one line and has
  room for a two-line title, which overlapped them.
- Commands take options between their positionals: `tadu show KEY --history ROOT` reads ROOT
  instead of refusing it.
- `tadu mark` on a task backlog failed with "TODO.md: missing"; it now changes
  the task.
- `tadu migrate` kept a field line followed directly by `- Result:` or
  `- Evidence:` bullets, as `tadu close` writes an entry whose last line is a
  field, as a note: a closed item's `ID:` was lost and its task got a new id.
- `tadu add` on a task backlog accepted `--kind`, `--check-on`,
  `--not-before`, `--assignees`, `--labels` and `--no-id` and dropped them
  without a word. The first two are stored, `--not-before` is `defer_until`,
  the comma lists join `--assignee` and `--label`, and `--no-id` is refused.
- A `tadu close` stopped between its two writes (Ctrl-C, a killed process, a
  crash) left the item open and closed at once: in `TODO.md` and `TODO_LOG.md`,
  or in `todo/open/` and `todo/closed/`. `doctor` said nothing about the first,
  `next` offered the finished work again, running the close again logged the
  item twice (or, for a task found by `--match`, replaced its recorded closing
  date and evidence), and `--id`, `set` and `claim` refused the task as
  "ambiguous". Running the same close again now finishes it: the record already
  written stays, gains only the evidence (and a first result) it lacks, and
  nothing is logged twice. A close that asks for another state, result,
  resolution or duplicate than the record holds is refused and names what is
  recorded; so is an open task file edited since.
- A `tadu migrate` stopped after writing `todo/` left `TODO.md` or
  `TODO_LOG.md` behind and then refused to run again. Run on a task backlog
  with either file still beside it, however it came there (a migration
  stopped by this tadu or an older one, files edited or added since, a file
  written by hand), it now completes the migration and removes them: each
  item becomes its task or merges into it, never replacing a value the task
  has; what the task lacks is added to its notes under a line saying where it
  came from. Loose text of `TODO.md` and task files of a newer format keep the
  files in place.
- `tadu migrate` refuses a backlog with an item a stopped close left both open
  and closed, which it would have turned into two tasks.
- `tadu migrate` kept the `ID:` of an item only when the field was a paragraph
  of its own. An entry `tadu close` wrote has its `- Result:` or `- Evidence:`
  right below the `ID:`, so every closed task got a new id, its old `ID:` line
  landed in the notes, and a `Depends on:` naming it pointed at nothing (`J012`).
  A field line now counts wherever it starts a paragraph, as doctor and list
  read it. `tadu migrate --recover` repairs a backlog already migrated
  (see Added).
- `tadu migrate` dropped fields without a word: `Queue:` and `Estimate:` values
  it could not parse disappeared, a repeated field kept its last value (the
  spec and doctor take the first), and `Not before:`, `Kind:` and `Check on:`
  were not read as fields at all. `Not before:` is now `defer_until` and
  `Kind:` and `Check on:` the new `kind` and `check_on` keys (see Added);
  a value no key can hold stays in the notes as its own line.
- `tadu migrate` dropped text outside the items without a word: a line after
  an item, a `###` subsection, a section without items, the prose entries of an
  old log, the header of each file, and the words of a `Depends on:` besides
  its task ids. It now drops nothing. Loose text in `TODO.md` makes it refuse,
  listing each line, until it is moved into an item. Each loose block of
  `TODO_LOG.md` becomes a closed task holding the block in its notes, with a
  line saying what the log did not record (state, evidence, the exact day).
  The headers are kept in `todo/tadu.json` as `x-format-1-header`, and a
  `Depends on:` that says more than its ids stays in the notes too.
- `tadu migrate` gave a log entry without a date the migration day as its
  closing day silently; its notes now say so.
- Temporary files a write was killed before renaming are removed by the next
  tadu write to the same folder once they are a minute old, in the repository
  and in the item cache.

- `tadu sync --write` no longer overwrites an instruction file edited after it
  was read; it exits `2` and keeps the edit. A failed write is reported instead
  of raising a traceback.
- The "changed since read" message names the files and no longer says
  "closing" for every command.
- `tadu migrate` keeps the prose between a `##` heading and its first item: the
  first item of the section carries it in its notes instead of dropping it.
