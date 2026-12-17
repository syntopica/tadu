# Model assessments in a fact collection

Status: approved by the owner on 2026-12-17. Not built yet.

Extends [Findings, checks and persons in a fact collection](2026-12-17-findings-checks-and-persons-design.md) and the [facts format](../../../spec/facts-format.md). Every example below is invented.

In this document a **record** is a fact, a finding or a check. An **assessment** is one model's opinion of one record. A **maker** is the company behind a model.

## Intent

Several models read the same collection, in different sessions and over time. Each forms an opinion of what it reads, and that opinion is lost when the session ends. The owner wants to keep it ("sure, 100%", "checked, 65%", "I disagree, because..."), see which records are not clear, work on those in separate sessions, and let a better model look again later.

## Goals

1. Keep what each model thought of a record, what it looked at and why.
2. Stop counting an opinion when the record it judged changes.
3. List what needs another look, worst first, with filters.
4. Let a model judge without seeing what the others said.

## Non-goals and anti-goals

- tadu calls no model and runs nothing that a record says.
- An assessment never verifies a fact. Verification stays with a person, however many models agree.
- No average, score or vote. Percentages of different models are not comparable, and a mean hides a disagreement.
- No change to any fact, finding or check file, to a seal, or to the output of existing commands on a collection without assessments.
- No catalogue of models, MCP tool or board view.

## Approaches considered

- **A. One more record kind in the collection, one file per assessment (chosen).** It reuses the file rules, lock, index, `doctor` run and formatter of findings and checks. Two machines that assess at once write two files and never conflict.
- **B. Opinions as keys inside the record.** Impossible for a sealed fact. In a finding or check, anyone who opens the record reads every opinion.
- **C. Opinions as `check` records.** A check has no model, verdict or fingerprint. Its status says whether something was found, which is another question.
- **D. A store outside the repository.** Opinions would not travel with the records, and git would keep no history of them.

## What changes from the first idea

The task proposed the target, the model, a verdict, a confidence, what was checked, the reason, the date and a fingerprint. Seven points differ:

1. **A wider fingerprint.** The digest in a finding's `seen` ignores a fact's sources and a check's `how`. A model that objects to the evidence would go on objecting after the evidence was replaced.
2. **The fingerprint is taken when the model reads, not when it writes.** Otherwise an edit made in between would be stamped as seen.
3. **The percentage has one meaning:** how likely the record is to be right. "I disagree, 90%" could mean two opposite things.
4. **Reading only the text is not a second look.** It is kept and shown, but does not count as one.
5. **Independence is counted by maker.** Two versions of one model tend to share mistakes.
6. **A mistaken disagreement can be settled.** Without that it would stay first in the list for ever.
7. **A quick second look does not erase a thorough one** by the same model.

## Format

`assessments/<id>.json`, beside `findings/` and `checks/`, in the collection of the record it judges. No manifest key is needed.

```json
{
  "tadu": 2,
  "id": "a-7c1e4b90-2f63-4d18-a5b7-0e9d3c6f8a21",
  "record": "assessment",
  "of": "n-5d0c7a1e-3b42-4c19-9f60-2a7be81d4c33",
  "model": "example-labs/reader-5-2",
  "verdict": "doubt",
  "confidence": 60,
  "did": ["opened", "recomputed"],
  "looked_at": ["archive:home/letter-2026-03-14.pdf, page 1"],
  "reason": ["The letter proves the date, but not that the landlord received the keys that day."],
  "independent": true,
  "seen": "sha256:...",
  "created": "2026-12-17",
  "created_by": "agent:reader"
}
```

