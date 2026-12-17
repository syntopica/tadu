# tadu facts format v1: verified facts in a git checkout

A fact collection stores claims that were checked against evidence, one JSON file per fact.
A verified fact is sealed: any later change to it is an error, and a correction is a new fact that
supersedes it. The envelope version is `2`, the same as [format v2](todo-format-v2.md) tasks, whose
rules for one file per record, canonical bytes, dry runs and unknown keys carry over. The
machine-readable schemas are [`fact.v1.schema.json`](fact.v1.schema.json) and
[`fact-collection.v1.schema.json`](fact-collection.v1.schema.json); they cover structure only.
History, evidence and manifest-dependent typing are checked by `tadu doctor`. Seal test vectors are
in [`fact-seal-vectors.json`](fact-seal-vectors.json).

A repository that holds no collection is read and written exactly as before.

## Collections

A collection is a directory holding a manifest named `tadu-facts.json`. Every file with that name
is a manifest, so a damaged one is reported (K001) instead of being skipped. Discovery runs once
per git checkout root over `git ls-files --cached --others --exclude-standard`, so a new collection
is found before its first commit. A repository that is not under git has no collections, because
sealing needs history. A collection may not sit inside `todo/`, inside another collection, or
contain a task backlog (K002).

```
facts/
  tadu-facts.json         the manifest
  open/<id>.json          claimed facts
  closed/<id>.json        verified, refuted and dropped facts
```

The file name is the fact id. Facts are never archived and never read through a date cutoff.

```json
{
  "tadu": 2,
  "record": "fact",
  "name": "Example matter",
  "topics": { "housing": "Housing", "debts": "Debts" },
  "predicates": {
    "letter-received": { "value": "date" },
    "outstanding-balance": { "value": "money", "stale_after_days": 30 }
  },
  "claimed_stale_after_days": 14,
  "evidence_roots": { "archive": "~/archive" },
  "scan": ["reports/**/*.md", "archive:dossier/**/*.md"],
  "scan_exclude": ["reports/old/**"]
}
```

| key | meaning |
|---|---|
| `tadu` | `2`. A larger number stops every fact command on the collection with a message to upgrade. |
| `record` | `fact` |
| `name` | display name; defaults to the directory name |
| `topics` | required; slug to display name |
| `predicates` | required; name to `{value, values?, stale_after_days?}`. `value` is `bool`, `date`, `money`, `number`, `text` or `enum` (which needs `values`, a list of strings). A fact must use a declared predicate. A predicate's type may not change once a verified fact uses it (K003). |
| `claimed_stale_after_days` | default 14; the V014 threshold |
| `evidence_roots` | name to directory; `~` expands. An evidence path resolves inside its root, symlinks included; one that escapes it is V020. |
| `scan`, `scan_exclude` | globs of the documents read for citations and tripwires. A plain glob is relative to the checkout root and matches what git lists there. `<root>:<glob>` is relative to that evidence root and matches any file under it, ignored by git or outside the checkout; the root must be declared (K001), the walk does not enter symlinked folders, and a file whose target leaves the root is skipped. A `scan_exclude` entry applies to the entries of the same root. A root missing on this machine matches nothing. |

Any other key is K001, except `x-` keys.

## A fact file

```json
{
  "tadu": 2,
  "id": "f-3b1e6a52-9c0d-4e7f-8a11-6d2c4b7e9f01",
  "record": "fact",
  "title": "The authority's letter was received",
  "state": "verified",
  "topic": "housing",
  "subject": "home",
  "predicate": "letter-received",
  "value": "2026-03-14",
  "as_of": "2026-03-14",
  "statement": ["The authority's letter was notified on 2026-03-14."],
  "sources": [
    {
      "kind": "document",
      "root": "archive",
      "path": "home/letter-2026-03-14.pdf",
      "sha256": "9f2c...",
      "page": 1,
      "quote": "notified on 14 March 2026",
      "checks": { "hash": "ok", "quote": "found" }
    }
  ],
  "tripwires": ["(awaiting|pending|waiting for|still expect).{0,80}(letter|report)|(letter|report).{0,80}(pending|awaited)"],
  "created": "2026-12-12",
  "created_by": "agent:claude",
  "verified": "2026-12-12",
  "verified_by": "owner",
  "seal": "sha256:..."
}
```

