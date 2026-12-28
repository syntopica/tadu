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

## Workspaces, config files and JSON output

They are the same for both formats: see [`shared-format.md`](shared-format.md).
