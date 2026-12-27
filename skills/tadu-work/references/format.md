Copied from spec/todo-format-v1.md; the spec is authoritative.
# tadu format v1

## State legend

Add it to `TODO.md` when absent:

- `[ ]` pending
- `[~]` in progress, partially complete, or implemented but not validated
- `[!]` blocked by a named condition
- `[x]` verified complete
- `[-]` obsolete or superseded by a named replacement

Only a top-level `[x]` or `[-]` item is closed; an indented one is a step of its open parent and stays.

Mark `[~]` as soon as work lands without completion evidence. Keep `[!]` in
`TODO.md` with the exact blocker and the smallest unblock action. Mark `[x]`
only when implementation, validation and intent agree. Use `[-]` only when the
original task is no longer valid, and name why. Merge duplicates and update
stale wording in place. Closed entries do not accumulate in the active backlog.

## `TODO.md` header

```md
# TODO

> Consolidated from the accessible agent conversation history of this
> project. Last reviewed: YYYY-MM-DD. History coverage: Complete | Partial.
>
> States: `[ ]` pending · `[~]` partial or unverified · `[!]` blocked · `[x]`
> verified complete · `[-]` obsolete or superseded. Closed work moves to
> `TODO_LOG.md`.
```

For partial coverage add one short sentence naming what was unavailable. A
backlog started without a history audit, as `tadu init --format 1` writes it, replaces the
first quoted paragraph with one line saying it is the project's active backlog
and claims no coverage. No executive summary. An empty or whitespace-only `TODO.md` does not satisfy the
format and is an error.

## `TODO_LOG.md`

One entry per task or tightly related group, grouped by year and month, in a
single root file:

```md
# TODO Log

> Searchable record of closed project work. Active work lives in `TODO.md`.

<!-- tadu:log v1 since 2026-07-01 -->

## 2026

### 2026-07

- [x] 2026-07-23 — **Backend:** Prevent duplicate message records.
  - Result: Added an idempotent insert boundary.
  - Evidence: `pnpm test -- message-persistence`; commit or PR when available.
  - Files: `src/messages/insertMessage.ts`, `test/message-persistence.test.ts`.

- [-] 2026-07-23 — **Infrastructure:** Replace Redis with PostgreSQL.
  - Resolution: Superseded by the accepted Redis retention decision in ADR-12.
```

The marker line `<!-- tadu:log v1 since YYYY-MM-DD -->` dates the boundary
between legacy and checked history. A repository adopting the format inserts it
once, conventionally after the header, with the adoption date; a new log uses
its creation date. It applies to entries dated on or after that date,
regardless of the order the file keeps them in (newest-first and oldest-first
logs both work): those entries need an `Evidence:` or `Resolution:` line, and a
missing one is an error. Entries dated before it are legacy, kept verbatim and
not checked. Without the marker every dated entry is checked but a missing line
is only a warning, and the checker reports the absent marker; a marker whose
date does not parse is an error and is treated as absent.

An entry runs from its line to the next top-level item (dated or not) or the
next heading, and its `Evidence:` or `Resolution:` label must carry content:
text after the colon, or an indented continuation line right after it. A bare
label, or a label that belongs to another entry or section, does not count. An
empty or whitespace-only `TODO_LOG.md` is a warning.

An `ID:` names one item, which is either open in `TODO.md` or closed in
`TODO_LOG.md`. An open item whose `ID:` is also on a log entry is an error
(`T005`): it is what `tadu close` leaves when it stops after writing the log
entry and before removing the item. Running the same close again finishes it:
the entry already written stays the record and only gains what it lacks. Work
closed by mistake comes back as a new item with a new `ID:`. Two log entries
with the same `ID:` are a warning (`L007`): keep one of them. Items without an
`ID:` are not matched.

Evidence is a test name, command result, commit, PR, issue or report reference,
not a transcript. Treat the log as append-only history: correct material
mistakes with an explicit amendment rather than rewriting past evidence. Archive
only complete old years under `docs/todo-log/YYYY.md` if the file becomes
unwieldy, and never split more granularly than one file per year.
Move entries verbatim, so the tools still trace an archived entry's history back
through the log.