| key | value | required | meaning |
|---|---|---|---|
| `tadu` | `2` | yes | envelope version |
| `id` | `f-` and a lowercase UUID4 | yes | equals the file name |
| `record` | `fact` | yes | the record type |
| `title` | one line | yes | human summary |
| `state` | `claimed` `verified` `refuted` `dropped` | yes | lifecycle |
| `topic` | declared slug | yes | grouping |
| `subject` | slug | yes | what the fact is about |
| `predicate` | declared slug | yes | which property of the subject |
| `value` | typed by the predicate, or `null` for a retraction | yes | `money` is `{"amount": "1234.56", "currency": "EUR"}`; `number` is a decimal string; `bool` is JSON `true` or `false`; `date` is `YYYY-MM-DD`; JSON floats are refused |
| `as_of` | date | yes | the day the sources state the value for |
| `review_after` | date | | overrides `as_of` plus `stale_after_days` |
| `statement` | non-empty list of lines | yes | the claim in words, any language |
| `sources` | list of objects | verified, refuted | the evidence |
| `supersedes` | fact id | | the current verified fact this one replaces |
| `related` | fact ids | | same subject, no order |
| `tripwires` | regexes | | sentences this fact rules out, for the document scan |
| `notes`, `links` | lists of strings | | context; tasks, threads, documents |
| `created`, `created_by` | date, person or `agent:<name>` | yes | set by `add` |
| `verified`, `verified_by` | date, person | verified | `verified_by` is never `agent:<name>`; it is declared attribution, and a tool cannot tell a person from an agent that types a person's name |
| `seal` | `sha256:` and 64 hex digits | verified | over the normal form (Sealing) |
| `closed` | date | refuted, dropped | |
| `resolution` | one line | refuted, dropped | why |
| `x-...` | anything | | team extensions, kept untouched |

Unknown keys are kept. A claimed fact holds none of `verified`, `verified_by`, `seal`, `closed`,
`resolution`.

**Form.** The same fact always gives the same bytes: keys in the order of the table, other keys
sorted, `x-` keys last, two-space indent, UTF-8 without escaping, final newline. Empty values
(`""`, `[]`, `null`) are dropped, except `value`, whose `null` is a retraction. A file in any
other layout is V003.

### Sources

Each source is an object with a `kind` and the fields of that kind. Date fields are `YYYY-MM-DD`.

| kind | required | optional |
|---|---|---|
| `document` | `path`, `sha256`, `quote` | `root`, `page`, `reference` (an official verification code), `issuer` |
| `statute` | `citation`, `article`, `version_date` | `url`, `quote` |
| `ruling` | `court`, `date`, and `ecli` or `number` | `paragraph`, `root`, `path`, `sha256`, `quote` |
| `url` | `url`, `retrieved`, `quote` | |
| `message` | `channel` (`mail` or `chat`), `id`, `date`, `from`, `quote` | |
| `attestation` | `by`, `date`, `quote` | |

`attestation` is the weakest kind; listings mark a fact that rests on one.

`checks` is written by tadu, never by hand, on a `document` source and on a `ruling` source that
has `path` and `sha256`: `{"hash": "ok", "quote": "found" | "found-on-page" | "unchecked",
"reason": "..."}`. `reason` explains `unchecked`. A verified fact has `checks` on every such source.

**Quote checks.** A whitespace-normalised, case-insensitive substring search in the file's text.
The text is read directly for `.md`, `.txt`, `.eml`, `.html`, `.json` and `.csv`, and through
`pdftotext` for a PDF (`-f` and `-l` on the stated page when `page` is set). An image, a PDF
without a text layer and a missing `pdftotext` give `unchecked` (V010), never a silent pass. A
checkable quote that is not found, on the stated page when one is given, refuses verification
(V019).

## States and transitions

- `claimed` needs the required keys; sources may be added while claimed.
- `verified` needs at least one source, `verified`, `verified_by` and `seal`, and `checks` on every
  `document` source. At verification every `document` must exist inside its root and match its
  `sha256`; a missing file or root refuses verification.
- **Verification is by a person.** A quote found in a file proves the words occur, not that they
  establish the subject, predicate, value and date. So `verified_by` is a person id, never
  `agent:<name>`. An agent prepares a claimed fact, attaches sources and runs `tadu fact check`; a
  person reads the statement, the quotes and the results and verifies. `--by` (alias `--as`) on
  `add` and `verify` is declared attribution: tadu cannot authenticate who ran the command.
- `refuted` (shown false) needs `sources`, `closed` and `resolution`. `dropped` (no longer
  relevant, never established) needs `closed` and `resolution`. Neither takes a `--by`.
