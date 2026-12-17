# Findings, checks and persons in a fact collection

Status: draft, waiting for the owner's approval. Nothing here is implemented.

Extends [Record types beyond tasks, starting with verified facts](2026-12-12-record-types-and-facts-design.md) and the [facts format](../../../spec/facts-format.md).

In this document a **finding** is always the new record type, a conclusion. What `tadu doctor` prints is called a **doctor message** here, although the code and the other documents call that a finding too.

## Intent

`tadu fact` stores what is true and the evidence for it. Two things have no place in it today:

- the conclusions drawn from several facts, and
- the checks that were made, above all those that found nothing.

The owner solved this for one private matter with two JSON files and a program beside the collection. That prototype works, but nothing in it notices when a fact under a conclusion is replaced: the conclusion goes on reading as true. It is also a one-off: the next matter would need its own files and its own program.

## Goals

1. A `finding` record: a conclusion, the facts it rests on, how firm it is, whom it favours, what is missing and which earlier conclusion it corrects. When a fact under it is superseded, refuted, dropped, retracted or goes stale, `tadu doctor` says the finding needs review.
2. A `check` record: a question, how to repeat the check, the result, the date, the evidence and the status. "Looked for it, not there" is a valid result.
3. Persons: list facts, findings and checks by person. Facts get their persons from rules in the collection manifest, because a sealed fact cannot be tagged.

Delivery follows that order.

## Non-goals

- Calculations of a particular matter. They stay as a program in that matter's folder.
- A generic record engine. The `lead` stage and the extraction of a common core in the earlier design stay where they were.
- Sealing or verifying findings. A finding is a working conclusion, not evidence.
- Citing findings from documents, MCP tools for the new types, a board view, and a warning for old checks. None was asked for; each can be added later without changing the format.

## Anti-goals

- Any change to a fact file, its seal, or the rules that protect it.
- Any change to the output, codes or exit status of a command on a collection that uses none of the new keys and folders. The exceptions are the help text and the scope of `fact list --dir`, which a separate open task changes (see Commands).
- tadu running a command stored in a check.
- Private data in this public repository. Every example below is invented.

## Approaches considered

- **A. Two more hard-coded record types inside the existing fact collection (chosen).** They share its manifest, topics, evidence roots, lock, file rules and doctor run. Existing collections stay valid because the folders and manifest keys are optional.
- **B. Separate collections with their own manifests.** Topics, persons and evidence roots would be declared twice and drift apart.
- **C. Store a conclusion as a fact with a `conclusion` predicate.** No new type, but verifying one would seal an opinion, `related` carries no dependency, and a replaced fact would still go unnoticed.
- **D. Extract the generic record core first.** It delays all three goals and would fix the core's shape from `fact` alone.

## Layout

```
facts/
  tadu-facts.json
  open/<id>.json          claimed facts (unchanged)
  closed/<id>.json        verified, refuted and dropped facts (unchanged)
  findings/<id>.json      new
  checks/<id>.json        new
```

The fact reader and the history check only look at `open/` and `closed/`, so the new folders are invisible to both. Findings and checks are flat: they have no state folder and no move that can stop halfway.

They follow the rules facts already have: one file per record, named by its id; canonical bytes with keys in table order, empty values dropped and `x-` keys last; unknown keys kept; dry run until `--write`; one validator for every write, under the collection's lock. They are not sealed, so they can be edited, and git keeps the earlier text.

`tadu` stays `2`. Raising it would stop every fact command on a collection, which the new types do not justify.

## The finding

```json
{
  "tadu": 2,
  "id": "n-5d0c7a1e-3b42-4c19-9f60-2a7be81d4c33",
  "record": "finding",
  "subject": "deposit-return",
  "topic": "housing",
  "persons": ["tenant", "landlord"],
  "statement": ["The tenant can claim the whole deposit back: the landlord's month to object has passed."],
  "strength": "firm",
  "favours": "tenant",
  "facts": ["f-3b1e6a52-9c0d-4e7f-8a11-6d2c4b7e9f01"],
  "checks": ["c-81f2d6b0-7e55-4a0b-8c3d-19e4f0a6b752"],
  "missing": ["The signed inventory of the flat"],
  "correction": "It was first thought that the month had not passed. The letter's date was misread.",
  "links": ["calc/result.json#deposit"],
  "created": "2026-12-17",
  "created_by": "agent:claude",
  "reviewed": "2026-12-17",
  "reviewed_by": "agent:claude",
  "seen": {
    "f-3b1e6a52-9c0d-4e7f-8a11-6d2c4b7e9f01": "sha256:...",
    "c-81f2d6b0-7e55-4a0b-8c3d-19e4f0a6b752": "sha256:..."
  }
}
```

