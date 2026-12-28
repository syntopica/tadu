# Guides

Short answers to common wishes. Each links the reference that has every option.

- [Let an agent work alone](#let-an-agent-work-alone)
- [Close work with proof](#close-work-with-proof)
- [See an item's history](#see-an-items-history)
- [Run a retro](#run-a-retro)
- [Choose or change the format](#choose-or-change-the-format)
- [Keep verified facts](#keep-verified-facts)
- [Keep a personal backlog in a shared repository](#keep-a-personal-backlog-in-a-shared-repository)
- [Work across repositories](#work-across-repositories)
- [A board for a team](#a-board-for-a-team)
- [Config file](#config-file)
- [Check every commit](#check-every-commit)
- [Install pinned by hash](#install-pinned-by-hash)

## Let an agent work alone

```bash
tadu next                  # the agent's work: tasks it can do without a person
tadu inbox --person ana    # when Ana is back: decisions, follow-ups, blocked tasks
tadu urgent                # what is urgent or due, grouped by who acts
```

When the agent meets a question only a person can answer, it records the question, makes the task
wait for it, and goes on with the next one:

```bash
tadu add --title "Raise the acquirer limit or split large charges" --kind decision --write
tadu set t-4771fc35 "blocked_by+=t-a9116d5f" state=blocked --write
```

`tadu inbox` shows the decision to the person. Closing it with the answer names the tasks that
waited for it:

```console
$ tadu close --id t-a9116d5f --decided "Split charges above 10,000 EUR" --write
tadu close: closed t-a9116d5f as done -> .tadu/closed/t-a9116d5f-c0e2-440e-8101-002075778d13.json
  t-4771fc35 'Accept charges over 10,000 EUR': nothing blocks it now; if it can start, run tadu set t-4771fc35 state=pending --write
```

In a `TODO.md` backlog, `tadu mark` blocks and unblocks an item. See
[next, inbox, urgent](commands.md#next-inbox-urgent).

## Close work with proof

```bash
tadu close --match "Accept charges" --result "Charges above 10,000 EUR are split" \
  --evidence "tests/test_charges.py passes" --write
```

The task moves from `.tadu/open/` to `.tadu/closed/` with its result and evidence, or in a `TODO.md`
backlog to `TODO_LOG.md` under its year and month. Work that was dropped closes with `--resolution`
instead, and work that another task covers with `--duplicate-of` or `--superseded-by`. A close that
`doctor` would reject is refused. See [close](commands.md#close).

## See an item's history

```bash
tadu show t-4771fc35 --history --field state
```

```text
2026-12-27 14:26  9011dbcf05  Ana  Split large charges
  state: in_progress → done

2026-12-27 14:26  1ed0259be8  Ana  Start on large charges
  state: blocked → in_progress

2026-12-27 14:26  88d43cb5e5  Ana  Plan large charges
  created in .tadu/open/t-4771fc35-bdc8-48ad-b7aa-ffef203c2dde.json
  state: blocked
```

After the item itself, every change git recorded to it, newest first: here only its state, as
`--field` asks; without it, every field that changed and the lines added or removed. An item is
followed when it is closed, archived, retitled or migrated to a task file; merges and uncommitted
changes show too. `--since`, `--until` and `--author` narrow it as well, on the command line, over
MCP or in the board. See [show --history](commands.md#history).

## Run a retro

```bash
tadu changes                                  # the last 14 days
tadu changes --since 2026-11-01 --until 2026-11-30 --event closed,reopened
```

```text
tadu changes: 2026-11-01 to 2026-11-30 · 2 changes

Closed (1) · Ana 1
  2026-11-05  Ana  shop:t-3f2a1b4c  Ship the export.

Reopened (1) · Bob 1
  2026-11-06  Bob  shop:t-3f2a1b4c  Ship the export.  (state: done → pending)
```

Every change git recorded in those days, grouped by kind (closed, cancelled, reopened, started,
blocked, created, changed, removed) with who made them; `--author`, `--field` and `--json`
narrow and shape it. The board's Changes view and the MCP `changes` tool show the same. See
[changes](commands.md#changes).

## Choose or change the format

A repository keeps its backlog in one of two formats:

| | Format 1: Markdown | Format 2: task files |
| - | - | - |
| Open work | `TODO.md` | `.tadu/open/<id>.json` |
| Closed work | `TODO_LOG.md`, old years in `docs/todo-log/YYYY.md` | `.tadu/closed/`, old tasks in `.tadu/archive/` |
| Settings | — | `.tadu/tadu.json`: categories, types, milestones, policies |
| Start one | `tadu init --format 1 --write` | `tadu init --write` |
| Best for | a small backlog people also edit by hand | everything else; branches that change different tasks merge without conflicts |
| Spec | [todo-format-v1.md](../spec/todo-format-v1.md) | [todo-format-v2.md](../spec/todo-format-v2.md) |
| Workspaces, config files, JSON output | [shared-format.md](../spec/shared-format.md) | the same |

The reading commands, `doctor`, `add` and `close` work with both; `tadu migrate` converts format 1
to format 2. An optional
history index (`TODO_HISTORY_INDEX.jsonl` in format 1, `.tadu/history-index.jsonl` in format 2) records
which past agent conversations were already reviewed.

In format 1, an item is a Markdown checklist entry with optional fields, and a closed item moves
to the log with its proof:

```markdown
- [ ] **Shipping:** Choose REST or SOAP for the carrier API

  ID: t-a8ca470d-03c2-4bfb-a9d0-c855e8cf5911

  Kind: decision

  REST is newer; SOAP has the rate endpoint.
```

```markdown
- [x] 2026-11-18 — **Checkout:** Reject duplicate webhook deliveries
  - Result: A replayed delivery returns 200 without a second row
  - Evidence: pytest tests/test_webhooks.py passes
```

| State | Format 1 | Format 2 | Column |
| ----- | -------- | -------- | ------ |
| pending | `[ ]` | `pending` | backlog, or ready with `Queue: ready` |
| in progress | `[~]` | `in_progress` | in_progress |
| blocked | `[!]` | `blocked` | blocked |
| done | `[x]` in the log | `done` | done |
| cancelled | `[-]` in the log | `cancelled` | cancelled |

Format 1 items may also carry `ID:`, `Priority:`, `Assignees:`, `Labels:`, `Queue:` and
`Estimate:`. Format 2 tasks have category, type, milestone, relations (`blocked_by`, `parent`,
`related`, ...), notes and acceptance criteria. The specs have every field and rule.

To turn `TODO.md`, `TODO_LOG.md` and the archived years into task files:

```bash
tadu migrate               # shows what it would write
tadu migrate --write
tadu sync --write          # the agent instructions for the new format
```

A backlog that tadu 0.2 or older keeps in `todo/` moves to `.tadu/` with the same command. After
that, work through the commands and never edit the JSON by hand. See [migrate](commands.md#migrate).

## Keep verified facts

When work depends on what is true, four more records sit beside the tasks, in a collection (a directory with `tadu-facts.json`, inside a git checkout):

| You have | Record |
| -------- | ------ |
| something to do, decide or wait for | a task: `tadu add` |
| something a source says, with its file hash and a quote | a fact: `tadu fact`; a person verifies it, which seals it |
| a question you looked into, "not there" included | a check: `tadu check` |
| a conclusion drawn from facts and checks | a finding: `tadu finding`; `doctor` asks for a review when one of them changes |
| what a model thinks of a fact, check or finding | an assessment: `tadu assessment`; it never verifies a fact, and an objection stays until someone settles it |

A sealed fact cannot change without `tadu doctor` reporting it: a correction is a new fact that supersedes the old one. `doctor` also flags documents that cite a fact that is no longer current, or contain a sentence a current fact rules out; it cannot catch prose that no pattern anticipates. tadu calls no model and runs nothing a record says. [Facts, checks, findings and assessments](records.md) has one example with all five and the life of an assessment; the files are in the [facts format](../spec/facts-format.md).

## Keep a personal backlog in a shared repository

tadu reads files, not commits, so a backlog git ignores works like any other. To keep your own
backlog out of a project you share, ignore it for your clone only and put the agent rule in a
personal instruction file ignored the same way:

```bash
printf '.tadu/\nCLAUDE.local.md\n' >> .git/info/exclude
tadu init --file CLAUDE.local.md --write
```

`add`, `list`, `claim`, `close` and `doctor` work as usual. What reads git history has nothing
to read: `tadu changes` and an item's history stay empty, and nothing is backed up or shared
by a push. `tadu doctor` looks for the rule block in the project's `AGENTS.override.md`,
`AGENTS.md` or `CLAUDE.md`, not in
`CLAUDE.local.md`: it warns when the project has neither, and reports `R003` when the one it has holds no
block. That finding is expected here. Leave the shared file as it is, and read the rest of the report.

## Work across repositories

A workspace is a `tadu-workspace.toml` listing repositories and people, plus an untracked
`tadu-workspace.local.toml` saying where each is checked out. The backlog
commands then take `--workspace DIR`, and `tadu board --workspace DIR` serves a kanban page with Next, Urgent,
Changes and Doctor views, where an item's detail also shows its history and relations. With
`--allow write` the page changes items too: buttons in the detail, drag and drop between
columns, and New item, each previewed first; a repository can stay read-only with
`access = "read"`. See
[Workspaces and the board](workspace-and-board.md).

## A board for a team

```bash
export TADU_GITHUB_CLIENT_ID=Iv23liAbCdEf0123
export TADU_GITHUB_CLIENT_SECRET=...   # never on the command line
tadu board --workspace . --auth github --port 8123 --public-url https://board.example.com
```

With `--auth github`, people sign in with their GitHub account and each sees only the items of the
workspace repositories they can read on GitHub. It runs behind a reverse proxy that terminates
https. See the [team board guide](team-board.md)
(a change made on a team board is proposed as a pull request or an issue, never written to the
server) and [the summary](workspace-and-board.md#a-board-for-a-team-sign-in-with-github).

## Config file

Options you would give every time can live in `~/.config/tadu/config.toml` (or the file
`$TADU_CONFIG` or `--config FILE` names), and a server's board in the workspace's
`tadu-workspace.local.toml`; a flag on the command line always wins, and `--no-config` ignores both.

```toml
# ~/.config/tadu/config.toml
version = 1

[defaults]
workspace = "~/work/acme-workspace"

[board]
port = 8123
```

A file sets where a command reads and how it prints or serves, never what one call acts on, and a
command run for a single repository never reads the workspace's other items. See
[Config files](workspace-and-board.md#config-files).

## Check every commit

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/syntopica/tadu
    rev: <tag or commit>
    hooks:
      - id: tadu-doctor
```

Or in CI: `uvx tadu@<version> doctor .`. Only errors fail; warnings such as an outdated rule block
do not. A commit or pull request that changes only the backlog does not need the rest of a
repository's hook or CI: [Checking a backlog](doctor.md#enforce-it)
has a pre-commit snippet and a GitHub Actions pattern that run only `tadu doctor .` then. For Claude Code, the [hook](agents.md#claude-code-hook) hands `doctor` errors back to
the agent right after its edit. See [Checking a backlog](doctor.md).

## Install pinned by hash

Each release attaches two requirements files to its
[GitHub release](https://github.com/syntopica/tadu/releases): `tadu-requirements.txt` and
`tadu-github-requirements.txt`. They pin tadu and every dependency to an exact version and
hash, taken from `uv.lock` and the uploaded distributions. Installed with `--require-hashes`,
pip refuses any file whose hash differs, so nothing is resolved fresh at install time:

```bash
python3 -m venv ~/.local/share/tadu && ~/.local/share/tadu/bin/pip install --require-hashes \
  -r https://github.com/syntopica/tadu/releases/download/v1.0.1/tadu-requirements.txt
~/.local/share/tadu/bin/tadu --version
```

`uv tool install` does not check hashes given in a constraints or requirements file, so use pip
(or `uv pip install --require-hashes` into a `uv venv`) for this.

The development version installs from git:
`uv tool install git+https://github.com/syntopica/tadu`.