- `supersedes` must name a verified fact of the same collection, subject and predicate that is
  current when the successor is verified; the check runs under the collection's write lock. Two
  verified successors of one fact are a fork (V011).
- **Retraction.** A verified fact that turns out wrong, or stops applying, with no replacement, is
  superseded by a verified fact whose `value` is `null`. `null` is allowed only with `supersedes`
  and sources. A current retraction is listed as `retracted`, never goes stale, may be cited, and
  may itself be superseded by a later verified value, which restores the predicate.
- **Computed, never stored.** *Superseded*: some verified fact supersedes it. *Current*: verified
  and not superseded. *Retracted*: current with a `null` value. *Stale*: current, not a retraction,
  and today is past `review_after`, or `as_of` plus the predicate's `stale_after_days`. Each
  `subject` and `predicate` of a collection has at most one current fact (V012).
- **Transitions** happen only through `verify`, `refute` and `drop`, all from `claimed`. Closed
  facts never change state.
- **`set`** works on claimed facts only and may change `title`, `topic`, `subject`, `predicate`,
  `value`, `as_of`, `review_after`, `statement`, `supersedes`, `related`, `tripwires`, `notes` and
  `links`. An empty `key=` clears an optional key; a required key cannot be cleared. Sources change
  only through `fact source`.
- **Moves.** Closing writes the destination with exclusive creation, then removes the source. A
  fact in both `open/` and `closed/` is an interrupted close (V018); running the same closing
  command again finishes it and changes nothing else.

## Sealing

`seal` is `sha256:` and the hex SHA-256 over a normal form, not over file bytes: the parsed JSON
object without `seal`, every other key included (unknown and `x-` keys too), serialised with sorted
keys, separators `,` and `:` and no whitespace, and UTF-8 without escaping non-ASCII characters.
Parsing rejects duplicate keys and non-finite numbers, and facts hold no JSON floats, so the form
is unambiguous. `fact-seal-vectors.json` lists inputs, normal forms and seals.

Because the seal ignores layout, `tadu fmt` may rewrite a sealed file when its normal form is
unchanged. A seal whose algorithm prefix is unknown is reported unchecked (V010), not wrong. A file
from a newer envelope version (V002) is read, its seal checked with the `tadu` key removed from the
comparison, and never rewritten.

The guarantee starts at the first **commit** that records a fact as verified. Before it the seal is
provisional: `list` shows it and `doctor` checks only the local seal. Three checks enforce it:

1. **Local.** `doctor` recomputes each verified fact's seal; a mismatch is V006.
2. **History by id.** From every commit reachable from `HEAD` that touches the collection's
   directory, `doctor` builds the set of fact ids ever committed as verified and the normal form of
   their first verified version. Every such id must exist in the working tree of some live
   collection, still verified, with the same normal form. A later committed version with different
   content, a deletion (a deleted collection included), a state change or a fact that vanished is
   V007, naming the first offending commit when there is one. An edit reverted later still names
   the commits that changed it.
3. **Working tree against history.** An uncommitted edit of a committed verified fact, resealed or
   not, fails check 2, because the working tree differs from the first verified version.

V016 is reported once per collection when history is shallow or `HEAD` is unborn, instead of
guessing. Rewritten history defeats the check; that is documented, not prevented. Nothing may
change a verified fact: no `set`, no added notes. A correction is
`tadu fact add --supersedes OLD` followed by `verify`.

## Commands