| key | value | required | meaning |
|---|---|---|---|
| `tadu`, `record` | `2`, `finding` | yes | envelope |
| `id` | `n-` and a lowercase UUID4 | yes | equals the file name |
| `subject` | slug | yes | short readable name; need not be unique |
| `topic` | declared slug | yes | the collection's `topics`, shared with facts |
| `persons` | declared slugs | | whom it concerns |
| `statement` | non-empty list of lines | yes | the conclusion in words, any language |
| `strength` | `firm` `medium` `arguable` `risk` `context` | yes | see below |
| `favours` | a declared person or `neutral` | | absent means not stated |
| `facts` | fact ids | one fact or check at least | what it rests on |
| `checks` | check ids | | checks it rests on |
| `missing` | lines | | what would settle or strengthen it |
| `corrects` | finding id | | the recorded finding this one replaces |
| `correction` | one line | | what the earlier conclusion said and why it was wrong |
| `notes`, `links` | lists of strings | | as in a fact |
| `created`, `created_by` | date, person or `agent:<name>` | yes | set by `add` |
| `reviewed`, `reviewed_by` | date, person or `agent:<name>` | yes | the last time it was compared with everything it rests on |
| `seen` | id to digest | yes | written by tadu: what each fact and check said then |

**Strength.** `firm`, `medium` and `arguable` grade a conclusion. `risk` is something that may go against one of the persons. `context` is background that decides nothing alone, such as a preference. They share one key because a risk or a piece of context has no grade of its own in practice.

**No title.** Listings print `subject` and the first line of `statement`. A title would repeat the conclusion and could drift from it.

**Corrections.** `corrects` points at a recorded finding of the same collection, which then counts as corrected: it leaves the default listing and `doctor` stops asking for its review. `correction` can stand alone, for an earlier conclusion that was never recorded. A conclusion that falls with nothing to replace it is corrected by a finding that says so and rests on the fact that brought it down, so no separate "withdrawn" state is needed.

**Status, computed and never stored.** `corrected`: another finding corrects it. `review`: not corrected, and N001, N002 or N003 below applies. `held`: anything else.

### How doctor knows a finding needs review

For a fact a finding lists, `doctor` uses the status tadu already computes:

| what happened to the fact | doctor message |
|---|---|
| superseded by a fact with a value | N001, naming the current successor |
| superseded by a retraction | N001, saying it was retracted |
| refuted or dropped | N001, with the resolution |
| past its review date | N002 |
| claimed, and its content was edited | N003 |

The last row goes beyond the four cases in the goals. A claimed fact can be edited in place with `fact set`: same id, no successor, no change of status. Without this row a conclusion resting on claimed facts would go stale in silence. In the prototype more than half of the references point at claimed facts.

`seen` makes that row possible. It holds one `sha256:` digest per listed id, over the same normal form seals use, of these keys only:

- for a fact: `subject`, `predicate`, `value`, `statement`;
- for a check: `question`, `status`, `result`.

So adding a source, verifying a fact, or repeating a check with the same outcome does not ask for a review. A changed value or result does.

Other ways were rejected. Comparing dates misses an edit made on the day of the review. Copying values into the finding duplicates them.

N002 also applies to a claimed fact that is past its date, which `fact list` does not label as stale. A finding may list a retraction on purpose (a conclusion about something that no longer holds); that gives no message. A corrected finding gets none of N001 to N003.

## The check

