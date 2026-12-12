# Record types beyond tasks, starting with verified facts

Status: approved 2026-12-12.

## Intent

The owner keeps more than tasks in ad-hoc systems: job applications, the facts of a long-running administrative matter, and soon the leads of an office. The administrative matter exposed the cost. Its facts live as prose in about ten versioned reports, wiki notes and task notes, and agent sessions contradict each other depending on which text reaches their context. One session states, correctly, that an official letter was received on a given date and settles a question; a report written two months later says the letter is still awaited, because it was drafted from an older report. The owner's requirement: a fact is verified against evidence, and once verified it stays closed. A correction replaces it openly; it is never edited or forgotten.

The owner's direction is to make tadu record-agnostic: each record type declares its schema, its states, what each state requires and how it is verified, with tasks as one type among others, and possibly a rename or an extracted core later.

## Goals

- A `fact` record type that agents and the owner can use within days, in any repository, beside a task backlog or without one.
- A verified fact is sealed: any later change to it is an error, and a correction is a new fact that supersedes it.
- Every fact carries its evidence in a form a machine can re-check: a file hash and a quote, a statute article, a ruling's identifier.
- Facts that go stale (a balance "as of" a date) are reported as stale; facts that do not (a letter received) never are.
- Documents that cite a fact which is no longer current, or that contain a sentence a verified fact rules out, are reported by `tadu doctor`.
- A staged path from here to a generic record core in which tasks are one type, with each stage releasable on its own.

## Non-goals

- No generic record engine in this stage. `fact` is hard-coded; its definition file supplies only vocabulary.
- No `lead` type, no job-application migration, no rename of tadu, no board view for facts.
- No model-based contradiction detection inside `doctor`. A model may propose candidates in a separate workflow; `doctor` only reports what it can show mechanically.
- No generated report blocks yet (fact values rendered between markers). They are a later stage.

## Anti-goals

These make the work a failure even if every new command works:

- Any change to the bytes of an existing task file, to the paths tadu writes for tasks, or to the output, codes, severities and exit status of any command run on a repository that holds no fact collection. Intended changes, and only these: CLI help lists the `fact` command; on a repository that holds a collection, `doctor` adds fact findings and `prime` adds its fact lines.
- A verified fact that can change without an error.
- A verified fact that disappears from a read because of a date cutoff or an archive policy. `read_task_items` drops closed tasks before a cutoff; facts must never go through that path.
- Private data in this public repository. Examples, fixtures and tests use invented facts, names and paths.

## Constraints

- Format v2 rules carry over unchanged in spirit: one JSON file per record named by its id, canonical bytes, dry run until `--write`, one validator for every write, unknown keys kept, `x-` keys last, no `updated` field.
- Runtime dependencies stay `filelock` and `platformdirs`. PDF text extraction, when needed, calls `pdftotext` if it is on PATH and reports that it could not check when it is not; it never passes silently.
- Contributor rules in `AGENTS.md`: one top-level unit per file, a test file per module, the full gate before committing.
- Existing doctor code letters are taken: C, E, F, H, I, J, L, R, T, W. Facts use new letters.

## Approaches considered

Three independent reviews (Fable, Codex reading the checkout at v0.2.0, ChatGPT Pro reading the GitHub repository) were asked to evaluate the options; all three chose the same route.

- **A. Generalize tadu in place now**, with tasks re-expressed as the built-in type. One tool and one doctor, which is the owner's preference. The code makes it expensive to do first: `save_task.py` joins task validation, serialization, folder choice and moves; `canonical_task_text.py` encodes task key order and drops empty values, which can change the meaning of another type's record; `task_problems.py` and the doctor's task findings encode task requirements; `task_id_pattern.py` requires `t-`; `card_json.py` and the board hard-code task fields; `read_task_items.py` applies a closed-date cutoff. Estimates were 3 to 8 engineer-weeks, with the risk of a core shaped like a task and a half-converted writer.
- **B. A separate record engine**, with tadu rebuilt on it later. A clean boundary, but two codebases, a second release contract, and the likeliest outcome of the three to stop with tadu never migrated.
- **C. A record layer inside tadu, beside format v2**, starting with a hard-coded `fact`. Two to five days to something usable, no exposure for existing repositories, and stopping after facts still leaves a working tool.