All write commands are dry runs until `--write` and go through one validator that receives the old
record, the proposed record and the collection, under the collection's lock. Fact commands take
`--dir` and default to `./facts` when it is a collection. See
[commands.md](../docs/commands.md#fact) for the options.

| command | effect |
|---|---|
| `fact init` | creates `tadu-facts.json` |
| `fact add` | writes a `claimed` fact; shows facts with the same subject and predicate first |
| `fact source` | adds a source to a claimed fact; for `document`, computes `sha256` |
| `fact check` | runs the hash and quote checks on a claimed fact; writes nothing |
| `fact verify` | re-runs the checks, refuses on any failure or an `agent:` verifier, records `checks`, seals, moves to `closed/` |
| `fact refute`, `fact drop` | closes without verifying; neither takes `--by` |
| `fact set` | changes keys of a claimed fact |
| `fact list` | the facts of the collection `--dir` names, or of every collection when it names another directory; default: current, stale (labelled), retracted (labelled) and claimed; `--current` is the same without claimed facts |
| `fact show` | the fact, its successors and predecessor, and the documents that cite it; a citation in a frozen file is marked `(frozen)` |
| `fact cite` | prints the citation marker with the full id |

`tadu doctor` runs the fact checks once per checkout root, apart from the task checks. A checkout
with a collection and no task backlog gets no task findings such as `T001`. `tadu prime` adds one
line per collection. The MCP server offers the read-only tools `fact_list` and `fact_show`, run
once per scope checkout that holds a collection, without reading config files (`--no-config`).

## Documents: citations and tripwires

A document cites a fact with `[[fact:<id>]]`; `fact cite` writes the full id, and a unique prefix of
at least 8 hex digits is accepted. Citations and allow markers resolve against every collection in
the checkout; an unknown or ambiguous id is D001 and lists the candidates. For every file in a
collection's `scan` and not in its `scan_exclude`, `doctor` reports:

- a citation of a claimed, refuted or dropped fact (D002), of a superseded fact, naming its
  successor (D003), or of a stale one (D004);
- a line matching a tripwire of one of that collection's current verified facts (D005), unless the
  same line carries `<!-- tadu:allow <id> -->` for that fact.

Tripwires are Python `re` patterns, matched per line with `IGNORECASE`. Alternation covers both
word orders; for example `(awaiting|pending|waiting for|still expect).{0,80}(letter|report)|(letter|report).{0,80}(pending|awaited)`
matches "still awaiting the letter" and "the letter is pending". An invalid pattern refuses `add`
and `set` and is V021 in doctor. So is a pattern with nested quantifiers, a repeat that can run more
than once around a group that itself holds a repeat (`(a+)+$`, `(a*)*`, `(\w+\s?)+$`): Python's `re`
has no time limit and such a pattern takes exponential time on a line that almost matches. A
possessive quantifier (`(a++)+`) or an atomic group (`(?>a+)+`) is allowed. Overlapping
alternations such as `(a|aa)+` are not detected. Only the first 2000 characters of each line are
matched. A file over 2 MB, or not UTF-8 text, is skipped with D006. A file
whose first line is `<!-- tadu:frozen -->` is skipped: it is a historical snapshot.

**What this cannot catch.** Prose that contradicts a fact in words no tripwire anticipates, prose
that cites a fact and still misstates it, and an assertion with no citation at all. Citations make
the drift visible; they do not prove the surrounding sentence.

## Doctor findings

`K` is for manifests, `V` for fact records and `D` for documents. Errors exit 1; warnings alone
exit 0, so V009, V010, V013, V014, V015, V016, D002, D004 and D006 do not fail a run by themselves.

| code | severity | finding |
|---|---|---|
| K001 | error | `tadu-facts.json` unreadable or invalid, or written by a newer tadu |
| K002 | error | collection inside `todo/` or another collection, or containing a task backlog |
| K003 | error | a predicate's type changed while verified facts use it |
| V001 | error | fact file not JSON, wrong envelope, or invalid against the state rules |
| V002 | warning | fact file from a newer version: read, never rewritten |
| V003 | warning | not in canonical form |
| V004 | error | file name differs from id, or wrong folder for its state |
| V005 | error | undeclared topic or predicate, or value of the wrong type |
| V006 | error | seal mismatch |
| V007 | error | a committed verified fact was changed, deleted or reopened |
| V008 | error | document source hash differs from the file |
| V009 | warning | document source file, or its evidence root, missing on this machine |
| V010 | warning | quote unchecked, or seal algorithm unknown |
| V011 | error | `supersedes` invalid, a fork or a cycle |
| V012 | error | two current facts share collection, subject and predicate |
| V013 | warning | stale fact |
| V014 | warning | claimed longer than `claimed_stale_after_days` |
| V015 | warning | a line looks like a secret |
| V016 | warning | git history shallow or absent: history check skipped |
| V017 | error | `null` value without `supersedes` and sources |
| V018 | error | the same fact in `open/` and `closed/`: an interrupted close |
| V019 | error | a checkable quote not found in its document, or not on its page |
| V020 | error | an evidence path escapes its root |
| V021 | error | invalid tripwire pattern, or one with nested quantifiers |
| D001 | error | citation or allow marker of an unknown or ambiguous id |
| D002 | warning | citation of a claimed, refuted or dropped fact |
| D003 | error | citation of a superseded fact |
| D004 | warning | citation of a stale fact |
| D005 | error | tripwire matched |
| D006 | warning | scanned file too large or not text, skipped |

## Versions

A reader must not rewrite a file or manifest with a higher `tadu` than it knows, and stops fact
commands on a manifest with a higher one. A fact file from a newer version is read and checked, and
reported as V002.
