# Checking a backlog: `tadu doctor`

`tadu doctor` checks one or more repositories against their format and never writes. Run it by
hand, on every commit, in CI, or after every agent edit.

- [Run it](#run-it)
- [Adopt the log check](#adopt-the-log-check)
- [Half-done writes](#half-done-writes)
- [Enforce it](#enforce-it)
- [Finding codes](#finding-codes)

## Run it

```bash
tadu doctor .
```

```text
TODO_LOG.md:0: warning L004 no <!-- tadu:log v1 since YYYY-MM-DD --> marker; entries are checked as warnings
TODO_LOG.md:3: warning L002 entry has no Evidence: line
AGENTS.md:0: error R003 no TODO maintenance rule
```

Each finding is one line, `path:line: severity CODE message`; line `0` means the whole file. A line
end inside a name or a value prints as `\u000a`. A
clean repository prints nothing.

- Exit status `0` when there are no errors (warnings alone still exit `0`), `1` when at least one
  error is reported.
- `--json` prints one JSON object per finding.
- As text, a category or type that `tadu.json` does not declare (`J008`, `J009`) prints once per
  backlog, naming one task and how many have it: `category 'ui' is not declared in tadu.json
  (12 tasks, 3 open)`.
- A file that cannot be read as UTF-8 produces an `E001` finding (`J001` for a task file), and the
  other checks and repositories still run.
- Without paths it checks `.`. `--workspace DIR` checks the files of every repository of a
  [workspace](workspace-and-board.md) checked out on this machine, then the workspace's items as
  a whole (the `W` codes); `--repository KEY` only that repository's files. Giving paths and
  `--workspace` together exits `2`.
- `doctor` also finds what a tadu command stopped halfway (see [Half-done writes](#half-done-writes)).
- On a task backlog (format 2) `doctor` runs the `C` and `J` checks, with the history index,
  rule block and push (`P`) checks; the format 1 `T` and `L` checks do not apply.

## Adopt the log check

Closed entries in `TODO_LOG.md` need an `Evidence:` (for `[x]`) or `Resolution:` (for `[-]`) line
with content. Without a marker the check is only a warning, so that old history does not fail. A
repository adopting the format inserts this line once, after the log header, with the adoption
date:

```text
<!-- tadu:log v1 since 2026-10-12 -->
```

Entries dated on or after that day then need proof and a missing line is an error; older entries
are legacy and are not checked. `tadu init --format 1` writes the marker with the day it runs.

## Half-done writes

`doctor` finds what a tadu command stopped halfway (by Ctrl-C, a killed process or a crash)
leaves behind. Each file is replaced by renaming a complete temporary copy over it, so no file is
ever half written, but a command that writes two files can stop between them:

- a close in `TODO.md` and `TODO_LOG.md` (`T005`);
- a close, a reopen or a move of a task, in `open/` and `closed/` (`J007`);
- a move of a task still open in one repository, with its copy in another (`W005`, when `doctor` is
  given both, or their workspace);
- a migration that left `TODO.md`, `TODO_LOG.md` or an archived year beside `.tadu/` (`C004`);
- a `tadu migrate --recover` that did not finish (`C005`);
- an `archive` that left tasks due to move (`C006`);
- a move out of `todo/` that left part of the backlog there (`C008`).

Running the same command again finishes each of them (see [`close`](commands.md#close),
[`migrate`](commands.md#migrate) and [`archive`](commands.md#archive)). A temporary
`.<name>.<random>.tmp` copy, or the `.todo.migrating/` folder of a migration, is reported as
`I001`; the next tadu write to the same folder removes temporary copies older than a minute, and
`tadu migrate` starts over from a stale `.todo.migrating/`. Two log entries with the same `ID:`
(`L007`, as an older tadu left when a stopped close was run again) are for you to merge by hand.

## Enforce it

**pre-commit.** Pin `rev` to a tag or commit of this repository:

```yaml
repos:
  - repo: https://github.com/syntopica/tadu
    rev: <tag or commit>
    hooks:
      - id: tadu-doctor
```

**CI**, pinned to a released version, with either runner:

```bash
uvx tadu@<version> doctor .
pipx run --spec tadu==<version> tadu doctor .
```

**After every agent edit**, in Claude Code: see the [hook](agents.md#claude-code-hook).

**Skip the rest of a hook on backlog-only commits.** A commit that changes only the backlog
(`.tadu/`, `TODO.md`, `TODO_LOG.md`, `TODO_HISTORY_INDEX.jsonl`) gains nothing from a repository's
type-check, lint and tests, and an unrelated failing test can stop it from landing. Put these lines
at the top of an existing pre-commit hook (`.husky/pre-commit`, `.git/hooks/pre-commit`, or any
hook script). On a backlog-only commit they run `tadu doctor .` and nothing else; any other commit
falls through to the rest of the hook. Deletions count, and a rename out of the backlog counts as
a change outside it. doctor reads the working tree, so a partly staged task file is checked as it
is on disk.

```sh
# tadu: a commit that changes only the backlog runs tadu doctor instead of the rest of this hook.
if ! git diff --cached --quiet --no-renames -- .tadu TODO.md TODO_LOG.md TODO_HISTORY_INDEX.jsonl &&
  git diff --cached --quiet --no-renames -- . ':(exclude).tadu' ':(exclude)TODO.md' \
    ':(exclude)TODO_LOG.md' ':(exclude)TODO_HISTORY_INDEX.jsonl'; then
  exec tadu doctor .
fi
```

**The same in CI.** In GitHub Actions, let a first job classify the change and condition the gate
jobs on it, and run doctor only when the backlog changed. Use a job-level `if`, not
`paths-ignore`: a job skipped by `if` reports success, while a workflow that `paths-ignore` skips
reports nothing, so a required check from it waits forever on a backlog-only pull request. A
matrix job skipped by `if` never expands its matrix
([actions/runner#491](https://github.com/actions/runner/issues/491)), so a required check named
after one matrix entry, such as `gate (3.12)`, also waits; require a non-matrix job instead.

```yaml
jobs:
  changes:
    runs-on: ubuntu-latest
    outputs:
      code: ${{ steps.classify.outputs.code }}
      backlog: ${{ steps.classify.outputs.backlog }}
    steps:
      - uses: actions/checkout@<sha> # pin it
        with:
          fetch-depth: 0
          persist-credentials: false
      - id: classify
        env:
          BASE: ${{ github.event.pull_request.base.sha || github.event.before }}
        run: |
          # tadu: classify a push or pull request as code=true|false and backlog=true|false.
          backlog=(.tadu TODO.md TODO_LOG.md TODO_HISTORY_INDEX.jsonl)
          outside=(.)
          for path in "${backlog[@]}"; do outside+=(":(exclude)$path"); done
          code=true
          touched=true
          # No usable base (a new branch, or history GitHub did not send): run everything.
          if [ -n "${BASE//0/}" ] && git cat-file -e "$BASE^{commit}" 2>/dev/null; then
            git diff --quiet --no-renames "$BASE" HEAD -- "${outside[@]}" && code=false
            git diff --quiet --no-renames "$BASE" HEAD -- "${backlog[@]}" && touched=false
          fi
          echo "code=$code" >> "$GITHUB_OUTPUT"
          echo "backlog=$touched" >> "$GITHUB_OUTPUT"

  backlog:
    needs: changes
    if: needs.changes.outputs.backlog == 'true'
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@<sha> # pin it
        with:
          persist-credentials: false
      - run: pipx run --spec tadu==<version> tadu doctor .

  gate:
    needs: changes
    if: needs.changes.outputs.code == 'true'
    # ... the repository's existing gate job
```

A workflow that only deploys, or whose checks no pull request requires, needs less: ignore the
backlog in its `push` trigger. A push that also changes any other file still runs it.

```yaml
on:
  push:
    branches: [main]
    paths-ignore:
      - '.tadu/**'
```

**Hosts that build on push** have their own setting. On Vercel, set `ignoreCommand` in
`vercel.json`; exit status `0` skips the build. Compare with the last deployed commit, not with
`HEAD^`: a push of several commits can end in a backlog commit. `|| exit 1` builds when Vercel has
no earlier deployment or did not fetch its commit.

```json
{
  "ignoreCommand": "git diff --quiet \"$VERCEL_GIT_PREVIOUS_SHA\" HEAD -- . ':(exclude).tadu' || exit 1"
}
```

On Cloudflare Workers Builds and Pages, add `.tadu/*` to the excluded build watch paths in the
project's build settings. `doctor` cannot see those settings, so it does not report them.

Each fails only on errors. Warnings, including an outdated rule block, do not block a commit.

**Keep formatters off the backlog.** tadu writes the backlog in its own layout, which a formatter
rewrites: task files keep short arrays one element per line, and `prettier --check` rejects them.
List the backlog in `.prettierignore`, and in the excludes of any hook or lint job that formats or
checks files:

```text
/.tadu/
/TODO.md
/TODO_LOG.md
/TODO_HISTORY_INDEX.jsonl
```

The last three are the files of format 1; a task backlog needs only the first line.

[codeality](https://github.com/syntopica/codeality)'s `create-baseline` generates the hook
excludes and the CI jobs above for a repository that keeps a tadu backlog.

**Merging logs.** Branches that close work in the same month both append to the same section of
`TODO_LOG.md` and conflict when merged. Resolve the conflict by keeping both entries whole, then
run `tadu doctor .`. Do not set `merge=union` for these files: it can interleave the lines of two
entries and attach one entry's `Evidence:` to the other.

## Finding codes

### `TODO.md` (T)

| Code | Severity | Meaning |
| ---- | -------- | ------- |
| T001 | error | `TODO.md` is missing |
| T002 | warning | `TODO.md` does not quote the five state markers |
| T003 | error | a closed top-level item (`[x]` or `[-]`) is still in `TODO.md` |
| T004 | error | `TODO.md` is empty |
| T005 | error | an open item's `ID:` is on a closed `TODO_LOG.md` entry: a close stopped halfway; run it again |

### `TODO_LOG.md` (L)

| Code | Severity | Meaning |
| ---- | -------- | ------- |
| L001 | warning | `TODO_LOG.md` is missing |
| L002 | error (warning without the log marker) | a closed `[x]` entry has no `Evidence:` content |
| L003 | error (warning without the log marker) | an obsolete `[-]` entry has no `Resolution:` content |
| L004 | warning | the `tadu:log` marker is missing |
| L005 | error | the `tadu:log` marker date does not parse |
| L006 | warning | `TODO_LOG.md` is empty |
| L007 | warning | two `TODO_LOG.md` entries have the same `ID:`, as an older tadu left when a stopped close was run again |

### History index (H)

| Code | Severity | Meaning |
| ---- | -------- | ------- |
| H001 | error | an index line is not a JSON object |
| H002 | error | an index record lacks a required key |
| H003 | error | `review_status` is not one of the known statuses |
| H004 | error | two index records share a `source` and `conversation_id` |
| H005 | warning | index records are not sorted by `source`, then `conversation_id` |
| H006 | error | an index field has the wrong type or an empty value |

### Rule block (R)

| Code | Severity | Meaning |
| ---- | -------- | ------- |
| R001 | warning | there is no `AGENTS.md` or `CLAUDE.md` |
| R002 | warning | an unmarked legacy rule section exists |
| R003 | error | the instruction file has no TODO maintenance rule |
| R004 | warning | the marked rule block is older than the current version |
| R005 | error | the rule markers are not exactly one open followed by one close |

### Fact collections (K), record files (V), findings (N), assessments (A) and documents (D)

`doctor` reads each git checkout's fact collections once, apart from the task checks. A checkout
that holds a collection and no `.tadu/tadu.json`, `TODO.md` or `TODO_LOG.md` gets no task findings
such as `T001`. Warnings alone exit `0`, so V009 (evidence missing on this machine), V010, V016 (shallow history) and the
stale warnings do not fail a run. A fact file that is unreadable or invalid (V001) or from a newer
version (V002) is checked no further. Evidence findings (V008 to V010, V019, V020) cover verified
facts, and claimed ones as warnings, since `tadu fact verify` refuses them until they are right. A scanned document that is skipped (over 2 MB, not
UTF-8 text, or unreadable, D006) is a warning, so `doctor` exits `0` for it. A collection whose
files are untracked and git-ignored is outside the history check: git has no record of it. V001 to
[records.md](records.md) says what each record is for. V005, V009, V015 and V020 also cover the files in `findings/` and `checks/`, and V001 to V004 and
V015 those in `assessments/`. `doctor` does not report what models object to: see
[`tadu assessment list`](commands.md#assessment).

| Code | Severity | Meaning |
| ---- | -------- | ------- |
| K001 | error | `tadu-facts.json` is unreadable or invalid, or written by a newer tadu |
| K002 | error | a collection sits inside `.tadu/` or another collection, or holds a task backlog |
| K003 | error | a predicate's type changed while verified facts use it |
| K004 | warning | no person rule matches a live fact, so it is missing from every person's list; only in a collection with `person_rules` |
| V001 | error | a fact file is not JSON (or is nested deeper than 200 levels), has the wrong envelope, or breaks the state rules |
| V002 | warning | a fact file from a newer version: read, never rewritten |
| V003 | warning | a fact file is not in canonical form; `tadu fmt` rewrites it when its seal stays the same |
| V004 | error | a fact file's name differs from its id, or it is in the wrong folder for its state |
| V005 | error | a topic, predicate or person is not declared, or the value has the wrong type |
| V006 | error | a verified fact's seal does not match its content |
| V007 | error | a committed verified fact was changed, deleted or reopened, in a later commit or in the working tree; the message names the first commit |
| V008 | error | a document source's hash differs from the file |
| V009 | warning | a document source's file, or its evidence root, is missing on this machine |
| V010 | warning | a quote could not be checked (format not readable, no text layer, no `pdftotext`), or a seal algorithm is unknown |
| V011 | error | `supersedes` points to a fact that is missing, in another collection, unverified or of another subject or predicate; or two verified facts supersede one (a fork); or the chain is a cycle |
| V012 | error | two current facts share a collection, subject and predicate |
| V013 | warning | a current fact is past its review date |
| V014 | warning | a fact has been claimed longer than `claimed_stale_after_days` |
| V015 | warning | a line of a fact file looks like a secret; the value is never printed |
| V016 | warning | git history is shallow or absent: the history check is skipped for the collection |
| V017 | error | a `null` value without `supersedes` and sources |
| V018 | error | the same fact is in `open/` and `closed/`: a close stopped halfway; run it again |
| V019 | error | a checkable quote is not found in its document, or not on its page; a warning while the fact is claimed, as V008 and V020 are |
| V020 | error | an evidence path escapes its root |
| V021 | error | a tripwire is not a valid pattern, or repeats a group that holds a repeat (`(a+)+$`) or alternatives that can start alike (`(a\|aa)+`), or repeats the same thing twice in a row (`a*a*`), and could hang the scan |
| N001 | error | a finding rests on a fact that was superseded (the message names its current successor), retracted, refuted or dropped; run `tadu finding review`, change the finding or correct it |
| N002 | warning | a finding rests on a fact past its review date |
| N003 | error | a claimed fact or a check changed since the finding was last reviewed |
| N004 | error | a finding names a fact, check or finding that does not exist or cannot be read, or its `corrects` is a fork or a cycle |
| A001 | error | an assessment judges a fact, finding or check that its collection does not hold |
| D001 | error | a citation or allow marker names an unknown or ambiguous fact id; the message lists the candidates |
| D002 | warning | a document cites a claimed, refuted or dropped fact |
| D003 | error | a document cites a superseded fact; the message names its successor |
| D004 | warning | a document cites a stale fact |
| D005 | error | a line matches a tripwire of a current fact of a collection that scans the file, and carries no `<!-- tadu:allow <id> -->` for it |
| D006 | warning | a scanned file is over 2 MB, not UTF-8 text or unreadable (a symlink loop included), and was skipped |

### Pushes of the backlog (P)

Only for a task backlog (format 2). See [Enforce it](#enforce-it) for both settings.

| Code | Severity | Meaning |
| ---- | -------- | ------- |
| P001 | warning | a push that changes only `.tadu/` starts this GitHub Actions workflow: its `push` trigger has no `paths` and nothing in the file mentions `.tadu` or a backlog |
| P002 | warning | the repository is linked to Vercel (`vercel.json` or `.vercel/project.json`) and no `vercel.json` mentions `.tadu` |

### Item fields (F)

| Code | Severity | Meaning |
| ---- | -------- | ------- |
| F001 | warning | an item field is malformed |
| F002 | warning | an `ID:` is used by more than one open item |
| F003 | warning | a field line of an open item is not read: no blank line before it, or no value |
| F004 | warning | fields of an open item contradict each other or its state, such as `Not before:` after `Due:` |

### Workspace (W)

| Code | Severity | Meaning |
| ---- | -------- | ------- |
| W001 | warning | an open item is assigned to someone who is not a person in the workspace |
| W002 | warning | an `ID:` is used in more than one repository of the workspace |
| W003 | warning | a workspace repository could not be scanned |
| W004 | error | the workspace file or local configuration is invalid |
| W005 | warning | a `tadu move` stopped halfway: an open task has a copy in another of the repositories checked; the message says which command to run again |

### Files (E)

| Code | Severity | Meaning |
| ---- | -------- | ------- |
| E001 | error | a file or a task folder could not be read (not valid UTF-8, or an I/O error) |
| E002 | error | git refuses or cannot read the checkout, so its facts were not checked; the message is git's own (a checkout owned by another user, a damaged index) |
| I001 | warning | a temporary file, or the `.todo.migrating/` folder, of a tadu write that stopped halfway |

### Task backlog configuration (C)

| Code | Severity | Meaning |
| ---- | -------- | ------- |
| C001 | error | `.tadu/tadu.json` is missing while `.tadu/` holds task files |
| C002 | error | `.tadu/tadu.json` is not valid |
| C003 | warning | `.tadu/archive/` holds tasks but `tadu.json` has no archive policy |
| C004 | warning | a `TODO.md`, a `TODO_LOG.md` or a year archived in `docs/todo-log/` next to a task backlog is ignored; `tadu migrate --write` brings what it holds into `.tadu/` and removes it |
| C005 | warning | an earlier `tadu migrate --recover` did not finish, because it stopped or refused something; run it again |
| C006 | warning | closed tasks are due to move under the archive policy; `tadu archive --write` moves them |
| C007 | error | the backlog is written in a format newer than this tadu reads: upgrade tadu. With one root the command stops and exits `2` instead |
| C008 | warning | the backlog, or part of it, is still where tadu 0.2 kept it (`todo/`, or `TODO_HISTORY_INDEX.jsonl` beside `.tadu/`); `tadu migrate --write` moves it to `.tadu/` |
| C009 | error | a repository has tasks in both `.tadu/` and `todo/`; the message says what to do. With one root the command stops and exits `2` instead |

### Task files (J)

| Code | Severity | Meaning |
| ---- | -------- | ------- |
| J001 | error | a task file is not JSON (or is nested deeper than 200 levels, gives a key twice, or holds half of a surrogate pair, `NaN`, `Infinity` or a number with more digits than tadu can write back), not an object, or has no usable `tadu` version |
| J002 | warning | a task file from a newer format version: read, never rewritten |
| J003 | error | a task is invalid (missing key, bad value, or a rule of its state) |
| J004 | warning | a task file is not in canonical form; `tadu fmt` rewrites it |
| J005 | error | a task file's name differs from its id; commands refuse to change it, as they would write over the file of that id |
| J006 | error | a task file is outside `open/`, `closed/` and `archive/`, where no command reads it, a task is in the wrong folder for its state, or its archive year or month is wrong (the message names the right one) |
| J007 | error | two task files have the same id; in `open/` and `closed/`, a close, a reopen or a move stopped halfway: the message says which to run again |
| J008 | warning | a category is not declared in `tadu.json` |
| J009 | warning | a type is not declared in `tadu.json` |
| J010 | warning | an open task needs triage: priority `untriaged`, category `general` or type `untriaged` |
| J011 | warning | a task has an unknown key (kept; probably a typo) |
| J012 | error | a relation points to a task that does not exist |
| J013 | error | `blocked_by` relations form a cycle |
| J014 | warning | a blocked task's `blocked_by` tasks are all closed and it has no `blocker` |
| J015 | warning | a pending or in-progress task waits on an open `blocked_by` task |
| J016 | warning | a `blocked_by` task was cancelled; the message names the task that replaced it, or where it was moved |
| J017 | warning | a line of a task file looks like a secret (a private key; an AWS, Google, Azure, OpenAI or Anthropic key; a GitHub, GitLab, Slack, npm, PyPI, Stripe, SendGrid, Shopify, Square, Twilio or Mailchimp token; a password in a URL; a credential assignment); the value is never printed |
| J018 | warning | a task in progress was first started more than `stale_after_days` ago |
| J019 | warning | a milestone is not declared in `tadu.json` |
| J020 | error | a relation points to the task itself |
| J021 | warning | `duplicate_of` points to a task that is itself a duplicate |
| J022 | warning | the notes hold an `ID:` line of another id: the task's ID, which an older tadu's migrate lost; `tadu migrate --recover` gives it back |
| J023 | warning | keys of an open task contradict each other or its state: `defer_until` or `check_on` after `due`, in progress while `defer_until` is ahead or `kind` is later, `queue` ready on a waiting or later task (format 1's `F004`) |
| J024 | error | an open task labelled `direction` has a `created_by` that starts with `agent:`; only a person declares a direction, so a command that would make one is refused |
| J025 | warning | an open task labelled `direction` has no `done_when` |
| J026 | warning | an open task labelled `auto-ready` has a `parent` that is not an open direction, no `parent`, or no backticked command in `done_when` |
| J027 | error | a symbolic link is, or is inside, the backlog folder; no command changes the backlog until what it points to replaces it |