**Chosen: A, staged, with C as its first stage.** The owner's destination is kept; the order changes. The shared core is extracted only once two non-task types (fact, then lead) show what is genuinely common, and tasks move onto it last, only if that makes them simpler and without changing a byte. The pieces that are already generic are reused from day one: `write_file_atomically`, `write_if_unchanged`, `backlog_lock`, `Finding`, and the operation registry (`Operation`, `operation_tool.py`, `run_operation.py`) shared by the CLI, MCP and board.

## Stages

0. **Freeze task behaviour.** Golden fixtures for format 1 and format 2 repositories: open, closed and archived tasks, unknown and nested `x-` keys, a newer-version file. Record exact bytes after each writing command, doctor output in text and JSON, exit statuses, MCP responses and board payloads. These tests must pass unchanged through every later stage.
1. **`tadu fact`** (this document, below). Includes a test that a repository with a fact collection and a task backlog produces exactly the stage-0 task output.
2. **First real use** in one of the owner's private repositories (section "First user").
3. **`lead`**, designed on its own terms. Events, if leads need them, are one immutable file per event (two branches appending to one array conflict in git).
4. **Extract the common core** from fact and lead: definition files, a state machine with per-state requirements and folders, generic validate, write, list, show and set, generic doctor hooks.
5. **Tasks onto the core, only if simpler**, replaying identical operations on copies with fixed clocks and ids and comparing whole trees, v1 migration included, plus `tests/test_crash.py`. Where parity fails, the task adapter stays. Job applications get, at most, a read-only adapter; their dashboard and database sync stay authoritative.

Each stage is a release. Stopping after any of them leaves a working tool.

## Stage 1: the fact type

### Collections and discovery

A fact collection is a directory holding a manifest named `tadu-facts.json`. The distinctive name is the marker: every file with that name is a manifest, so a damaged one is reported (K001) instead of being skipped, and no unrelated JSON is ever read as one. Discovery runs once per git checkout root over `git ls-files --cached --others --exclude-standard`, so a new collection is found before its first commit. A repository that is not under git has no collections, because sealing needs history. A collection may not sit inside `todo/`, inside another collection, or contain a task backlog (K002), so fact files never reach task readers. Fact commands take `--dir` and default to `./facts` when it is a collection; `tadu fact init --dir D` creates the manifest.

```json
{
  "tadu": 2,
  "record": "fact",
  "name": "Example matter",
  "topics": { "housing": "Housing", "debts": "Debts", "income": "Income" },
  "predicates": {
    "letter-received": { "value": "date" },
    "protection-in-force": { "value": "bool" },
    "outstanding-balance": { "value": "money", "stale_after_days": 30 },
    "monthly-income": { "value": "money", "stale_after_days": 45 }
  },
  "claimed_stale_after_days": 14,
  "evidence_roots": { "archive": "~/archive" },
  "scan": ["reports/**/*.md"],
  "scan_exclude": ["reports/old/**"]
}
```

- `topics`: slug to display name, as task categories.
- `predicates`: each declares its value type (`bool`, `date`, `money`, `number`, `text`, or `enum` with `values`) and, optionally, `stale_after_days`. A fact must use a declared predicate. A predicate's type may not change once any verified fact uses it (K003); declare a new predicate instead.
- `claimed_stale_after_days` (default 14): V014 threshold.
- `evidence_roots`: named roots for evidence paths, so evidence can live outside the repository, for example in a git-ignored archive. `~` expands. A path is resolved inside its root, symlinks included; one that escapes it is V020.
- `scan`, `scan_exclude`: globs, relative to the checkout root, of the documents the doctor reads for this collection's citations and tripwires.
- Any other key is K001, except `x-` keys. A manifest with a newer `tadu` version stops every fact command on that collection with a message to upgrade, as `todo/tadu.json` does for tasks.

### The fact file

