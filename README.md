<p align="center"><img src="https://raw.githubusercontent.com/syntopica/tadu/main/docs/images/hero.png" width="100%" alt="A robot picks up findings that were getting lost in chat windows and turns them into task cards on a board"></p>

<!-- mcp-name: io.github.syntopica/tadu -->

# tadu

**Keep track of the work your coding agents find, finish and leave for later.**

[![PyPI](https://img.shields.io/pypi/v/tadu)](https://pypi.org/project/tadu/)
[![Python](https://img.shields.io/pypi/pyversions/tadu)](https://pypi.org/project/tadu/)
[![Quality](https://github.com/syntopica/tadu/actions/workflows/quality.yml/badge.svg?branch=main)](https://github.com/syntopica/tadu/actions/workflows/quality.yml)
[![License: MIT](https://img.shields.io/pypi/l/tadu)](https://github.com/syntopica/tadu/blob/main/LICENSE)

Your agent is fixing one bug and notices another: a webhook that times out is never sent again. It
mentions it in the chat and goes on. When the session ends, nobody has written it down. A week later
you cannot tell what was finished, what was left half done, or which tests were run.

tadu gives that work a place in your git repository, and tells your agents to use it. They record
what they find and carry on, and the next session, another agent or you can pick it up:

- `tadu next`: what an agent can do now, alone.
- `tadu inbox`: what waits for you, such as a question the agent should not answer by itself.
- `tadu changes`: what was closed, started or added in the last two weeks, and by whom, from the git
  history of one repository or of all of them.

Each task is a small file next to the code, so git keeps its history and you review it in a pull
request. You and your agents share the same tasks through the command line, an MCP server and a
kanban board. Nothing is hosted, and there is no account to create.

<p align="center"><img src="https://raw.githubusercontent.com/syntopica/tadu/main/docs/images/how-it-works.png" width="100%" alt="How tadu works: an agent finds a bug, records it in the repository, an agent or a person picks it up and closes it with evidence, and the next one starts"></p>

## Install

```bash
uv tool install tadu     # or: pipx install tadu
```

It needs Python 3.12 or newer and git, and runs on Linux, macOS and Windows.

## Quick start

In a git repository, create the backlog and add a bug:

```bash
tadu init --write
tadu add --title "Reject duplicate webhook deliveries" --type bug --kind task --priority high --write
```

`tadu init` also writes the instructions for agents, in the first of `AGENTS.override.md`, `AGENTS.md`
and `CLAUDE.md` that you have, or in a new `AGENTS.md`. From there the agent runs the commands. It
takes the task, by the id that `tadu next` shows:

```bash
tadu claim t-67092962 --as agent:claude --write
```

It finds the second bug, records where it came from, and goes on with the first:

```bash
tadu add --title "Retry webhook deliveries that time out" --type bug --kind task \
    --discovered-from t-67092962 --note "A timeout is logged and dropped" --write
```

It closes the first one, saying what changed and how it knows:

```bash
tadu close --id t-67092962 --result "A repeated delivery returns 200 and changes nothing" \
    --evidence "pytest tests/test_webhooks.py passes" --write
```

Commit `.tadu/` with the code. In the next session, the second bug is waiting:

```console
$ tadu next
shop:t-ac440554 [backlog/task] untriaged Retry webhook deliveries that time out

$ tadu changes
tadu changes: 2026-12-13 to 2026-12-27 · 2 changes

Closed (1) · Ana 1
  2026-12-27  Ana  shop:t-67092962  Reject duplicate webhook deliveries

Created (1) · Ana 1
  2026-12-27  Ana  shop:t-ac440554  Retry webhook deliveries that time out
```

<p align="center"><img src="https://raw.githubusercontent.com/syntopica/tadu/main/docs/images/demo.svg" width="100%" alt="A terminal: an agent takes a task with tadu, records a second bug it finds, closes the first with evidence, and the next session finds the second bug waiting"></p>

Without `--write`, a command only shows what it would change. `tadu board` serves the same tasks as a
kanban board on your computer, at the address it prints:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/syntopica/tadu/main/docs/images/board-dark.png">
  <img alt="The tadu board: tasks of three repositories in the columns Backlog, Ready, In progress, Blocked and Done" src="https://raw.githubusercontent.com/syntopica/tadu/main/docs/images/board-light.png">
</picture>

## Connect your agent

The instructions `tadu init` writes are enough for the agents that read that file. The plugins and the
MCP server also give them tools:

| Agent | Set up |
| ----- | ------ |
| Claude Code | `/plugin marketplace add syntopica/tadu`, then `/plugin install tadu@tadu`; or only the tools: `claude mcp add tadu -- tadu mcp --allow write` |
| Codex | `codex plugin marketplace add syntopica/tadu`, then `codex plugin add tadu@tadu` |
| Any MCP client | the command `tadu mcp`, which only reads, or `tadu mcp --allow write` |
| Only the review skill, no hooks | `npx skills add syntopica/tadu --skill tadu-review`, with the `tadu` command installed; it reads the backlog and changes nothing |
| Gemini CLI, Copilot, Cursor | `tadu sync --agent gemini --write` (or `copilot`, `cursor`) |

Then ask for "the pending tasks", or say "work on the backlog alone". A question only you can answer
becomes a decision in `tadu inbox`, and the agent goes on with something else.
[Working with agents](https://github.com/syntopica/tadu/blob/main/docs/agents.md) has the details.

tadu does not watch the agent: a discovery is recorded when the agent follows its instructions.

## What you get

- **A reason for every closed task.** `tadu close` asks for evidence, such as a test or a pull
  request, or for the reason the task was dropped. It cannot tell whether the evidence is true, but
  you can check it.
- **Short answers for agents.** They ask for the next task instead of reading the whole backlog. In
  [one test](https://github.com/syntopica/tadu/blob/main/bench/format-study/REPORT.md) with 600 open
  and 6,000 closed made-up tasks, two agents answered the same nine questions, once each: the one
  searching `TODO.md` and its log found 80% of the answers on average, and the one using tadu all.
- **Fewer merge conflicts.** Each task has its own file, so branches that change different tasks edit
  different files.
- **A checker.** `tadu doctor` finds broken files and missing evidence. Run it in pre-commit or CI.
- **Many repositories, one view.** A workspace reads them together. The board can also serve a team
  with GitHub sign-in, where an edit is proposed as a pull request or an issue by default.

## Why not something else?

- **A `TODO.md`** works well for a short list. Separate files help when branches often edit nearby
  lines, or when the list is too long for an agent to read whole. tadu can also
  [keep a `TODO.md`](https://github.com/syntopica/tadu/blob/main/spec/todo-format-v1.md) and turn it
  into task files later.
- **The agent's own task list** suits the steps of one job. Claude Code can also share a list between
  sessions. tadu keeps the backlog in git, where a teammate or a different agent can use it.
- **GitHub Issues** may be all you need if your team already follows its work there. tadu keeps the
  tasks in the checkout, offline, and changes them in the same commit as the code.
- **[Backlog.md](https://github.com/MrLesk/Backlog.md) and
  [Beads](https://github.com/gastownhall/beads)** solve a similar problem. Backlog.md is stronger at
  reviewing specifications and plans, and Beads at many agents sharing one queue. tadu is about
  looking back: what was finished, the evidence for it, and what waits for you.

[tadu and other tools](https://github.com/syntopica/tadu/blob/main/docs/comparison.md) compares them,
and says when to choose another one.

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
| [tadu and other tools](https://github.com/syntopica/tadu/blob/main/docs/comparison.md) | what else there is, and where tadu is weaker |
| [Changelog](https://github.com/syntopica/tadu/blob/main/CHANGELOG.md) | what changed in each release |

## Contributing

Questions and ideas go to [Discussions](https://github.com/syntopica/tadu/discussions), bugs to
[Issues](https://github.com/syntopica/tadu/issues), and a security problem to the
[private form](https://github.com/syntopica/tadu/security/advisories/new).
[CONTRIBUTING.md](https://github.com/syntopica/tadu/blob/main/CONTRIBUTING.md) says how to run and
check a change.

## License

[MIT](https://github.com/syntopica/tadu/blob/main/LICENSE)