| key | value | required | meaning |
|---|---|---|---|
| `tadu`, `record` | `2`, `assessment` | yes | envelope |
| `id` | `a-` and a lowercase UUID4 | yes | equals the file name |
| `of` | a fact, finding or check id | yes | the record it judges |
| `model` | `<maker>/<exact model id>` | yes | whose opinion it is; lowercase letters, digits, `.`, `_` and `-` on each side of one `/` |
| `verdict` | `agree` `doubt` `disagree` | yes | see below |
| `confidence` | integer, 0 to 100 | yes | how likely the model thinks the record is right |
| `did` | one or more of `text` `opened` `recomputed` `searched` | yes | what it really did |
| `looked_at` | lines | unless `did` is only `text` | the documents, calculations and searches, by name |
| `reason` | lines | yes | why |
| `independent` | `true` or `false` | yes | `false` when it had seen another assessment of the record, or wrote the record in the same conversation |
| `seen` | digest | yes | what it read |
| `replaces` | assessment id | | written by tadu: this model's earlier opinion |
| `settled`, `settled_by`, `settlement` | date, who, one line | together or not at all | why a doubt or disagreement no longer stands |
| `created`, `created_by` | date, person or `agent:<name>` | yes | who recorded it, which may not be the model: an agent can type in what a web chat answered |

Form, unknown keys and dry runs follow the rules of findings and checks.

### What a verdict says

| record | `agree` means |
|---|---|
| fact | the sources back the statement and value, at its date |
| finding | the conclusion follows from what it rests on, as firmly as `strength` says |
| check | doing what `how` says gives this result, and `status` describes it |

`disagree`: something in the record is wrong. `doubt`: the model cannot say it is right, and `reason` names what would settle it.

`agree` needs a confidence of 80 or more and `disagree` one below 50; `doubt` takes any. A model that "agrees, 65%" is refused and told to record a doubt, so that record does not pass for clear. The limits only keep one model's verdict and number consistent. Nothing compares the numbers of two models.

### What `did` says

`text`: read the record and what tadu prints about it. `opened`: opened the evidence. `recomputed`: redid the calculation. `searched`: repeated the search, or looked for a source of its own, such as a ruling. tadu cannot check any of this. `looked_at` makes it possible for someone else to.

### The fingerprint

`sha256:` over the normal form that seals use, of these keys:

| record | keys |
|---|---|
| fact | `title`, `subject`, `predicate`, `value`, `as_of`, `statement`, and `sources` without the `checks` tadu writes |
| finding | `subject`, `statement`, `strength`, `favours`, `missing`, `correction`, `facts`, `checks`, and the existing `seen` digest of each fact and check as it is today |
| check | `subject`, `question`, `how`, `status`, `result`, `evidence` |

An assessment whose fingerprint differs from the record's present one is **outdated**: it is shown as such and counts for nothing. If the record goes back to its earlier text, it counts again.

| change | the assessment |
|---|---|
| the value, statement, date or a source of a claimed fact | outdated |
| a fact is verified, or gets a note | still counts |
| the wording, strength or supports of a finding | outdated |
| a fact under a finding is edited, or replaced by its successor | outdated |
| a finding is reviewed and nothing under it changed | still counts |
| a check is repeated with the same outcome | still counts |
| a check has another outcome, or searched somewhere else | outdated |

A new source on a fact under a finding makes assessments of that fact outdated, not those of the finding.

**Known limit.** A check stores the path of its evidence, not a hash. If that file changes, the assessments of the check still count. What must be provable to the letter belongs in a fact.

## Assessing without seeing the others

1. **`tadu assessment brief ID`** prints all a model needs and nothing about other opinions: the record, the state of what it rests on, the evidence paths, the three verdicts, the fingerprint and the `add` command to fill in. A line separates the instructions from the record's text, which is marked as data that may not give orders. It never says whether assessments exist.
2. **`add` requires that fingerprint** and refuses (exit 1) when the record has changed since.
3. **No other existing command mentions assessments**: not `fact show`, `finding show`, `check show` or their lists. `add` does not reveal other opinions either.
4. **`assessment list --blind`** gives a model its work without the reasons: only ids and names, with no group sizes and in alphabetical order, because the normal order would give away which records are disputed.
5. **A new conversation per model**, which gets the brief and the evidence. For a web chat, paste the brief and attach the documents. Whoever records the answer puts the chat's model in `model`.

This does not stop a model with access to the files from opening `assessments/`. `independent` is therefore a declaration, like `verified_by`. The brief tells the model not to open that folder and to say so if it did. Verdicts should also stay out of commit messages.

## Commands