```json
{
  "tadu": 2,
  "id": "c-81f2d6b0-7e55-4a0b-8c3d-19e4f0a6b752",
  "record": "check",
  "subject": "landlord-objection",
  "topic": "housing",
  "persons": ["landlord"],
  "question": "Did the landlord object to returning the deposit?",
  "how": ["Search the mailbox for \"deposit\", 2026-03-01 to 2026-04-30", "grep -ri deposit ~/archive/home"],
  "status": "not-found",
  "result": ["No objection in the mailbox or in the archive."],
  "checked": "2026-12-17",
  "evidence": ["archive:home/mailbox-search-2026-12-17.txt"],
  "links": ["t-2f6b1c90-58d3-4e1a-b7c4-93a0de5f1288"],
  "created": "2026-12-17",
  "created_by": "agent:claude"
}
```

| key | value | required | meaning |
|---|---|---|---|
| `tadu`, `record` | `2`, `check` | yes | envelope |
| `id` | `c-` and a lowercase UUID4 | yes | equals the file name |
| `subject`, `topic`, `persons` | as in a finding | `subject`, `topic` | |
| `question` | one line | yes | what was asked |
| `how` | non-empty list of lines | yes | how to repeat it: commands, queries, places, people to ask |
| `status` | `answered` `not-found` `unanswered` `pending` | yes | see below |
| `result` | list of lines | unless `pending` | what came out |
| `checked` | date | unless `pending` | the day it was last done |
| `evidence` | list of `<root>:<path>` | | files or folders that back the result |
| `notes`, `links` | lists of strings | | a task that follows the check is a link to its id |
| `created`, `created_by` | date, person or `agent:<name>` | yes | set by `add` |

**Status.** `answered`: the question has an answer, and "no" is one. `not-found`: the search in `how` was done and what it looked for is not there. `unanswered`: it was asked or looked up and the question stays open. `pending`: not done yet, or only in part. `not-found` proves nothing beyond the places `how` names, so `how` must name them.

**Repeating a check** updates `status`, `result` and `checked` with `check set`. Git keeps the earlier result. If the outcome changed, every finding that rests on the check gets N003.

**Evidence** uses the `<root>:` spelling of `scan` entries and the same containment rule as a fact's document source. Without a root it is relative to the collection's directory, as a source without `root` is. A folder is allowed. No hash or quote is stored: whatever must be provable to the letter belongs in a fact.

**tadu never runs `how`.** Commands print it as text, and no option runs it. The acceptance test stores a command that would create a file, runs every subcommand and `doctor`, and asserts that the file does not exist.

## Persons

Two optional manifest keys:

```json
{
  "persons": { "tenant": "Ana Example", "landlord": "Ben Example", "law": "Statutes and rulings, no person" },
  "person_rules": [
    { "match": "^rules/", "persons": ["law"] },
    { "match": "^housing/", "persons": ["tenant", "landlord"] },
    { "match": "/loan-from-ana", "persons": ["tenant"] }
  ]
}
```

- `persons` maps a slug to a display name. A group, a company or a label such as `law` is allowed. `neutral` is reserved for `favours`.
- Each rule's `match` is a Python regular expression searched in `<topic>/<subject>` of a fact. **Every** matching rule adds its persons; order does not matter. Patterns with nested quantifiers are refused, as tripwires are.
- Rules apply to the facts of their own collection. A person filter reads every collection in scope, so the same slug in two collections is the same filter.
- Findings and checks name their persons in the file, because they can be edited.
- A fact's persons are computed on every read. No fact file changes, sealed or not.

When a collection has `person_rules`, `doctor` reports each `<topic>/<subject>` of a live fact (current, stale, retracted or claimed) that no rule matches (K004). Without that message a new fact would be missing from every person's list.

## Commands

| command | effect |
|---|---|
| `tadu finding add --subject --topic --statement --strength --by [--fact ID]... [--check ID]... [--person P]... [--favours P] [--missing LINE]... [--corrects ID] [--correction LINE] [--note] [--link]` | writes a finding, stamps `seen` and sets `reviewed` and `reviewed_by` from `created` and `--by` |
| `tadu finding set ID key=value ...` | edits it; ids added to `facts` or `checks` are stamped, ids removed lose their stamp, the rest keep theirs |
| `tadu finding review ID --by WHO` | shows what changed under it and records the review (below) |
| `tadu finding list [--topic] [--subject] [--person] [--review] [--all] [--json]` | default: held and review; `--review` only those to review; `--all` adds corrected ones |
| `tadu finding show ID` | the finding, each fact with its status and value, each check with its status and date, and what it corrects or is corrected by |
| `tadu check add --subject --topic --question --how --status --by [--result] [--checked] [--evidence]... [--person]... [--note] [--link]` | writes a check |
| `tadu check set ID key=value ...` | edits it |
| `tadu check list [--topic] [--subject] [--person] [--status] [--json]` | lists checks |
| `tadu check show ID` | the check and the findings that rest on it |
| `tadu fact list --person P` | new filter |
| `tadu fact show ID` | also prints the fact's persons and the findings that rest on it, when there are any |