## When a backlog moves to the repository that owns it

The log follows the backlog. A backlog that moves out of a meta repository into
the repository that owns the work leaves its closed history behind, and a
pointer in the old log is not enough: the next reader of the owning repository
searches its own `TODO_LOG.md` before asking, finds nothing, and reopens work
that was closed months ago. Move the history too, verbatim, in one pass, and
leave a dated note in the old log saying where it went.

Verbatim means verbatim. Past entries are evidence, so a migration re-homes them
and adjusts nothing else: heading levels shift to fit the new file's structure
and the prose stays as it was written, even where older entries are prose
sections and newer ones are `- [x]` bullets. Say so in the new log's header
rather than rewriting them into one shape.

## Prettier will not converge on a nested list inside an indented item

A repository whose format gate runs Prettier over Markdown can enter a loop that
looks like a broken hook. Writing a `-` sub-list inside a continuation paragraph
of a `- [ ]` item makes Prettier indent that sub-list further on every run: the
file is rewritten, `--check` still fails, `--write` deepens it again, and no
number of retries converges.

Write the detail as **continuation paragraphs**, not nested bullets. A TODO
entry carrying several findings reads at least as well as prose, and the format
gate passes on the first attempt:

```markdown
- [ ] **The headline claim.** The measurement and where it came from.

  The second finding as its own paragraph, indented two spaces to stay inside
  the item.

  The third, likewise. No `-` bullets at this level.
```

If a nested list already exists and Prettier is looping, restore the file from
the last commit before rewriting - `git checkout <file>` restores from the
**index**, so a mangled version that was already `git add`ed comes straight
back; use `git checkout HEAD -- <file>`.

## `TODO_HISTORY_INDEX.jsonl`

A machine-readable coverage index, not a conversation archive. One current JSON
record per stable `source` + `conversation_id`, sorted by those fields, at the
repository root (in format 2, `.tadu/history-index.jsonl`):

```json
{
  "source": "agent-cli",
  "conversation_id": "019abc...",
  "source_ref": "optional-safe-locator",
  "source_updated_at": "2026-07-23T10:15:00Z",
  "source_fingerprint": "sha256:...",
  "reviewed_through": "final-event-id-or-timestamp",
  "review_status": "complete",
  "reviewed_at": "2026-07-23T11:00:00Z",
  "review_version": 1
}
```

Records are written as one JSON object per line; the block above is expanded
only for readability. `source` and `conversation_id` are non-empty strings,
`review_version` is a positive integer and `review_status` is one of the
statuses below. Records are sorted by `source`, then `conversation_id`.

## Statuses

- `complete` — everything through `reviewed_through` was reviewed and reconciled
- `partial` — only a known range was reviewed
- `inaccessible` — discovered but unreadable
- `irrelevant` — verified not to belong to this project

## Rules

Before parsing conversation content, stream the existing index instead of
loading it into context, inventory conversations by provider-native stable ID,
and compute a cheap fingerprint plus a last-event cursor. Hashing a transcript
to detect change is fine; semantically reparsing it to decide whether it changed
is not.

- Skip `complete` and `irrelevant` records whose fingerprint and
  `review_version` are unchanged.
- For a changed conversation, read only content after `reviewed_through` when
  the format allows reliable incremental reading; otherwise reparse it and
  replace the record.
- Retry `partial` and `inaccessible` records only when their source or access
  condition changed.
- Use a content hash as identity only when the provider exposes no stable
  conversation ID.
- Never store message text, prompts, secrets, absolute private paths or
  extracted findings. `source_ref` must be a safe opaque ID or portable locator.
- Update a record only after its findings are deduplicated and written to
  `TODO.md` or `TODO_LOG.md`. An interrupted batch stays `partial`. Write
  atomically, one record per key.
- `review_version` is the extraction policy, not the run date. Increment it only
  after a material change to what counts as a recoverable task, and never
  backfill `complete` records from aggregate claims such as "404 sessions were
  reviewed" without provable IDs and ranges.