Folder by state: `open/` holds `claimed`; `closed/` holds `verified`, `refuted` and `dropped`. Facts are never archived and never read through `read_task_items` or any date cutoff.

```json
{
  "tadu": 2,
  "id": "f-3b1e6a52-9c0d-4e7f-8a11-6d2c4b7e9f01",
  "record": "fact",
  "title": "The housing authority's letter was received",
  "state": "verified",
  "topic": "housing",
  "subject": "home",
  "predicate": "letter-received",
  "value": "2026-03-14",
  "as_of": "2026-03-14",
  "statement": [
    "The authority's letter was notified on 2026-03-14."
  ],
  "sources": [
    {
      "kind": "document",
      "root": "archive",
      "path": "home/authority-letter-2026-03-14.pdf",
      "sha256": "9f2c...",
      "page": 1,
      "reference": "verification code ABC123",
      "quote": "notified on 14 March 2026",
      "checks": { "hash": "ok", "quote": "found" }
    }
  ],
  "tripwires": [
    "(awaiting|pending|waiting for|still expect).{0,80}(letter|report)|(letter|report).{0,80}(pending|awaited)"
  ],
  "created": "2026-12-12",
  "created_by": "agent:claude",
  "verified": "2026-12-12",
  "verified_by": "owner",
  "seal": "sha256:..."
}
```

| key | value | required | meaning |
|---|---|---|---|
| `tadu` | `2` | yes | envelope version; the version rules of format v2 apply |
| `id` | `f-` and a lowercase UUID4 | yes | equals the file name |
| `record` | `fact` | yes | the record type |
| `title` | one line | yes | human summary |
| `state` | `claimed` `verified` `refuted` `dropped` | yes | lifecycle |
| `topic` | declared slug | yes | grouping |
| `subject` | slug | yes | what the fact is about |
| `predicate` | declared slug | yes | which property of the subject |
| `value` | typed by the predicate, or `null` for a retraction | yes | `money` is `{"amount": "1234.56", "currency": "EUR"}`; numbers are decimal strings, never JSON floats |
| `as_of` | date | yes | the date the sources state the value for |
| `review_after` | date | | overrides `as_of` + `stale_after_days` |
| `statement` | Markdown lines | yes | the claim in words, any language |
| `sources` | typed objects | verified, refuted | the evidence (below) |
| `supersedes` | fact id | | the current verified fact this one replaces |
| `related` | fact ids | | same subject, no order |
| `tripwires` | regexes | | sentences this fact rules out, for the document scan |
| `notes` | Markdown lines | | context |
| `links` | URIs | | tasks, threads, documents |
| `created`, `created_by` | date, person or `agent:<name>` | set by add | |
| `verified`, `verified_by` | date, person | verified | `verified_by` is never `agent:<name>` |
| `seal` | `sha256:` and 64 hex | verified | over the normalised form (Sealing) |
| `closed` | date | refuted, dropped | |
| `resolution` | one line | refuted, dropped | why |

`subject` and `predicate` keep "the letter arrived" apart from "the protection ended": two facts, each with its own date, which is exactly the distinction the motivating failure blurred.

**Source kinds and their required fields.**

- `document`: `path`, `sha256`, `quote`; optional `root`, `page`, `reference` (an official verification code or registry number), `issuer`.
- `statute`: `citation` (the law), `article`, `version_date` (the text in force on that day); optional `url`, `quote`.
- `ruling`: `court`, `date`, and `ecli` or `number`; optional `paragraph`, `path`, `sha256`, `quote`.
- `url`: `url`, `retrieved` (date), `quote`.
- `message`: `channel` (`mail`, `chat`), `id`, `date`, `from`, `quote`.
- `attestation`: `by` (a person), `date`, `quote`. The weakest kind; listings show it.

`checks` is written by tadu, never by hand: the result of the machine checks at verification time (`hash`: `ok`; `quote`: `found`, `found-on-page`, or `unchecked` with a reason). It records what was checked so the person verifying, and every later reader, can see it.

