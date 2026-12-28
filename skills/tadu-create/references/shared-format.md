Copied from spec/shared-format.md; the spec is authoritative.
# tadu shared format: workspaces, config files and JSON output

What holds for a backlog in either format: a `TODO.md`
([format 1](todo-format-v1.md)) or one file per task
([format 2](todo-format-v2.md)).

- [Workspaces](#workspaces): several repositories read as one backlog
- [Config files](#config-files): options a command line leaves out
- [Columns](#columns): where a card stands
- [`tadu list --json`](#tadu-list---json): the keys of a card

## Workspaces

A workspace is a directory with a shared `tadu-workspace.toml` and, beside it,
an untracked `tadu-workspace.local.toml`. Both are TOML and both start with
`version = 1`; any other version is an error. Together they let several
repositories be read as one backlog.

```toml
version = 1

[[repository]]
key = "shop"
remote = "https://github.com/acme/shop"
backlog = "."

[[project]]
key = "storefront"
name = "Storefront"
repositories = ["shop"]
roles = { client = ["acme"], agency = ["studio"] }

[[organization]]
id = "acme"
name = "Acme"

[[organization]]
id = "studio"
name = "Studio"

[[person]]
id = "ana"
name = "Ana"
organization = "studio"
github = "ana-studio"
```

- `[[repository]]`: `key` is required and unique. `remote` is optional and is
  used to link a card to its line on a known forge. `github_id` is optional, a
  whole number above 0: the GitHub id of the repository its remote names; a board
  that signs in with GitHub hides the repository when GitHub gives its remote
  another id. `backlog` is optional,
  default `.`: the directory holding `TODO.md` or `.tadu/`, relative to the checkout and
  without `..`, so a monorepo can register a nested backlog as its own entry.
  `access` is optional, default `admin`: the most a tool may do to the
  repository through the workspace, `read`, `write` (change items) or `admin`
  (also rewrite the whole backlog); any other value is an error.
  `proposals` is optional, default `pr`: how a board that signs in with GitHub
  hands a change to a repository its user can push to, `pr`, `merge` or
  `direct`; any other value is an error. `branch` is optional text: the branch
  those changes target, by default the repository's GitHub default branch.
- `[[project]]`: `key` is required; `name` defaults to the key; `repositories`
  lists repository keys, all of which must exist, and a repository belongs to at
  most one project. `roles` is an inline table from a role name (any string) to
  a list of organization IDs, all of which must exist.
- `[[organization]]`: `id` and `name`, both required; IDs are unique.
- `[[person]]`: `id` and `name` are required, `organization` is optional and
  must name an organization; IDs are unique. `github` is optional: the person's
  GitHub login (letters, digits and single inner hyphens, at most 39
  characters), unique regardless of case. A board that signs people in with
  GitHub takes the person with the signed-in login as `me`.
- `[[view]]`: a saved filter set. `name` is required and unique; the optional
  `project`, `org`, `role`, `assignee`, `column`, `priority`, `kind`, `label`,
  `due_before` and `check_before` (TOML dates), `include_cancelled` and `open` (booleans) are the
  criteria of the `tadu list` filters of the same names. `project`, `org` and
  `assignee` must name a project, organization or person of the workspace, and
  `column`, `priority` and `kind` take the values the flags accept. Any other key is an
  error.

```toml
[[view]]
name = "my-urgent"
assignee = "ana"
priority = "urgent"
```

```toml
version = 1
me = "ana"
editor_url = "vscode://file/{path}:{line}"

[paths]
shop = "../shop"
```

- `me` is optional and must be a person of the workspace. `editor_url` is an
  optional template where `{path}` and `{line}` are replaced. Both are
  top-level keys, before any table.
- `[paths]` maps a repository key to its checkout, relative to the workspace
  directory or absolute. A leading `~` expands to the home directory, and every
  path is resolved, so `..` segments are normalised. Every key must be a repository of the workspace. A
  repository without a path is reported, not fatal. A missing local file is the
  same as an empty one.

In either file, an unknown top-level key or table is an error naming it: the
workspace file allows `version`, `repository`, `project`, `organization`,
`person` and `view`; the local file allows `version`, `me`, `editor_url`, `paths`
and the option tables of a config file (see [Config files](#config-files)), which
give the commands run on the workspace their options.

A board that signs in with GitHub also keeps `tadu-workspace.github-ids.json`
in the workspace directory: `{"version": 1, "github_ids": {"<repository key>":
<id>}}`, keys sorted, written by the board as it first sees each repository. Any
other shape is an error.
It also keeps `tadu-workspace.sessions.json`, its signed-in sessions, each
GitHub token sealed by the person's session cookie; like the local file it is
per machine and not meant to be committed.

A malformed workspace is an error. Problems reading or parsing either file
stop at the first one found. A workspace file that parses but names an unknown
repository, organization or person, or repeats a key or ID, reports every such
cross-reference problem together in one error.

## Config files

A config file gives commands the options their command line leaves out. The
user's file is TOML, starts with `version = 1`, and holds only `[defaults]` and
tables named after commands; a workspace's local file holds the same tables
beside its own keys.

```toml
version = 1

[defaults]
workspace = "~/work/acme-workspace"

[board]
auth = "github"
public_url = "https://example.com/tadu"
port = 8123
```

- A table's keys are the command's long options with `_` for `-`. The tables
  and their keys: `doctor` (`workspace`, `json`), `sync` (`file`), `init`
  (`file`, `format`), `list` (`workspace`, `done_days`, `view`, `json`, `sort`,
  `limit`), `show` (`workspace`, `done_days`, `json`), `ready` (`workspace`,
  `json`, `limit`), `next` and `inbox` (`workspace`, `json`), `urgent`
  (`workspace`, `json`, `days`), `prime` (`workspace`), `similar` (`workspace`,
  `limit`), `feed` (`workspace`, `done_days`), `board` (`workspace`, `host`, `port`,
  `done_days`, `auth`, `public_url`, `sign_in_limit`, `proxy_hops`,
  `idle_timeout`) and `mcp`
  (`workspace`). `[defaults]` takes any of them and gives it to every command
  that has it. Any other table or key is an error naming it.
- `json` takes a boolean; every other key a string or an integer, read as the
  flag reads its argument, so it is held to the same rules and choices.
- A `workspace` is resolved against the directory of the file that gives it,
  after a leading `~` expands; the local file cannot give one.
- An option takes the first value of: the command line, the local file of the
  command's workspace (its command table, then `[defaults]`), the user's file
  (the same), the option's built-in default. The workspace is the command
  line's, else the user's file's. A command that reads repository paths drops
  a workspace the user's file gives, and a view with it, when the command line
  names paths or when the current directory holds a `TODO.md` or a
  `.tadu/tadu.json` (its default path); `doctor` and `board` have no default
  path and keep it. `--no-config` reads no table of either file.

## Columns

A card's column follows its state:

| Column | Format 1 | Format 2 `state` |
| ------ | -------- | ---------------- |
| `backlog` | `[ ]` without `Queue: ready` | `pending` without `queue` `ready` |
| `ready` | `[ ]` with `Queue: ready` | `pending` with `queue` `ready` |
| `in_progress` | `[~]` | `in_progress` |
| `blocked` | `[!]` | `blocked` |
| `done` | `[x]` entry of `TODO_LOG.md` | `done` |
| `cancelled` | `[-]` entry of `TODO_LOG.md` | `cancelled` |

Closed items are read only when dated within the last 14 days by default. Format
1 reads them from `TODO_LOG.md` and the years archived under
`docs/todo-log/YYYY.md` beside it, and not from before the log marker, which
applies to the archived years too; format 2 reads them from `.tadu/closed/` and
`.tadu/archive/`. Cancelled cards are hidden unless asked for.

## `tadu list --json`

`tadu list` prints one line per card, or with `--json` one JSON object per line
with these keys (a later release may add others):

| Key | Content |
| --- | ------- |
| `key` | the `ID:` value, else the derived `k-` key |
| `stable` | `true` when the key is an `ID:` |
| `repository` | the repository key, or the directory name for a plain path |
| `path` | the file, relative to the repository |
| `line`, `end_line` | first line of the item and end of its span |
| `state` | `pending`, `in_progress`, `blocked`, `done` or `cancelled` |
| `column` | one of the columns above |
| `title`, `text` | the first paragraph without its marker, and the full item text |
| `day` | the date before the title, or `null` |
| `priority`, `due`, `check_on`, `defer_until`, `estimate` | the field value, or `null`; `defer_until` is `Not before:`; format 2 also has the priority `untriaged` |
| `queue` | `backlog` or `ready`, `backlog` when absent |
| `kind` | `task`, `decision`, `waiting` or `later`, `null` when absent (unclassified) |
| `assignees`, `labels` | lists |
| `category` | format 1: the `**Category:**` prefix as a slug; format 2: the `category` field; or `null` |
| `type`, `milestone`, `started` | format 2 field values, or `null` |
| `relations` | format 2: a list of `{"kind": ..., "key": ...}` such as `blocked_by` |
| `project` | the project key, or `null` |
| `organizations` | a list of `{"role": ..., "org": ...}` |
| `problems` | a list of `{"line": ..., "message": ...}`, lines 1-based |
| `editor_url`, `remote_url` | a link to the line, or `null` |

Filters: `--project`, `--org`, `--role`, `--assignee`, `--column`, `--priority`,
`--kind` (a kind or `unclassified`), `--label`, `--due-before`, `--check-before`
and `--include-cancelled`; queries: `--category`, `--type`, `--milestone`,
`--text`, `--due-within`, `--overdue`, `--min-priority`, `--open` and `--history`;
`--sort`, `--limit` (default 100) and `--offset`, with a note on standard error
when more items match. `--workspace DIR` replaces
the repository roots; giving both exits 2. `--view NAME` starts from the workspace's saved
view of that name, and every filter flag given beside it replaces the view's
criterion; it needs `--workspace`, and an unknown name exits 2.