## Second pass

Before finishing, use the index to find skipped ranges, duplicate records,
changed fingerprints and untracked sources; confirm every `complete` record was
written only after reconciliation, and that partial or inaccessible coverage is
still reported honestly.

## Instruction rule block

The maintenance rule lives in the repository's agent instruction file
(`AGENTS.md`, else `CLAUDE.md`) between two marker lines:

```md
<!-- tadu:rule v7 -->
...
<!-- /tadu:rule -->
```

The number in the open marker is the rule block's version, separate from the
format version: v2 adds the closed-entry template and the labels it requires;
v3 adds the `tadu close` command, the instruction to run `tadu doctor .` before
committing, and an install hint; v4 adds item kinds and the `next`, `inbox`,
`urgent`, `add` and `mark` commands, with recording a decision instead of
waiting for one, tells agents to query the backlog instead of reading it whole,
to run `tadu similar` before adding an item, and how to work a task backlog
([format 2](todo-format-v2.md)).
A block older than the current version is a warning until `tadu sync` rewrites
it.

A marker counts only as a whole line, with optional surrounding whitespace, and
never inside a fenced code block (``` or ~~~), so a marker quoted in prose or in
an example is not a marker. A file carries either no markers or exactly one open
marker followed by one close marker; anything else is malformed and tools leave
the file alone. Tools replace only the text between the markers and keep the
file's line endings. A legacy, unmarked section headed "Continuous TODO" ends at
the next Markdown heading of any level, the next line starting with `<!--`, or
the end of the file; replace it only when it holds nothing but the standard
rule.

## Optional item fields (v1)

An open item may carry optional `Key: value` fields. Each is its own
continuation paragraph: indented two spaces, preceded by a blank line, inside
the item. None is required, and a file without them is as valid as before.

```md
- [ ] **Billing:** Reject duplicate webhook deliveries.

  ID: t-55161023-f3a9-43a3-94df-589ca752fa13

  Priority: high

  Assignees: ana, bot

  Due: 2026-11-20

  Labels: billing, reliability

  Queue: ready

  Done when: `pnpm test -- webhook-idempotency` passes and a replayed delivery
  returns 200 without a second row.
```

| Field | Value |
| ----- | ----- |
| `ID` | `t-` followed by a lowercase UUID4, for example `t-55161023-f3a9-43a3-94df-589ca752fa13`. Generated wherever the item is created; it never changes and a copied item gets a new one. |
| `Priority` | `urgent`, `high`, `normal` or `low`. Absent means unprioritized, not normal. |
| `Assignees` | Comma-separated person IDs from the workspace file, at least one. Never an email or a display name. |
| `Due` | A real calendar date written `YYYY-MM-DD`: the deadline. |
| `Check on` | A real calendar date written `YYYY-MM-DD`: when to look at the item again, to follow it up or verify it. Not a deadline. |
| `Not before` | A real calendar date written `YYYY-MM-DD`: the item cannot be started before this day. |
| `Labels` | Comma-separated lowercase slugs: letters and digits, with hyphens after the first character. |
| `Queue` | `backlog` or `ready`, default `backlog`. Only an item in state `[ ]` is affected. |
| `Kind` | `task`, `decision`, `waiting` or `later`: what the next move on the item is, described under Item kinds. Absent means unclassified, not task. |
| `Estimate` | A positive whole number of minutes, 1 to 9 digits. Parsed, not shown. |

Rules:

- Field names are matched exactly, on a line indented exactly two spaces that
  follows a blank line, inside the item's span and never inside a code fence. A
  line that follows text without a blank line is not a field.
- Any other `Key: value` paragraph, including `Done when:` and `Depends on:`, is
  ordinary text and is kept untouched.
- A field whose value does not match the table, or that appears a second time,
  is ignored and `doctor` reports it as `F001`; only the first occurrence of a
  name is considered. Fields never produce errors, so adopting them cannot fail a gate.
- `F002` is a warning for an `ID:` used by more than one open item of the same
  `TODO.md`.
- `F003` is a warning for a line of an open item that has a field name, exactly
  two spaces of indent and a colon, but is not read as a field: either it
  follows text without a blank line, or its value is empty.
- `F004` is a warning for fields of an open item that contradict each other or
  its state: `Not before:` or `Check on:` after `Due:`, an item in progress
  (`[~]`) whose `Not before:` is still ahead or whose `Kind:` is `later`, and
  `Queue: ready` on a `waiting` or `later` item. A blocked item (`[!]`) may be
  of any kind, so its state never contradicts a kind.
- The title of an item is the text after its marker (and after the date of a log
  entry) joined with the lines that follow it in the same paragraph, each
  stripped and separated by a single space. The paragraph stops at the first
  line that is blank, not indented, inside a code fence, a nested list item
  (`- `, `* `, `+ ` or a number followed by `.` or `)` and a space) or
  a field line (a field name, a colon, then nothing or whitespace and text).
- An item without an `ID:` still gets a key for `list` and `show`: `k-` and 16
  hex digits derived from its repository, file, title and the number of earlier
  items with the same title. It is flagged unstable, because it changes when
  the title does.

## Item kinds

`Kind:` tells apart the items you can act on from those you cannot act on
yet. It is independent of the state marker: it does not change the item's
state or column, and an item of any kind can be `[ ]`, `[~]` or `[!]`. An item
without `Kind:` is unclassified: tools never guess a kind from its text, and
`--kind unclassified` lists the items still to sort.

| Kind | The item is | Write in it | It closes when |
| ---- | ----------- | ----------- | -------------- |
| `task` | work you can do yourself | what to do and how to check it | the work is done and validated |
| `decision` | a choice that must be made before work can go on | the options, and who decides in `Assignees:` when known | the choice is made; the entry's `Result:` states it and `Evidence:` says where it is recorded |
| `waiting` | something another person or organization owes | who owes what, and since when | it arrives, or you stop waiting (`[-]` with the reason) |
| `later` | not actionable now, kept to look at again | what to check and what would make it actionable | it becomes work, or it no longer matters (`[-]`) |

Three dates keep their own meaning on any kind. `Due:` is the deadline.
`Check on:` is when to look at the item again: to chase a `waiting` item, to
revisit a `later` one, or to verify a task. `Not before:` is the day before
which the item cannot be started; until then the tools that pick work leave it
out. `--check-before` lists what has a check date before a day.

```md
- [ ] **Shipping:** Choose between the carrier's REST and SOAP APIs.

  Kind: decision

  Assignees: ana

