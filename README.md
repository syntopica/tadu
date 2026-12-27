# tadu

**A backlog that lives in your repository, kept honest for coding agents.**

![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-blue)
![License: MIT](https://img.shields.io/badge/license-MIT-green)

tadu keeps a repository's open work and its closed work in plain files next to the code, and
gives agents and people the commands to read and change them without breaking the format. Work
is closed with proof (the test, command or PR that shows it is done), a checker guards every
commit, and git keeps every change, which `tadu show --history` reads back.

Using Codex? The [native plugin](docs/agents.md#codex-quick-start) supplies pending-work context automatically, bundles the skills and exposes read-only MCP tools. Ask “review pending tasks” after installation; `tadu prime .` is the one-command fallback.

```console
$ tadu add --title "Reject duplicate webhook deliveries" --category Checkout --kind task --priority high --write
...
TODO.md:10: added t-006963ad-a372-4ff8-9f5e-60eb23230b7f
$ git commit -qam "Add the webhook task"

$ tadu next
shop:TODO.md:10 [backlog/task] high **Checkout:** Reject duplicate webhook deliveries

$ tadu close --match "duplicate webhook" --evidence "pytest tests/test_webhooks.py passes" --write
...
$ git commit -qam "Fix duplicate webhook deliveries"

$ tadu show t-006963ad --history
- [x] 2026-11-18 — **Checkout:** Reject duplicate webhook deliveries
  ...
  - Evidence: pytest tests/test_webhooks.py passes

2026-11-18 05:24  4dfc27ef4e  Ana  Fix duplicate webhook deliveries
  file: TODO.md → TODO_LOG.md
  state: pending → done
  day: none → 2026-11-18
  + - Evidence: pytest tests/test_webhooks.py passes

2026-11-18 05:24  10027e6b67  Ana  Add the webhook task
  created in TODO.md
  ...
```

**Contents:** [Why tadu](#why-tadu) · [Install](#install) · [Quick start](#quick-start) ·
[How it works](#how-it-works) · [Commands](#commands) · [Guides](#guides) ·
[Documentation](#documentation) · [Development](#development) · [License](#license)

## Why tadu

- **Plain text in git.** `TODO.md` and `TODO_LOG.md`, or one JSON file per task. Nothing to host,
  reviewed in pull requests like code.
- **Made for agents.** Agents query the backlog instead of reading it whole (`list`, `next`,
  `inbox`, `urgent`), get it as [MCP](https://github.com/syntopica/tadu/blob/main/docs/agents.md#mcp-server) tools, and follow a rule block
  that `tadu sync` writes into `AGENTS.md` or `CLAUDE.md`.
- **Closed means proven.** Closing records a result and its evidence, and `tadu doctor` fails the
  commit when proof is missing or the format is broken.
- **History for free.** `tadu show --history` shows every change to an item from git, through
  closing, archiving and migration between formats, and `tadu changes` what changed across the
  backlog in a sprint: what was closed and by whom, what got reopened.
- **Scales to parallel work.** The task-file format merges cleanly when several agents work on
  branches, and stays fast with tens of thousands of tasks.
- **Many repositories, one view.** A workspace reads them together, and `tadu board` serves a
  kanban page: read-only by default, or where cards are dragged and changed with `--allow write`.
  To you alone or, with GitHub sign-in, to a team that sees only the repositories it can read.
- **One set of commands.** The command line, the MCP tools and the board are the same
  operations, declared once, with the same arguments and checks, and permissions per server and
  per repository. Settings you repeat live in a [config file](#config-file).
- **Safe by default.** Every command that writes is a dry run until `--write`, and refuses any
  change that `doctor` would reject, and a command stopped halfway is found by `doctor` and
  finished by running it again.

## Install

tadu needs Python 3.12 or newer and two libraries: `filelock`, for locking a backlog on
Windows, and `platformdirs`, for each system's cache directory. Install it as a command:

```bash
uv tool install tadu          # or: pipx install tadu, or: python3 -m pip install tadu
tadu --version
```

The board's GitHub sign-in (`tadu board --auth github`) needs more: `cryptography`, `requests`
and `requests-oauthlib` (with `oauthlib`), Werkzeug and `limits`. They come with the `github`
extra, `uv tool install 'tadu[github]'`, and without them that command says so and stops.

### Pinned by hash

Each release attaches two requirements files to its
[GitHub release](https://github.com/syntopica/tadu/releases): `tadu-requirements.txt` and
`tadu-github-requirements.txt`. They pin tadu and every dependency to an exact version and
hash, taken from `uv.lock` and the uploaded distributions. Installed with `--require-hashes`,
pip refuses any file whose hash differs, so nothing is resolved fresh at install time:

```bash
python3 -m venv ~/.local/share/tadu && ~/.local/share/tadu/bin/pip install --require-hashes \
  -r https://github.com/syntopica/tadu/releases/download/v0.3.0/tadu-requirements.txt
~/.local/share/tadu/bin/tadu --version
```

`uv tool install` does not check hashes given in a constraints or requirements file, so use pip
(or `uv pip install --require-hashes` into a `uv venv`) for this.

The development version installs from git:
`uv tool install git+https://github.com/syntopica/tadu`.

## Quick start

In a git repository:

```bash
tadu init --write          # TODO.md, TODO_LOG.md and the agent rule block in AGENTS.md
tadu add --title "Reject duplicate webhook deliveries" --category Checkout --kind task --write
tadu list                  # what is open
tadu next                  # what an agent can do now, alone
tadu close --match "duplicate webhook" --evidence "pytest tests/test_webhooks.py passes" --write
tadu doctor .              # check the backlog; run it on every commit
```

Then let agents in: they read the rule block `init` wrote, or connect over MCP with
`claude mcp add tadu -- tadu mcp --allow write` (without `--allow write` they only read). To check every commit, add the
[pre-commit hook](https://github.com/syntopica/tadu/blob/main/docs/doctor.md#enforce-it).

## How it works

### The files

A repository keeps its backlog in one of two formats:

| | Format 1: Markdown | Format 2: task files |
| - | - | - |
| Open work | `TODO.md` | `.tadu/open/<id>.json` |
| Closed work | `TODO_LOG.md`, old years in `docs/todo-log/YYYY.md` | `.tadu/closed/`, old tasks in `.tadu/archive/` |
| Settings | — | `.tadu/tadu.json`: categories, types, milestones, policies |
| Best for | a small backlog people also read and edit | large backlogs, many agents on parallel branches |
| Spec | [todo-format-v1.md](https://github.com/syntopica/tadu/blob/main/spec/todo-format-v1.md) | [todo-format-v2.md](https://github.com/syntopica/tadu/blob/main/spec/todo-format-v2.md) |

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

### States, kinds and fields

| State | Format 1 | Format 2 | Column |
| ----- | -------- | -------- | ------ |
| pending | `[ ]` | `pending` | backlog, or ready with `Queue: ready` |
| in progress | `[~]` | `in_progress` | in_progress |
| blocked | `[!]` | `blocked` | blocked |
| done | `[x]` in the log | `done` | done |
| cancelled | `[-]` in the log | `cancelled` | cancelled |

An item's **kind** says who can act on it: `task` (work you can do), `decision` (a choice a person
must make), `waiting` (something someone else owes) or `later` (not now). An item without a kind
is unclassified; tadu never guesses one. Three dates stay apart: `Due:` is the deadline,
`Check on:` the day to look at the item again, `Not before:` the first day it can start.

Format 1 items may also carry `ID:`, `Priority:`, `Assignees:`, `Labels:`, `Queue:` and
`Estimate:`. Format 2 tasks have category, type, milestone, relations (`blocked_by`, `parent`,
`related`, ...), notes and acceptance criteria. The specs have every field and rule.

## Commands

| | Command | Does |
| - | ------- | ---- |
| **Set up** | `tadu init` | start a backlog (`--format 2` for task files) |
| | `tadu sync` | write or update the agent rule block in `AGENTS.md` or `CLAUDE.md` |
| | `tadu migrate` | convert format 1 to format 2 |
| **Read** | `tadu list` | items as lines or JSON, with filters for agents |
| | `tadu show KEY` | one item, with the relations pointing at it; `--history` adds its git history, filtered by field, day or author |
| | `tadu changes` | what changed across the backlog in a range of days, for a retro: closed, reopened, started, by whom |
| | `tadu next` | what an agent can do now without a person |
| | `tadu inbox` | what waits on a person: decisions, due follow-ups and checks, blocked tasks |
| | `tadu urgent` | what is urgent, high priority or due soon, by who has to act |
| | `tadu ready` | open items nothing blocks or defers |
| | `tadu prime` | a short briefing for an agent: open counts, next tasks and the workflow's commands |
| | `tadu similar TEXT` | existing items like a new one, to check before adding |
| | `tadu feed` | recently closed items as JSON |
| **Write** | `tadu add` | a new item or task |
| | `tadu mark` | an item's state (blocked, open, in progress) or fields |
| | `tadu close`, `tadu reopen` | close an item with its evidence or resolution; bring a task closed by mistake back (format 2) |
| | `tadu set`, `tadu claim` | change a task's own keys (format 2); take an item |
| | `tadu move` | move open tasks to another repository's backlog (format 2) |
| **Sources** | `tadu adopt`, `tadu settle`, `tadu release` | link a task to the item it came from, such as an email; complete that item when its tasks are done; give the link up |
| **Records** | `tadu fact`, `tadu check`, `tadu finding`, `tadu assessment` | verified facts, what was looked for, conclusions, and what models think of them: [Keep verified facts](#keep-verified-facts) |
| **Maintain** | `tadu doctor` | check repositories against their format; never writes |
| | `tadu archive`, `tadu fmt` | archive old closed tasks; rewrite task and fact files canonically |
| **Integrate** | `tadu mcp` | serve the commands as MCP tools: reading ones, or all with `--allow write` |
| | `tadu hook claude`, `tadu hook codex` | run `doctor` after an agent edits the backlog; the Codex one also gives a prompt about pending work its context |
| | `tadu board` | a kanban page for a workspace: read-only, or `--allow write` to change items; `--auth github` serves a team |

All commands share a few rules: anything that writes is a dry run until `--write`; every command
takes repository paths (default `.`) or `--workspace DIR`, and `--repository KEY` for one of
them; reading commands take `--json`; `--config FILE` and `--no-config` choose which [config file](#config-file) applies; exit status `2` means the command refused and wrote
nothing. Most are also MCP tools and board calls with the same arguments. The [command reference](https://github.com/syntopica/tadu/blob/main/docs/commands.md) has every
option.

## Guides

### Let an agent work alone

```bash
tadu next                  # the agent's work: tasks it can do without a person
tadu inbox --person ana    # when Ana is back: decisions, follow-ups, blocked tasks
tadu urgent                # what is urgent or due, grouped by who acts
```

When the agent meets a question only a person can answer, it records the question, blocks the
task it holds up, and goes on with the next one:

```bash
tadu add --title "Raise the acquirer limit or split large charges" --kind decision --write
tadu mark --match "Accept charges over 10,000 EUR" --state blocked \
  --note 'Blocked on the decision "Raise the acquirer limit or split large charges".' --write
```

`tadu inbox` shows the decision to the person; once it is closed, `tadu mark --state pending`
unblocks the task. `mark`, `claim` and `close` work the same on both formats, and take an item's
key (`--id`) as well as text from its title. See [next, inbox, urgent](https://github.com/syntopica/tadu/blob/main/docs/commands.md#next-inbox-urgent).

### Close work with proof

```bash
tadu close --match "Fix the header" --evidence "tests/test_header.py passes" --result "The logo shows again" --write
```

```text
- [x] 2026-10-19 — **Frontend:** Fix the header
  - Result: The logo shows again
  - Evidence: tests/test_header.py passes
```

The item moves from `TODO.md` into `TODO_LOG.md` under its year and month, or on a task backlog
from `.tadu/open/` to `.tadu/closed/`. A close `doctor` would reject is refused. See
[close](https://github.com/syntopica/tadu/blob/main/docs/commands.md#close).

### See an item's history

```bash
tadu show t-7555ee64 --history --field state
```

```text
2026-11-18 05:21  35857cd4fc  Ana  Close the webhook fix
  state: in_progress → done

2026-11-18 05:21  dc0244ad55  Ana  Start the webhook fix
  state: pending → in_progress

2026-11-18 05:20  0b1f6c2a9e  Ana  Add the webhook fix
  created in TODO.md
  state: pending
```

After the item itself, every change git recorded to it, newest first: here only its state, as
`--field` asks; without it, every field that changed and the lines added or removed. An item is
followed when it is closed, archived, retitled or migrated to a task file; merges and uncommitted
changes show too. `--since`, `--until` and `--author` narrow it as well, on the command line, over
MCP or in the board. See [show --history](https://github.com/syntopica/tadu/blob/main/docs/commands.md#history).

### Run a retro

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
[changes](https://github.com/syntopica/tadu/blob/main/docs/commands.md#changes).

### Move to task files

```bash
tadu migrate --write       # TODO.md, TODO_LOG.md and archived years become .tadu/*.json
tadu add --title "Reject duplicate webhook deliveries" --category billing --type bug --priority high --write
tadu claim t-8c41d2e7 --as agent:claude --write
tadu set t-8c41d2e7 due=2026-11-20 "labels+=webhooks" --write
tadu close --id t-8c41d2e7 --evidence "pnpm test -- webhook-idempotency passes" --write
```

A backlog that tadu 0.2 or older keeps in `todo/` moves to `.tadu/` with the same `tadu migrate --write`.

Work through the commands, never by editing the JSON by hand. See [migrate](https://github.com/syntopica/tadu/blob/main/docs/commands.md#migrate)
and the [format 2 spec](https://github.com/syntopica/tadu/blob/main/spec/todo-format-v2.md).

### Keep verified facts

When work depends on what is true, four more records sit beside the tasks, in a collection (a directory with `tadu-facts.json`, inside a git checkout):

| You have | Record |
| -------- | ------ |
| something to do, decide or wait for | a task: `tadu add` |
| something a source says, with its file hash and a quote | a fact: `tadu fact`; a person verifies it, which seals it |
| a question you looked into, "not there" included | a check: `tadu check` |
| a conclusion drawn from facts and checks | a finding: `tadu finding`; `doctor` asks for a review when one of them changes |
| what a model thinks of a fact, check or finding | an assessment: `tadu assessment`; it never verifies a fact, and an objection stays until someone settles it |

A sealed fact cannot change without `tadu doctor` reporting it: a correction is a new fact that supersedes the old one. `doctor` also flags documents that cite a fact that is no longer current, or contain a sentence a current fact rules out; it cannot catch prose that no pattern anticipates. tadu calls no model and runs nothing a record says. [Facts, checks, findings and assessments](https://github.com/syntopica/tadu/blob/main/docs/records.md) has one example with all five and the life of an assessment; the files are in the [facts format](https://github.com/syntopica/tadu/blob/main/spec/facts-format.md).

### Keep a personal backlog in a shared repository

tadu reads files, not commits, so a backlog git ignores works like any other. To keep your own
backlog out of a project you share, ignore it for your clone only and put the agent rule in a
personal instruction file ignored the same way:

```bash
printf '.tadu/\nCLAUDE.local.md\n' >> .git/info/exclude
tadu init --format 2 --file CLAUDE.local.md --write
```

`add`, `list`, `claim`, `close` and `doctor` work as usual. What reads git history has nothing
to read: `tadu changes` and an item's history stay empty, and nothing is backed up or shared
by a push. `tadu doctor` warns that the repository has no AGENTS.md or CLAUDE.md when the
project has neither.

### Work across repositories

A workspace is a `tadu-workspace.toml` listing repositories and people, plus an untracked
`tadu-workspace.local.toml` saying where each is checked out. Every command then takes
`--workspace DIR`, and `tadu board --workspace DIR` serves a kanban page with Next, Urgent,
Changes and Doctor views, where an item's detail also shows its history and relations. With
`--allow write` the page changes items too: buttons in the detail, drag and drop between
columns, and New item, each previewed first; a repository can stay read-only with
`access = "read"`. See
[Workspaces and the board](https://github.com/syntopica/tadu/blob/main/docs/workspace-and-board.md).

### A board for a team

```bash
export TADU_GITHUB_CLIENT_ID=Iv23liAbCdEf0123
export TADU_GITHUB_CLIENT_SECRET=...   # never on the command line
tadu board --workspace . --auth github --port 8123 --public-url https://board.example.com
```

With `--auth github`, people sign in with their GitHub account and each sees only the items of the
workspace repositories they can read on GitHub. It runs behind a reverse proxy that terminates
https. See the [team board guide](https://github.com/syntopica/tadu/blob/main/docs/team-board.md)
(a change made on a team board is proposed as a pull request or an issue, never written to the
server) and [the summary](https://github.com/syntopica/tadu/blob/main/docs/workspace-and-board.md#a-board-for-a-team-sign-in-with-github).

### Config file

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
[Config files](https://github.com/syntopica/tadu/blob/main/docs/workspace-and-board.md#config-files).

### Check every commit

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
repository's hook or CI: [Checking a backlog](https://github.com/syntopica/tadu/blob/main/docs/doctor.md#enforce-it)
has a pre-commit snippet and a GitHub Actions pattern that run only `tadu doctor .` then. For Claude Code, the [hook](https://github.com/syntopica/tadu/blob/main/docs/agents.md#claude-code-hook) hands `doctor` errors back to
the agent right after its edit. See [Checking a backlog](https://github.com/syntopica/tadu/blob/main/docs/doctor.md).

## Documentation

| | |
| - | - |
| [Command reference](https://github.com/syntopica/tadu/blob/main/docs/commands.md) | every command and option, exit statuses, environment variables |
| [Checking a backlog](https://github.com/syntopica/tadu/blob/main/docs/doctor.md) | `tadu doctor`, the log check, pre-commit and CI, every finding code |
| [Working with agents](https://github.com/syntopica/tadu/blob/main/docs/agents.md) | the rule block, the MCP server, the Claude Code hook, the skills |
| [Facts, checks, findings and assessments](https://github.com/syntopica/tadu/blob/main/docs/records.md) | which record to use when, one example with all of them, the life of an assessment |
| [Workspaces and the board](https://github.com/syntopica/tadu/blob/main/docs/workspace-and-board.md) | several repositories as one backlog, the kanban page, config files |
| [A board for a team](https://github.com/syntopica/tadu/blob/main/docs/team-board.md) | signing in with GitHub: the GitHub App, https, ids and sessions, security, troubleshooting |
| [Format 1 spec](https://github.com/syntopica/tadu/blob/main/spec/todo-format-v1.md) | `TODO.md`, `TODO_LOG.md`, item fields and kinds, workspaces, the history index |
| [Format 2 spec](https://github.com/syntopica/tadu/blob/main/spec/todo-format-v2.md) | task files, `tadu.json`, relations, ids ([task](https://github.com/syntopica/tadu/blob/main/spec/task.v2.schema.json) and [config](https://github.com/syntopica/tadu/blob/main/spec/config.v2.schema.json) JSON schemas) |
| [Facts format](https://github.com/syntopica/tadu/blob/main/spec/facts-format.md) | fact collections, sources, sealing, citations and tripwires, findings, checks and model assessments ([fact](https://github.com/syntopica/tadu/blob/main/spec/fact.v1.schema.json), [finding](https://github.com/syntopica/tadu/blob/main/spec/finding.v1.schema.json), [check](https://github.com/syntopica/tadu/blob/main/spec/check.v1.schema.json), [assessment](https://github.com/syntopica/tadu/blob/main/spec/assessment.v1.schema.json) and [collection](https://github.com/syntopica/tadu/blob/main/spec/fact-collection.v1.schema.json) JSON schemas) |
| [Format study](https://github.com/syntopica/tadu/blob/main/bench/format-study/REPORT.md) | the measurements behind format 2 |
| [Changelog](https://github.com/syntopica/tadu/blob/main/CHANGELOG.md) | what changed in each release |

## Development

tadu uses [uv](https://docs.astral.sh/uv/) for development, and [Node.js](https://nodejs.org)
with npm for the checks that run on it.

```bash
git clone https://github.com/syntopica/tadu && cd tadu
uv sync                          # the package and the Python quality tools
npm ci                           # jscpd, axe-core, jsdom and puppeteer-core for `-m node`, and commitlint for the commit hook
uv run playwright install chromium   # once, for the tests that drive the board in a real Chromium
uv run pytest                    # the test suite, one worker per CPU core, with the `browser` tests
uv run pytest -m node            # the board's scripts and page audits that need Node.js (slow)
uv run pytest -m crash           # stop every writing command at each file change (slow)
TADU_LIVE_GITHUB_TOKEN=$(gh auth token) uv run pytest -m live   # the GitHub client against the real API (read only, needs internet)
uv run codeality-py gate         # every Python check: ruff, mypy, structural rules, deptry, pip-audit, tests
```

The gate is what a change must pass:

| Check | Command | Requires |
| ----- | ------- | -------- |
| Lint and format | `uv run ruff check . && uv run ruff format --check tadu tests` | the rules in `ruff.toml` |
| Types | `uv run mypy tadu tests` | strict mode (`mypy.ini`) |
| Structure | `uv run codeality-py check` | one function or class per module, named after it, and short files (limits in `codeality-py.toml`) |
| Tests | `uv run pytest --cov=tadu` | 100% line and branch coverage; `-m node`, `-m crash` and `-m live` run apart |
| Duplicated code | `npm run duplicates` (also a test) | no clone [jscpd](https://github.com/kucherenko/jscpd) finds anywhere in the repository (`.jscpd.json`) |
| Accessibility | `uv run pytest -m node` | no violation [axe-core](https://github.com/dequelabs/axe-core) finds in any state of the board page, and WCAG AA contrast for every text colour in both themes (`tests/test_board_contrast.py`, part of the suite) |
| The board in a browser | `uv run pytest` (the `browser` tests, Chromium through Playwright) | in Chromium, no console error and no failed request while it blocks an item, drags a card, adds an item and shows every view, light and dark, on a desktop and a phone; no horizontal overflow on the phone |

Layout:

```text
tadu/           the package: one module per function, named after it (run_show.py, card_history.py, ...)
tadu/board/     the board page: plain ES modules, HTML and CSS, no build step
tests/          test_<module>.py for the package's modules, plus shared helpers (git_repo.py, sample_task.py, ...)
spec/           the format specs and JSON schemas
docs/           user documentation; docs/specs/ and docs/superpowers/ keep past designs
skills/         the agent skills, shipped by the plugins in .claude-plugin/ and .codex-plugin/
hooks/          the hooks the plugins install
release/        the script that pins a release by hash
bench/          the format study and benchmark scripts
.tadu/          tadu's own backlog, in format 2
```

Tests run in parallel ([pytest-xdist](https://pytest-xdist.readthedocs.io), `-n auto` in
`pyproject.toml`), each in its own temporary directories and real git repositories, never against
your configuration; `uv run pytest -n0` runs them in one process, as debugging with `--pdb` needs.
With `--cov=tadu` the suite must keep 100% coverage. Three groups are marked:

- `browser` runs by default: it drives the board in a real Chromium through Playwright. Run
  `uv run playwright install chromium` once, or point `TADU_TEST_BROWSER` at a Chromium or Chrome
  program; without one those tests are skipped, unless `TADU_REQUIRE_BROWSER` is set, as it should
  be in CI. With `TADU_SCREENSHOTS=DIR` they also save a screenshot of each step and view there,
  for a look at the page's layout.
- `node` is left out of the default run because it is slow: `uv run pytest -m node` tests the
  board's scripts with Node.js (pure functions directly, and the page's elements on a small fake
  DOM, `tests/fake_dom.py`) and runs the accessibility audit, which loads the whole page in jsdom
  against a real board server, goes through every view, the detail, the filters and the change
  dialog, and runs axe-core on each. It and the duplication check are skipped until `npm ci` has
  run. The duplication check scans every file of the repository that `.gitignore` does not leave
  out, except the format study's frozen results and draft (`bench/format-study/results/` and
  `proposal/`) and the test fixtures.
- `crash` is left out too: `uv run pytest -m crash` takes a few minutes on one core and under a
  minute on four. It stops every command that writes (each format's `init`, `add`, `mark`, `set`,
  `claim`, `close`, `fmt`, `archive`, `migrate`, its completion and `--recover`) right before each
  filesystem change it makes, with SIGKILL (no cleanup runs) and with Ctrl-C, in a real process.
  After each stop, `doctor` must tell every half-done state from a finished one (there is no
  exception), and the same command run again must end exactly as it does when nothing stops it;
  the commands that only read must write nothing. Run it before changing how a command writes.
  `tests/fixtures/old_migration` is what an older tadu's migrate wrote of a backlog, kept to test
  `--recover` and the completion of an older migration.

The project keeps its own backlog with tadu: see `tadu list --open` in a checkout.

## License

[MIT](https://github.com/syntopica/tadu/blob/main/LICENSE)