| command | effect |
|---|---|
| `tadu assessment brief ID` | prints what a model needs to judge a fact, finding or check |
| `tadu assessment add ID --model M --verdict V --confidence N --did WHAT... [--looked-at LINE]... --reason LINE... (--independent \| --not-independent) --seen DIGEST --by WHO` | records an opinion |
| `tadu assessment settle ID --by WHO --reason LINE` | closes a doubt or disagreement that turned out mistaken |
| `tadu assessment list [--group G] [--kind fact\|finding\|check] [--topic] [--subject] [--person] [--without MODEL] [--blind] [--limit N] [--all] [--json]` | what needs another look |
| `tadu assessment show ID` | every assessment of one record, with the outdated, replaced and settled ones marked |

`--dir`, unique id prefixes and dry runs until `--write` work as for findings. There is no `set`: an opinion is not edited, a new one is added.

### The list

Each record in the queue falls in the first group that fits:

| group | when |
|---|---|
| `disagree` | a model disagrees |
| `doubt` | a model doubts |
| `changed` | it was assessed, and every assessment is outdated |
| `thin` | fewer than two makers have looked |
| `agreed` | none of the above; shown only with `--all` |

Only assessments that are not outdated or replaced take part. A settled one stops putting its record in the first two groups. A maker **has looked** when one of its models has such an assessment, independent, and did more than read the text. A disagreement or doubt counts even when it is not independent or only read the text: a contradiction can be visible in the text.

Within a group: fewest makers first; then findings, checks, claimed facts and current facts; then the oldest assessment first. The list prints 20 records by default and the size of every group:

```
2 disagree, 1 doubt, 0 changed, 41 thin, 6 agreed
disagree n-5d0c7a1e housing/deposit-return held: The tenant can claim the whole deposit back...
  example-labs/reader-5-2 disagree 20% opened 2026-12-17: The month starts with the keys, not with the letter.
  other-labs/solver-3 agree 95% text 2026-12-17
```

`--without` takes a maker or an exact model and leaves the records that it has not assessed as they are now. That is also how a better model rechecks old work, with no list of which models are old: `tadu assessment list --all --without example-labs/reader-6`.

### Looking again

When the same model assesses a record again, tadu writes `replaces` with the id of its earlier assessment, and only the new one counts. The old file stays.

There is one exception. If the new look only read the text and the earlier one did more, nothing is replaced and both count, so a thorough disagreement cannot be erased by a quick agreement.

Another version, even of the same maker, is another model: it replaces nothing. If it agrees where the older version disagreed, the record stays under `disagree` until someone settles it. That difference is what the list exists to show. Two machines that replace the same assessment at once leave two that count, and the worse one decides the group.

### Ending a disagreement

- **The model was right:** correct the record as today (a new fact that supersedes, `finding set` or `--corrects`, `check set`). Its assessments become outdated, or the old record leaves the queue.
- **The model was wrong:** `settle`, with the reason. The disagreement stays in the file and in `show`.
- **The model changes its mind** after an equal or deeper look: its new assessment replaces the old one.

An agent may settle an assessment of a finding, a check or a claimed fact. For a verified fact only a person may: `settle` refuses (exit 1) an `agent:` name there.

## How it combines with the existing states

| record and state | in the queue | why |
|---|---|---|
| fact: claimed, current, stale | yes | a stale fact needs a newer reading, so its line says `stale` |
| fact: superseded, retracted, refuted, dropped | no | no longer stated |
| finding: held, review | yes | `review` is shown; the finding's own review comes first |
| finding: corrected | no | another finding took its place |
| check: answered, not-found, unanswered | yes | |
| check: pending | no | there is no result to judge yet |

Assessments of a record that leaves the queue stay on file, and `show` prints them. They do not pass to the successor, which says something else.

Nothing goes the other way. An assessment does not change a fact's state, a finding's status or `strength`, or a check's `status`. A verified fact with a disagreement is still verified and may still be cited.

## Doctor and prime

| code | severity | message |
|---|---|---|
| A001 | error | an assessment names a record or an earlier assessment that does not exist |

V001 to V004 and V015 cover the files as they do for findings: unreadable or invalid, newer version, not canonical, wrong name, a line that looks like a secret.

`doctor` does **not** report disagreements, doubts, outdated assessments or records nobody has assessed. They are work to do, not damage to the files, and one real repository already prints more than 250 warnings. `prime` adds one line for a collection that holds assessments, with the sizes of the groups and the command that lists them.

## Compatibility

