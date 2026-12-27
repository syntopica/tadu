# What stays stable in 1.x

tadu follows [semantic versioning](https://semver.org). A script, an agent or a CI job that relies
only on the first list keeps working with every later 1.x release.

## Stable

- **Commands and options**: their names, what they mean and their defaults, and the `TADU_*`
  environment variables of the [command reference](commands.md).
- **Exit statuses**: `0`, `1` and `2`, as each command documents them. A command that exits `2` has
  written nothing, with the exceptions the [command reference](commands.md#conventions) names.
- **JSON output** (`--json`): the keys, the type of their values, what they mean and
  [how it is framed](#how-json-is-framed).
- **Task format 2** ([spec](../spec/todo-format-v2.md)) and **facts format 1**
  ([spec](../spec/facts-format.md)): files any 1.x release writes are read by every later one.
- **Workspace and config files** with `version = 1`
  ([workspace](workspace-and-board.md), [config](workspace-and-board.md#config-files)).
- **MCP tools**: their names, their arguments and the access level (`--allow`) each needs.
- **Providers** ([sources](workspace-and-board.md#sources)): version 1 of the protocol tadu speaks with a
  provider's program, the `[providers]` table that names it, and version 1 of the files in `source-links/`.
- **Finding codes** of [`doctor`](doctor.md#finding-codes): a code keeps its meaning and is never
  given to another problem.

A minor release can add to any of these: a command, an option, a JSON key, an optional field of a
task, a tool, a finding code. So ignore the JSON keys you do not know. A new check of something the
specs already forbid can be an error; any other new check starts as a warning, and warnings do not
change `doctor`'s exit status.

### How JSON is framed

- **One object per line**, and nothing when nothing is found: `list`, `ready`, `next`, `inbox`, `urgent`,
  `similar`, `changes`, `doctor`, `settle`, and `feed`, which always prints JSON.
- **One object**: `show`, with `--history` too, `adopt`, `release`, and `assessment list`, whose keys are `groups` (the size of
  each) and `records`.
- **One array**: `fact list`, `check list` and `finding list`.

## Not stable

These can change in any release:

- the text written for people: messages (`message` in `doctor --json` too), notes, help, the layout of lines without `--json`, and
  the order and score of what `similar` finds;
- the board's page and its HTTP calls;
- the Python modules: tadu is a command, not a library;
- the text of the rule block that `tadu sync` writes, and of the skills and hooks;
- the item cache and the state directory, which tadu rebuilds or finishes by itself.

## How something is retired

1. A minor release marks it as deprecated: the [changelog](../CHANGELOG.md) and the documentation
   name what replaces it. It keeps working.
2. Only the next major release can remove it, and never in the same release that deprecated it.

A security problem that cannot be fixed otherwise is the one exception, and the changelog says so.
A minor release can stop supporting a Python version that no longer gets security fixes.

## Format 1

A `TODO.md` backlog ([format 1](../spec/todo-format-v1.md)) can be read and written during all of
1.x. It gets fixes and no new features: those go to task files. `tadu migrate` converts a backlog,
and `tadu init` starts a `TODO.md` only with `--format 1`.