**Quote checks.** Whitespace-normalised, case-insensitive substring search in the file's text: read directly for `.md`, `.txt`, `.eml`, `.html`, `.json`, `.csv`; through `pdftotext` for a PDF (`-f`/`-l` on the stated page when `page` is set). Images, PDFs without a text layer and a missing `pdftotext` give `unchecked`. A quote that is checkable and not found (on the stated page, when one is given) refuses verification (V019).

### State rules and transitions

- `claimed` needs the required keys; sources may be added while claimed.
- `verified` needs at least one source, `verified`, `verified_by`, `seal` and `checks` on every `document` source. At verification every `document` must exist inside its root and match its `sha256`; a missing file or root refuses verification.
- **Verification is by a person.** A quote found in a file proves the words occur, not that they establish the subject, predicate, value and date; only a reader can judge that. So `verified_by` must be a person id, never `agent:<name>`. An agent prepares a claimed fact, attaches sources and runs the checks (`tadu fact check ID`); the person reads the statement, the quotes and the check results and verifies. `--by` is declared attribution, as `created_by` is for tasks: tadu cannot authenticate who ran the command, and the documentation says so.
- `refuted` (shown false) needs `sources`, `closed` and `resolution`. `dropped` (no longer relevant, never established) needs `closed` and `resolution`.
- `supersedes` must point to a verified fact of the same collection, `subject` and `predicate` that is current when the successor is verified; the check runs under the collection's write lock. Two verified successors of one fact is a fork (V011).
- **Retraction.** A verified fact that turns out wrong, or stops applying, with no replacement value, is superseded by a verified fact whose `value` is `null`. `null` is allowed only with `supersedes` and sources, and the serializer keeps it (fact canonicalisation does not drop empty values). A current retraction is listed as *retracted* in `list --current`, never goes stale, may be cited (a report saying a thing no longer holds cites the retraction), and may itself be superseded by a later verified value, which restores the predicate.
- **Computed, never stored.** *Superseded*: some verified fact supersedes it (whether or not that successor is itself superseded later). *Current*: verified and not superseded. *Stale*: current, not a retraction, and today is past `review_after`, or `as_of` plus the predicate's `stale_after_days`. In each collection, each `subject` and `predicate` has at most one current fact (V012).
- **Transitions** happen only through `verify`, `refute` and `drop`, all from `claimed`. Closed facts never change state.
- **`set`** works on claimed facts only and may change `title`, `topic`, `subject`, `predicate`, `value`, `as_of`, `review_after`, `statement`, `supersedes`, `related`, `tripwires`, `notes` and `links`. It may never change `tadu`, `id`, `record`, `state`, `created`, `created_by`, `verified`, `verified_by`, `seal`, `closed`, `resolution`, `sources` (use `fact source`) or `checks`.
- **Moves.** Closing writes the destination with exclusive creation, then removes the source. A fact present in both `open/` and `closed/` is an interrupted close (V018); running the same closing command again finishes it and changes nothing else.

### Sealing

`seal` is `sha256:` over a normalised form, not over file bytes: the parsed JSON object without `seal`, every key included (unknown and `x-` keys too), serialised with sorted keys, separators `,` and `:` with no whitespace, UTF-8 without escaping non-ASCII. Parsing rejects duplicate keys and non-finite numbers, and facts hold no JSON floats, so the form is unambiguous. The spec publishes test vectors (input file, normalised bytes, seal). Because the seal ignores layout, `tadu fmt` may rewrite a sealed file (V003 may fire on one) when its normalised content is unchanged. A seal whose algorithm prefix is unknown is reported unchecked (V010), not wrong. A file from a newer envelope version (V002) is read and its seal checked, never rewritten.

The guarantee starts at the first **commit** that records a fact as verified. Before that commit the seal is provisional: `list` shows it, and `doctor` checks only the local seal. Three checks enforce it:

1. **Local**: `doctor` recomputes each verified fact's seal; a mismatch is V006.
2. **History by id**: `doctor` builds, from every commit reachable from `HEAD` that touches the collection's directory, the set of fact ids ever committed as verified and the normalised content of their first verified version. It compares by id, not by path, so moves, deletions, re-creations and merges are covered. Every such id must exist in the working tree, still verified, with the same normalised content; a later committed version with different content, a deletion, a state change or a fact that vanished with its collection is V007, naming the first offending commit when there is one. An edit reverted later still names the commits that changed it.
3. **Working tree against history**: an uncommitted edit of a committed verified fact, resealed or not, fails check 2 because the working tree differs from the first verified version.