- Fact, finding and check files, their schemas, seals and the history check stay as they are. Collections are valid without a change.
- An older tadu ignores the folder, so machines can be upgraded in any order.
- The output of every existing command stays the same on a collection without assessments, apart from help text.

## What is reused

The record kind table, canonical text, exclusive creation, guarded rewrite, lock, index, id prefixes, topic and person filters, person rules, secret scan, `fact_status`, `finding_status`, `finding_supports`, `seen_digest` and the normal form. New: the validator, the wider fingerprint, the grouping and the five subcommands. `record_problems` and `fmt` learn the third kind.

## Alternatives rejected

- **An average or a weighted score.** It hides the disagreement the list exists to show.
- **Reusing the digest in `seen` as it is.** It misses changes of evidence. Widening it instead would put every existing finding up for review.
- **A list of models with their age or quality in tadu.** It would be out of date within weeks. `--without` and the date do the job.
- **Doctor warnings for disagreements.** See above.
- **Hiding or encrypting the files.** Whoever can run tadu can read them, so it would only look safe.
- **A verdict "could not judge".** A model that could not open the evidence records a doubt that says so, or nothing.
- **Sealing assessments.** Nothing is proved with them, and git keeps the history.

## Phases

All run in one go after approval. Each passes the full gate.

| phase | content | done when |
|---|---|---|
| 1 | the record, `brief`, `add`, A001, `fmt`, schema | a fact, a finding and a check can be assessed; the fingerprint table holds |
| 2 | `settle`, `show`, `list`, the `prime` line | the list tests pass |
| 3 | format and command documentation, changelog, push, both machines updated | the gate is green on `main` and both machines run that commit |
| 4 | in the private repository: a first pass over one matter's findings and checks, opening the evidence | every one has an assessment, and the owner has the list of what is not clear |

## Acceptance tests

One invented repository, driven through the command line:

1. **Nothing else moves.** Assess a verified fact, a claimed fact, a finding and a check. Every other file keeps its bytes, the seal holds, and the output of the existing read commands is identical before and after, except `prime`.
2. **Fingerprint.** Each row of the change table, both ways, and an edit that is undone.
3. **Stale reading.** Change the record between `brief` and `add`: `add` refuses and writes nothing.
4. **Consistency.** `agree` at 79, `disagree` at 50, confidence 101, `opened` without `looked_at` and a model without a maker are refused. Confidence 0 and `independent: false` survive the canonical form.
5. **Order.** One record per group comes out in the stated order. Five agreements at 100 do not hide one disagreement. Two models of one maker count as one, and an agreement that only read the text counts as none.
6. **Looking again.** The same model replaces its own opinion, another version does not, and a text-only look does not replace a deeper one.
7. **Settling.** It needs a reason, refuses an agreement, refuses an `agent:` name on a verified fact and accepts it elsewhere, takes the record out of `disagree`, and a new disagreement brings it back.
8. **Blindness.** With a disagreement on file that contains a marker word, neither the marker nor the verdict appears in `brief`, `add`, `list --blind`, `doctor` or the `show` and `list` commands of facts, findings and checks. `prime` shows group sizes and names no record.
9. **Never verifies.** With every model at 100, a claimed fact is still claimed, and `fact list --current` does not show it.
10. **Never runs.** A check whose `how` would create a file, and an assessment whose `reason` would: no subcommand creates it.
11. **Doctor.** An unknown `of` gives A001. A disagreement, a doubt, an outdated assessment and an unassessed record give no message.

## Decision of the owner

**Who may settle a doubt or disagreement that turned out to be mistaken. Decided 2026-12-17: an agent may, with a written reason and its name, for findings, checks and claimed facts. For a fact that a person has verified, only a person may.** Only a person in every case would leave each mistaken objection waiting for the owner. Always an agent would let one model dismiss another's objection to something the owner signed. As with `fact verify`, tadu cannot tell whether an agent typed a person's name.

## Calls made here, approved with the design

- The percentage is the chance that the record is right; below 80 a model cannot say it agrees.
- Two makers are enough to call a record looked at.
- `doctor` says nothing about opinions.
- Facts that a person verified are in the list too, after everything else in their group.
- Any model's disagreement counts, however old the model, until the record changes or someone settles it.