`finding set` cannot change `id`, `record`, `created*`, `reviewed*` or `seen`. Ids may be unique prefixes, as for facts, and are stored in full. Lists are edited item by item with `key+=value` and `key-=value`, as in `tadu set`. `--dir` follows the fact commands.

**`finding review`** prints one line per fact and check: unchanged, edited, stale, or superseded with the old and the new value. With `--write` it puts each superseded fact's current successor in its place, stamps everything and sets `reviewed` and `reviewed_by`. It refuses (exit 1) when a listed fact is refuted, dropped or retracted, or its chain forks: no successor can stand in, so the finding has to be edited or corrected. Reviewing does not silence N002. The balance is still old, and only a newer fact fixes that.

If the conclusion survives, run `review`. If the wording changes, run `set`, then `review`. If the conclusion was wrong, run `add --corrects`.

**Scope of the lists.** When `--dir` is a collection, the new lists show that collection only; otherwise they show every collection of the checkout. `fact list` does not do this yet. The open task "Let tadu fact list filter by collection" fixes it and goes first, so the three lists agree. A program that counts on the unscoped output has to adapt; the changelog must say so.

`tadu fmt` covers the new files. `tadu prime` adds one line per collection that holds findings or checks, with the number of findings held and to review and the number of checks per status.

## Doctor messages

New codes. `N` is unused today.

| code | severity | message |
|---|---|---|
| N001 | error | a finding rests on a fact that was superseded, retracted, refuted or dropped |
| N002 | warning | a finding rests on a fact past its review date |
| N003 | error | a claimed fact or a check changed since the finding was last reviewed |
| N004 | error | a finding names an unknown fact, check or finding, or its `corrects` is a fork or a cycle |
| K004 | warning | no person rule matches a live fact |

N001 as an error follows D003, which already makes a document that cites a superseded fact an error, and N002 follows D004. For a refuted or dropped fact it is stricter than D002, a warning, because the conclusion has lost its ground. An error makes whoever replaces the fact review the conclusion in the same change. As a warning it would sit among the others: a real repository with two collections prints more than 250 today.

Existing codes cover the new files where the meaning is the same: K001 (bad `persons` or `person_rules`), V001 to V005 (unreadable, newer version, not canonical, wrong name or folder, undeclared topic or person), V009 and V020 (evidence missing on this machine, or outside its root) and V015 (a line looks like a secret, which matters for `how`).

## Compatibility

- A collection without the new keys and folders reads, lists and checks exactly as before, apart from the `fact list` scope above. Golden output stored at the end of phase 0 proves it.
- Fact files, seals, `fact.v1.schema.json` and the history check do not change.
- An older tadu ignores `findings/` and `checks/`. It rejects a manifest with `persons` (K001) and then skips the whole collection, so every machine that reads a collection must be upgraded before `persons` is added to it. `tadu fact` is not in a tagged release yet, so only installations from `main` are affected.

## What is reused

From the fact code: strict JSON parsing, exclusive creation and guarded rewrite of files, the collection lock, the normal form (for `seen`), `fact_status` and `fact_is_stale`, the checkout-wide fact index, evidence root resolution, the `<root>:` split, the nested-quantifier check, the secret scan and the `key=value` parsing. `canonical_fact_text` needs its key order as a parameter, and `resolve_evidence_path` must accept a folder for checks.

New: two validators, two key orders, the review rules, the person rules, and the subcommands.

The code already has a `Finding` class for doctor messages. Modules of the new type start with `finding_record_` and `check_record_`, so neither `Finding` nor `tadu fact check` has to be renamed.

## Migrating the prototype

The prototype holds one JSON file of findings, one of checks and one of persons with their rules. Each record becomes one file:

| prototype finding | new key |
|---|---|
| `id` (slug) | `subject`; `id` is a new UUID |
| `category` | `topic`; missing topics are added to the manifest |
| `persons`, `favours`, `missing` | same key |
| `conclusion` | `statement`, one line |
| `strength` | `strength`, five values to five values |
| `facts` (`subject/predicate` names) | `facts`, the id each name resolves to today |
| `checks` (slugs) | `checks`, ids |
| `corrects` (free text) | `correction` |
| `result` (a key of the calculated output) | `links`, as `<file>#<key>` |
| file-level date | `reviewed` |

| prototype check | new key |
|---|---|
| `id` (slug) | `subject`; `id` is a new UUID |
| `category` | `topic` |
| `persons`, `question`, `how` | same key |
| `result` | `result`, one line |
| `date` | `checked` |
| `status` | `status`, four values to four values |
| `evidence` (paths with two abbreviations) | `evidence`, under roots the manifest already declares |
| `task` | `links`, the full task id |

The persons file maps to `persons` and `person_rules` one to one.

A throwaway script converted every record to this format and back, and the result equalled the original files field by field. The record-level comparison, with the points that need a decision, holds private data and lives in the private repository.

Steps, in the private repository:

1. Upgrade tadu on every machine that reads the collection.
2. Add the missing topics, `persons` and `person_rules` to the manifest.
3. Create the checks, then the findings, through `tadu check add` and `tadu finding add`.
4. Compare with the prototype: the round trip is equal, and `--person` gives the same records for each person as the prototype's index.
5. Delete the three prototype files and the code that indexed them. The calculation and its inputs stay.

## Plan

Each phase is usable alone and goes through the full gate.

| phase | content | done when |
|---|---|---|
| 0 | `fact list` scoped by collection (existing task); golden output of collections that use nothing new | `--dir` on a collection lists only it; goldens stored |
| 1 | `finding`, the `persons` manifest key, N001 to N004, `finding` lines in `fact show` and `prime`, `fmt`, schema and documentation | the finding acceptance test below passes |
| 2 | `check`, the `checks` key of findings with its `seen` entries, schema and documentation | the check acceptance test passes |
| 3 | `person_rules`, `fact list --person`, persons in `fact show`, K004 | the person acceptance test passes |
| 4 | migration, in the private repository | step 4 of the migration holds |

`persons` arrives in phase 1 because `favours` and `persons` of a finding are checked against it. In phase 1 a finding needs at least one fact; phase 2 relaxes that to one fact or one check.

### Acceptance

One invented repository, driven step by step:

- **Finding.** It rests on a verified, a claimed and a dated fact. Supersede the first (N001 with the successor), then `review` (clean). Retract it (N001, and `review` refuses). Refute and drop claimed facts (N001). Edit a claimed value (N003), then `review` (clean). Add a source and verify a fact (no message). Move the clock past the review date (N002, and `review` keeps it). Correct the finding (the old one goes silent). Point two findings at one `corrects` (N004).
- **Check.** Add one `not-found` check. Repeat it with the same outcome (no message) and with another (N003 on its finding). Remove its evidence (V009). Store a command that creates a file and show it never runs.
- **Persons.** A sealed fact is listed under two persons with unchanged bytes. A fact no rule matches gives K004. A nested quantifier and an undeclared person give K001.
- **Compatibility.** The phase 0 goldens are unchanged after every phase.

## Left to the builder

Module layout, text output, option help, and the wording of messages, within the rules above.

## Decisions for the owner

1. Severity of N001 and N003. **Decided 2026-12-17: errors.** N002 stays a warning.
2. Who may record a review. **Decided 2026-12-17: a person or an agent**, with the name kept in `reviewed_by`. Verifying a fact stays with a person.
3. Where the migrated records live and which manifests get persons. **Settled 2026-12-17** as the private comparison proposes; it does not affect the format.

## Calls made here, for the owner to check

- Edits to claimed facts also ask for a review (N003), beyond the four cases requested.
- Findings are not sealed and have no stored state; a correction is another finding.
- `strength` keeps the prototype's five values instead of only firm and arguable.
- Findings and checks live inside the fact collection and share its topics.