- [!] **Shipping:** Carrier sends the production API key (asked 2026-11-02).

  Kind: waiting

  Check on: 2026-11-09

  Due: 2026-11-20

- [ ] **Billing:** Check whether the retry volume has dropped after the fix.

  Kind: later

  Check on: 2026-12-01

- [ ] **Billing:** Move the invoices to the new VAT rate.

  Kind: task

  Not before: 2027-01-01
```

When a `later` item becomes actionable, or a decision turns into the work it
chose, change its `Kind:` to `task` or remove the line instead of adding a
second item. Work that a `decision` or `waiting` item holds up stays a `task`
marked `[!]`, naming that item as its blocker; a `waiting` item may itself be
`[!]` when nothing can move until it arrives.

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
  default `.`: the directory holding `TODO.md`, relative to the checkout and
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

| State | Column |
| ----- | ------ |
| `[ ]` without `Queue: ready` | `backlog` |
| `[ ]` with `Queue: ready` | `ready` |
| `[~]` | `in_progress` |
| `[!]` | `blocked` |
| `[x]` entry of `TODO_LOG.md` | `done` |
| `[-]` entry of `TODO_LOG.md` | `cancelled` |

Closed entries are read from `TODO_LOG.md` and the years archived under
`docs/todo-log/YYYY.md` beside it, only when dated within the last 14 days by
default and not before the log marker, which applies to the archived years too.
Cancelled cards are hidden unless asked for.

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