When history is shallow or absent the history check reports V016 once per collection instead of guessing. Rewritten history defeats it; that is documented, not prevented. Nothing may change a verified fact: no `set`, no added notes. A correction is `tadu fact add --supersedes OLD` followed by `verify`.

### Commands

All write commands are dry runs until `--write` and go through one fact validator that receives the old record, the proposed record and the collection, under the collection's lock (a lock file in the collection directory, not under `todo/`).

| command | effect |
|---|---|
| `tadu fact init --dir D` | creates `tadu-facts.json` |
| `tadu fact add --topic --subject --predicate --value --as-of --title --statement [--supersedes ID] [source options]` | writes a `claimed` fact; shows similar facts (same subject and predicate) first |
| `tadu fact source ID <kind> ...` | adds a source to a claimed fact; for `document`, computes `sha256` |
| `tadu fact check ID` | runs the hash and quote checks on a claimed fact and prints them; writes nothing |
| `tadu fact verify ID --by PERSON` | re-runs the checks, refuses on any failure or an `agent:` verifier, records `checks`, seals, moves to `closed/` |
| `tadu fact refute ID --resolution R` / `drop ID --resolution R` | closes without verifying |
| `tadu fact set ID key=value` | claimed facts only, the keys listed above |
| `tadu fact list [--current] [--stale] [--claimed] [--topic T] [--subject S] [--json]` | default: current (retractions labelled) and claimed |
| `tadu fact show ID` | the fact, its successor and predecessor, and the documents that cite it |
| `tadu fact cite ID` | prints the citation marker with the full id |

The exact option spelling is left to the builder, within these rules.

**Integration.**

- `doctor` runs fact checks once per checkout root, separately from task checks. Task checks keep their configured roots and outputs. A checkout with a collection and no task backlog does not report the Markdown backlog findings (`T001` and the rest) that a directory without any backlog reports today; a checkout with neither keeps today's output exactly. In workspace mode each repository's collections are discovered from its checkout root once. Staleness reads today's date through an injectable clock, passed into root and workspace runs alike, so fixtures are deterministic.
- Exit status follows the existing policy: errors exit 1, warnings alone exit 0. So V016 (shallow history), V009 (evidence missing on this machine) and the stale warnings do not fail a run by themselves; the documentation says so, and the citation and seal failures that matter (D001, D003, D005, V006, V007) are errors.
- MCP exposes `fact_list` and `fact_show`, read-only, through their own tool list. They do not enter the operation registry's catalogue that `operation_tools.py` caches by access level and `board_payload.py` publishes, so existing MCP and board output does not change. When fact operations do join the registry (a later stage), their argv mapping is explicit (`fact_show` to `fact show`), since `operation_argv.py` emits an operation name as one token today.
- `tadu prime`, on a checkout with collections, adds one line per collection: current, retracted, stale and claimed counts and the `tadu fact list --current` command.

### Documents: citations and tripwires

A document cites a fact with `[[fact:<id>]]`. `fact cite` writes the full id; a unique prefix of at least 8 hex digits is accepted. Citations and allow markers resolve against every collection in the checkout; an unknown or ambiguous id is D001, with the candidates listed. For every file in a collection's `scan` and not in that collection's `scan_exclude`, `doctor` reports:

- a citation of a claimed, refuted or dropped fact (D002), of a superseded fact, naming its successor (D003), or of a stale one (D004);
- a line matching a tripwire of one of that collection's current verified facts (D005), unless the same line carries `<!-- tadu:allow <id> -->` for that fact.

Tripwires are Python `re` patterns, matched per line with `IGNORECASE`; an invalid pattern refuses `add` and `set` and is V021 in doctor. Files over 2 MB are skipped with D006. A file whose first line is `<!-- tadu:frozen -->` is skipped: it is a historical snapshot.

