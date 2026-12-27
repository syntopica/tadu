# tadu

**A task backlog that lives in your git repository, for people and coding agents.**

[![PyPI](https://img.shields.io/pypi/v/tadu)](https://pypi.org/project/tadu/)
[![Python](https://img.shields.io/pypi/pyversions/tadu)](https://pypi.org/project/tadu/)
[![Quality](https://github.com/syntopica/tadu/actions/workflows/quality.yml/badge.svg?branch=main)](https://github.com/syntopica/tadu/actions/workflows/quality.yml)
[![License: MIT](https://img.shields.io/pypi/l/tadu)](https://github.com/syntopica/tadu/blob/main/LICENSE)

Each task is a small file next to the code. Agents take work from it with a command or an MCP tool,
you follow it on a kanban board, and a task is closed only with proof that it is done. There is no
server and no account: git keeps the tasks, their history and who changed them.

## Install

```bash
uv tool install tadu     # or: pipx install tadu
```

It needs Python 3.12 or newer and git, and runs on Linux, macOS and Windows.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/syntopica/tadu/main/docs/images/board-dark.png">
  <img alt="The tadu board: tasks of three repositories in the columns Backlog, Ready, In progress, Blocked and Done" src="https://raw.githubusercontent.com/syntopica/tadu/main/docs/images/board-light.png">
</picture>

## Quick start

In a git repository:

```console
$ tadu init --write
AGENTS.md: wrote the rule block that tells coding agents how to use tadu
.tadu/tadu.json: created
next: tadu add --title "What to do first" --write

$ tadu add --title "Reject duplicate webhook deliveries" --type bug --kind task --priority high --write
$ tadu add --title "Ask for a phone number at guest checkout?" --kind decision --write

$ tadu next                 # what an agent can do now, alone
shop:t-7db6908f [backlog/task] high Reject duplicate webhook deliveries

$ tadu inbox                # what waits for a person
Decide: choices a person must make
shop:t-c4912b69 [backlog/decision] - Ask for a phone number at guest checkout?

$ tadu close --match "duplicate webhook" --result "A repeated delivery returns 200 and changes nothing" \
    --evidence "pytest tests/test_webhooks.py passes" --write
tadu close: closed t-7db6908f as done -> .tadu/closed/t-7db6908f-238e-46cb-a857-ca15bc00453c.json

$ tadu doctor .             # check the backlog; run it on every commit
$ tadu board                # the page above, on your computer
```

Without `--write`, a command only shows what it would change. Commit `.tadu/` like any other file.

## Connect your agent

`tadu init` writes the instructions most agents already read, in `AGENTS.md`. That is enough to
start. You can also give the agent tools:

| Agent | Set up |
| ----- | ------ |
| Claude Code | `/plugin marketplace add syntopica/tadu`, then `/plugin install tadu@tadu`; or only the tools: `claude mcp add tadu -- tadu mcp --allow write` |
| Codex | `codex plugin marketplace add syntopica/tadu`, then `codex plugin add tadu@tadu` |
| Any MCP client | the command `tadu mcp`, which only reads, or `tadu mcp --allow write` |
| Gemini CLI, Copilot, Cursor | `tadu sync --agent gemini --write` (or `copilot`, `cursor`) |

Then ask for "the pending tasks", or say "work on the backlog alone". The agent takes tasks from
`tadu next`. A question only you can answer becomes a decision in `tadu inbox`, and the agent goes on
with something else. See [Working with agents](https://github.com/syntopica/tadu/blob/main/docs/agents.md).

## Why tadu

- **Plain files.** One JSON file per task, reviewed in pull requests like code. Agents on parallel
  branches add and close tasks without merge conflicts.
- **Closed means proven.** Closing asks for evidence, such as a test, a command or a pull request.
  `tadu doctor` fails the commit when the proof is missing or a file is broken.
- **Short answers for agents.** They query the backlog (`next`, `inbox`, `list`, `similar`)
  instead of reading all of it into their context.
- **History from git.** `tadu show ID --history` tells the story of a task, and `tadu changes` what
  was closed, started or reopened in a sprint, and by whom.
- **Many repositories, one view.** A workspace reads them together. The board shows them to you
  or, with GitHub sign-in, to a team where each person sees the repositories they can read.
- **Safe to automate.** Every write is a dry run first, is checked before it is saved, and can be
  finished by running it again if it was stopped halfway.

## A task

```json
{
  "tadu": 2,
  "id": "t-7db6908f-238e-46cb-a857-ca15bc00453c",
  "title": "Reject duplicate webhook deliveries",
  "state": "done",
  "category": "general",
  "type": "bug",
  "priority": "high",
  "kind": "task",
  "created": "2026-12-27",
  "closed": "2026-12-27",
  "result": "A repeated delivery returns 200 and changes nothing",
  "evidence": [
    "pytest tests/test_webhooks.py passes"
  ]
}
```

- **State**: `pending`, `in_progress`, `blocked`, `done` or `cancelled`.
- **Kind** says who can act: `task` (work to do), `decision` (a choice a person must make), `waiting`
  (someone else owes something) or `later` (not now).
- **Dates**: `due` is the deadline, `check_on` the day to look again, `defer_until` the first day it
  can start.
- **Relations** such as `blocked_by` and `parent`, notes, acceptance criteria, labels, milestones
  and more are in the [format](https://github.com/syntopica/tadu/blob/main/spec/todo-format-v2.md).

tadu also works with a backlog in `TODO.md` and `TODO_LOG.md`, its first format: start one with
`tadu init --format 1`, or turn it into task files with `tadu migrate`.

## Commands

| | |
| - | - |
| **Set up** | `init`, `sync` (the agent instructions), `migrate` |
| **Read** | `next`, `inbox`, `urgent`, `ready`, `list`, `show`, `similar`, `changes`, `prime`, `feed` |
| **Change** | `add`, `claim`, `set`, `mark`, `close`, `reopen`, `move` |
| **Check and tidy** | `doctor`, `fmt`, `archive` |
| **Show and connect** | `board`, `mcp`, `hook` |
| **Other sources** | `adopt`, `settle`, `release`: link a task to the item it came from, such as an email |
| **Records** | `fact`, `check`, `finding`, `assessment`: what is known, with its source |

`tadu COMMAND --help` explains each one. Reading commands take `--json`, and most commands take
several repositories or `--workspace DIR`. The
[command reference](https://github.com/syntopica/tadu/blob/main/docs/commands.md) has every option.

## Documentation

| | |
| - | - |
| [Guides](https://github.com/syntopica/tadu/blob/main/docs/guides.md) | letting an agent work alone, retros, a personal backlog, checking every commit, settings, installing pinned by hash |
| [Working with agents](https://github.com/syntopica/tadu/blob/main/docs/agents.md) | the instructions, the MCP server, the plugins, hooks and skills |
| [Workspaces and the board](https://github.com/syntopica/tadu/blob/main/docs/workspace-and-board.md) | several repositories as one backlog, the board, config files |
| [A board for a team](https://github.com/syntopica/tadu/blob/main/docs/team-board.md) | GitHub sign-in, https, security, troubleshooting |
| [Checking a backlog](https://github.com/syntopica/tadu/blob/main/docs/doctor.md) | `tadu doctor`, pre-commit, CI, every finding code |
| [Facts, checks, findings and assessments](https://github.com/syntopica/tadu/blob/main/docs/records.md) | recording what is known, and proving it |
| [Command reference](https://github.com/syntopica/tadu/blob/main/docs/commands.md) | every command, option, exit status and environment variable |
| [What stays stable](https://github.com/syntopica/tadu/blob/main/docs/stability.md) | what a 1.x release will not break, and how something is retired |
| Formats | [task files](https://github.com/syntopica/tadu/blob/main/spec/todo-format-v2.md), [`TODO.md`](https://github.com/syntopica/tadu/blob/main/spec/todo-format-v1.md), [facts](https://github.com/syntopica/tadu/blob/main/spec/facts-format.md), and [the measurements behind them](https://github.com/syntopica/tadu/blob/main/bench/format-study/REPORT.md) |
| [Changelog](https://github.com/syntopica/tadu/blob/main/CHANGELOG.md) | what changed in each release |

## Contributing

Questions and ideas go to [Discussions](https://github.com/syntopica/tadu/discussions), bugs to
[Issues](https://github.com/syntopica/tadu/issues), and a security problem to the
[private form](https://github.com/syntopica/tadu/security/advisories/new).
[CONTRIBUTING.md](https://github.com/syntopica/tadu/blob/main/CONTRIBUTING.md) says how to run and
check a change.

## License

[MIT](https://github.com/syntopica/tadu/blob/main/LICENSE)