What this cannot catch, stated in the documentation: prose that contradicts a fact in words no tripwire anticipates, prose that cites a fact and still misstates it, and an assertion with no citation at all. Citations make the drift visible; they do not prove the surrounding sentence.

### Doctor findings

New letters: `K` for manifests, `V` for fact records, `D` for documents. This table is final for stage 1.

| code | severity | finding |
|---|---|---|
| K001 | error | `tadu-facts.json` unreadable or invalid (unknown key, bad predicate type, bad glob) |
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
| V010 | warning | quote unchecked (format not readable, no `pdftotext`), or seal algorithm unknown |
| V011 | error | `supersedes` invalid (missing, not current at verification, other collection, subject or predicate), a fork or a cycle |
| V012 | error | two current facts share collection, subject and predicate |
| V013 | warning | stale fact |
| V014 | warning | claimed longer than `claimed_stale_after_days` |
| V015 | warning | a line looks like a secret (the task scan reused) |
| V016 | warning | git history shallow or absent: history check skipped |
| V017 | error | `null` value without `supersedes` and sources |
| V018 | error | the same fact in `open/` and `closed/`: an interrupted close |
| V019 | error | a checkable quote not found in its document (or not on its page) |
| V020 | error | an evidence path escapes its root |
| V021 | error | invalid tripwire pattern |
| D001 | error | citation or allow marker of an unknown or ambiguous id |
| D002 | warning | citation of a claimed, refuted or dropped fact |
| D003 | error | citation of a superseded fact |
| D004 | warning | citation of a stale fact |
| D005 | error | tripwire matched |
| D006 | warning | scanned file too large, skipped |

### Spec and schema

A new `spec/facts-format.md`, `spec/fact.v1.schema.json` and `spec/fact-collection.v1.schema.json`, with the seal test vectors. The validator is hand-written; no JSON Schema library at runtime. The schema parity test covers structure only (keys, types, enums, per-state required keys); history, evidence and manifest-dependent typing have their own tests.

### Acceptance

One invented repository fixture, driven step by step, asserting the current value and the exact findings after each step: add and verify a fact; `fmt` it; supersede it twice (A by B, B by C: A and B superseded, C current); retract C; restore with D; scan a report that cites A (D003), one that cites D (clean), one that says the letter is still awaited (D005) and the same line with an allow marker (clean). Plus: an uncommitted resealed edit of a committed fact (V007), a deleted verified fact (V007), an interrupted close (V018, then rerun), two writers verifying competing successors (one refused), an `agent:` verifier (refused), a fact-only checkout (no `T001`), and the stage-0 task goldens run unchanged against a fact-free repository and a mixed one.

## First user (stage 2)

Not part of this repository's work; recorded so the design is judged against it. A private repository holds one collection whose evidence lives in a git-ignored archive, reached through `evidence_roots`; the collection itself is committed so sealing has history. An agent extracts the facts from the existing reports into claimed facts with sources and runs the checks; the person verifies them one by one; old reports get `<!-- tadu:frozen -->`; new reports cite facts by marker, and the repository's agent rules say to state a fact only from `tadu fact list --current`, with its citation. Acceptance there is the same as the fixture: a report that says a verified letter is still awaited fails `doctor`.

## Left to the builder

Module layout, option spelling, text output format, the canonical key order (follow the table), how similar facts are shown on add, and the stage-0 fixture set, within the rules above.

## Calls made in this document, for the owner to check

- Only a person verifies. Agents prepare claimed facts, attach sources and run the checks.
- The collection for the first user lives in a committed repository, not beside the git-ignored evidence archive.
- Seals cover normalised content rather than bytes, and the guarantee starts at the first commit that records a fact as verified.
- A fact retracted with no replacement is superseded by a verified fact with a `null` value, which can itself be superseded to restore a value.
- Warnings, including shallow history and evidence missing on this machine, do not fail `doctor`; seal, history, citation and tripwire failures do.
- Tripwires are included in stage 1 despite their upkeep cost, because they are the only check that catches the motivating failure in untouched prose.
- Generated report blocks and model-assisted contradiction review are deferred.
