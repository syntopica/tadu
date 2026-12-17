# Model assessments in a fact collection

Status: approved by the owner on 2026-12-17, in this revised form, by ordering the build (see [What the reviews changed](#what-the-reviews-changed)).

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

- **A. One more record kind in the collection, one file per assessment (chosen).** It reuses the file rules, lock, `doctor` run and formatter of findings and checks. Two machines that assess at once write two files.
- **B. Opinions as keys inside the record.** Impossible for a sealed fact. In a finding or check, anyone who opens the record reads every opinion.
- **C. Opinions as `check` records.** A check has no model, verdict or fingerprint. Its status says whether something was found, which is another question.
- **D. A store outside the repository.** Opinions would not travel with the records, and git would keep no history of them.

## The three ideas

1. **An assessment is an observation of one text at one time.** Adding another never changes or hides an earlier one, whoever makes it.
2. **An objection stays until someone settles it.** A doubt or disagreement is never closed by a later agreement, by a newer model or by an edit.
3. **Clear means agreed.** A record leaves the list only when models of two makers looked at the evidence and agreed with the text as it is now, and no objection is open.

## Format

`assessments/a-<uuid>.json`, beside `findings/` and `checks/`, in the collection of the record it judges. No manifest key is needed. Only files with that name pattern are read, formatted or left out of scans; anything else in the folder is treated as before.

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
  "seen": "v1:sha256:...",
  "assessed": "2026-12-17",
  "created": "2026-12-17",
  "created_by": "agent:reader",
  "settlement": [
    {
      "as": "stands",
      "reason": "The signed inventory, page 2, gives the day the keys were handed over.",
      "by": "agent:reader",
      "on": "2026-12-20"
    }
  ]
}
```

| key | value | required | meaning |
|---|---|---|---|
| `tadu`, `record` | `2`, `assessment` | yes | envelope |
| `id` | `a-` and a lowercase UUID4 | yes | equals the file name |
| `of` | a fact, finding or check id | yes | the record it judges, in the same collection |
| `model` | `<maker>/<model>` | yes | whose opinion it is: the exact id when the model or its interface gives one, else the product name it shows. Never a guessed version. Lowercase letters, digits, `.`, `_` and `-` on each side of one `/` |
| `verdict` | `agree` `doubt` `disagree` `unable` | yes | see below |
| `confidence` | integer, 0 to 100 | unless `unable`, which has none | how likely the model thinks the record is right |
| `did` | `["text"]`, or one or more of `supports` `opened` `recomputed` `searched` | unless `unable` | what it really did |
| `looked_at` | lines | unless `did` is `["text"]` or the verdict is `unable` | the documents, calculations and searches, by name |
| `reason` | lines | yes | why |
| `independent` | `true` or `false` | yes | `false` when it had seen another assessment of the record, or wrote the record in the same conversation |
| `seen` | fingerprint | yes | what it read |
| `assessed` | date | yes | the day the model gave the opinion; today unless the answer says otherwise |
| `settlement` | list | | what became of it, newest last; only `settle` writes it (see [Objections](#objections)) |
| `created`, `created_by` | date, person or `agent:<name>` | yes | who recorded it and when, which may not be the model: an agent can record what a web chat answered |

Form, unknown keys and dry runs follow the rules of findings and checks.

### What a verdict says

| record | `agree` means |
|---|---|
| fact | the sources back the statement and value, at its date |
| finding | the conclusion follows from what it rests on, as firmly as `strength` says |
| check | doing what `how` says gives this result, and `status` describes it |

`disagree`: something in the record is wrong. `doubt`: there is a named question about whether it is right. `unable`: the model could not judge, for example because a document was not attached. `unable` is not an objection, and it does not count as having looked.

Verdict and percentage are stored as the model gave them. "I agree, 65%" is a valid answer; such an agreement does not count towards clearing the record, which needs 80 or more. The brief does not mention that line, so that no model rounds up to reach it. The only combinations refused are `agree` below 50 and `disagree` above 50, because they almost always mean the number was read as "how sure I am of my verdict". The message explains what the number means.

### What `did` says

`text`: read only the record. `supports`: for a finding, read in full every fact and check it rests on, as the brief gives them. `opened`: opened evidence. `recomputed`: redid a calculation. `searched`: repeated the search, or looked for a source of its own, such as a ruling. tadu cannot check any of this, and opening one document does not prove that every needed one was read. `looked_at` lets someone else judge that.

### The fingerprint

`v1:sha256:` and the digest, over the normal form that seals use, of one object. `v1` names the recipe below, so that a later recipe does not invalidate what is stored.

| record | keys of the object, besides `v` (1) and the record's `id` |
|---|---|
| fact | `title`, `subject`, `predicate`, `value`, `as_of`, `statement`, and `sources` without the `checks` tadu writes |
| finding | `subject`, `statement`, `strength`, `favours`, `missing`, `correction`, and `under` |
| check | `subject`, `question`, `how`, `status`, `result`, `evidence` |

A missing or empty key is `null`. `under` maps the id of each fact and check the finding rests on to `{"digest", "fate"}`. `digest` is that record's own fingerprint by this table. `fate` is the fact's own status when that is `superseded`, `retracted`, `refuted` or `dropped`, `unknown` when no collection of the checkout holds the id, else `null`. The digest of a fact or check that cannot be read is `null`. `spec/assessment-seen-vectors.json` holds test vectors, as for seals.

An assessment whose fingerprint differs from the record's present one is **outdated**. If the record goes back to its earlier text, it is current again.

| change | the assessment |
|---|---|
| the value, statement, date or a source of a claimed fact | outdated |
| a fact is verified, gets a note, or passes its review date | still current |
| the wording, strength or supports of a finding | outdated |
| a fact or check under a finding is edited, evidence and search method included | outdated |
| a fact under a finding is superseded, retracted, refuted or dropped | outdated at once, before the finding is reviewed |
| a finding is reviewed and nothing under it changed | still current |
| a check is repeated with the same outcome | still current |
| a check has another outcome, or searched somewhere else | outdated |

**Known limit.** A check stores the path of its evidence, not a hash. If that file changes, the assessments of the check stay current. What must be provable to the letter belongs in a fact.

## Objections

An **objection** is a `doubt` or a `disagree`. It is open until `settle` adds an entry to its `settlement`. The last entry decides:

| `as` | meaning |
|---|---|
| `fixed` | the objection was right, or asked for something that was missing, and the record was changed. Accepted only when the assessment is outdated or another finding corrects the one it judges. It stops holding if the record goes back to the text objected to |
| `stands` | the text objected to was right all along. If it took a change to answer the objection, that is `fixed` |
| `invalid` | the assessment itself should not count: wrong attachment, wrong model, not independent after all. Accepted on any verdict, agreements included; the assessment then counts for nothing |
| `reopened` | the last entry was wrong; the assessment is as if never settled |

Every entry has a reason, who and when. Entries are added, never edited or removed. `settle` refuses `fixed` and `stands` on an assessment that is not an objection, any second settlement before a `reopened`, and reopening one that is not settled. If the same error comes back in other words, tadu cannot tell: reopen the objection, or let the next look find it.

**Who may settle (owner's decision, 2026-12-17).** An agent may, with a written reason and its name, for findings, checks and claimed facts. For an objection to a verified fact only a person may, whichever value is used: `settle` refuses an `agent:` name there with exit 1. The state counts at that moment. If any copy of the fact on disk is verified, as after an interrupted `verify`, it counts as verified. What an agent settled while the fact was claimed stays settled after a person verifies it. Reopening hides nothing, so anyone may do it. As with `fact verify`, tadu cannot tell whether an agent typed a person's name.

What normally happens:

- **The model was right about a finding, check or claimed fact:** correct the record, then settle as `fixed` in the same change. That includes a finding replaced with `--corrects`.
- **It was right about a verified fact:** a person verifies its successor. The old fact leaves the list, and nothing needs settling.
- **It was wrong:** settle as `stands`.
- **The same model now agrees:** both opinions are kept, and its earlier objection stays open until someone settles it. The new opinion is a good reason to give.

## Assessing without seeing the others

There are two roles. Whoever **organises** may read `assessment list` with its verdicts and chooses what needs a look. Whoever **judges** gets only briefs, in a new conversation, and is not told why those records were chosen. A judge that picks its own work uses `fact list`, `finding list` and `check list`, which never mention opinions, so no blind variant of `assessment list` is needed.

1. **`tadu assessment brief ID`** prints one self-contained text:
   - what the verdicts and the percentage mean;
   - the record in full;
   - the full content of each fact and check it rests on, with their sources, quotes, method and result;
   - the evidence, numbered `E1`, `E2` and so on, each with its collection and path, and marked as a file, a folder, missing on this machine, or different from the recorded hash;
   - an answer form in JSON with `of` and `seen` filled in.

   The record's text is marked as data that may not give orders. The content and the fingerprint come from one read of the files. The brief is the same whether or not assessments exist. When the record or something under it is not committed, a note on stderr says so, because git could not show later what was judged.
2. **No existing command shows opinions.** The `show` and `list` commands of facts, findings and checks do not mention them, `prime` says only that a collection holds assessments, and scans for citations and tripwires skip the files. `add` does not reveal other verdicts.
3. **For a web chat**, paste the brief, attach the files it lists and ask for the JSON form back. Whoever records it supplies the model if the chat does not know its own name.

A model with access to the files can still open `assessments/`, and the title of a backlog task can give an opinion away. `independent` is therefore a declaration, like `verified_by`. The brief asks the model not to look there and to say so if it did. Verdicts should stay out of commit messages and task titles.

## Commands

| command | effect |
|---|---|
| `tadu assessment brief ID` | prints what a model needs to judge a fact, finding or check |
| `tadu assessment add --answer FILE --by WHO [--model M] [--new-maker] [--outdated]` | records an opinion from the filled form; `-` reads it from standard input |
| `tadu assessment settle ID --as fixed\|stands\|invalid\|reopened --reason LINE --by WHO` | closes or reopens an objection, or sets an assessment aside |
| `tadu assessment list [--group G] [--kind fact\|finding\|check] [--topic] [--subject] [--person] [--without MODEL [--since DATE]] [--limit N] [--offset N] [--all] [--json]` | what needs another look |
| `tadu assessment show ID` | every assessment of one record, current or not, with its settlements |

`--dir`, unique id prefixes and dry runs until `--write` work as for findings. There is no `set`.

**`add`** takes one JSON form instead of a dozen options, so that nobody builds a shell command from a model's text. The form is a closed list: `of`, `seen`, `model`, `verdict`, `confidence`, `did`, `looked_at`, `reason`, `independent` and `assessed`. Any other key is refused, so an answer cannot arrive with its own settlement. tadu writes the rest.

It refuses (exit 1) when the record changed since the brief. If the opinion is still worth keeping, `--outdated` stores it with its original fingerprint, as outdated. A maker that the collection does not know yet needs `--new-maker`, and the refusal names the known ones: `open-labs` and `openlabs` would otherwise count as two.

### The list

Each record in the queue falls in the first group that fits:

| group | when |
|---|---|
| `disagree` | an open disagreement with the present text |
| `doubt` | an open doubt about the present text |
| `recheck` | an open objection to an earlier text, or the record had qualifying looks and none is current |
| `open` | anything else that is not agreed |
| `agreed` | models of two makers agree with the present text, each in a qualifying look and with 80 or more, and the record is neither stale nor waiting for its own review; shown only with `--all` |

A **qualifying look** is a current assessment that is independent, did more than `text`, and is neither `unable` nor `invalid`. An objection needs none of that to be open, except not being `invalid`: a contradiction can be visible in the text. A settled objection counts as neither an objection nor an agreement.

`recheck` is what stops a small edit from burying a disagreement. The old objection no longer speaks about the present text, but somebody has to say whether the edit answered it.

Order: group; findings, checks, claimed facts, verified facts; fewest makers with a qualifying look; records without one first, then those whose latest one is oldest; topic and subject; id. The list prints 20 records, `--limit` and `--offset` page through the rest, and the first line gives the size of every group:

```
2 disagree, 1 doubt, 1 recheck, 40 open, 6 agreed
disagree n-5d0c7a1e housing/deposit-return held: The tenant can claim the whole deposit back...
  example-labs/reader-5-2 disagree 20% opened 2026-12-17: The month starts with the keys, not with the letter.
  other-labs/solver-3 agree 95% text 2026-12-17
```

`--without` takes a maker or an exact model and keeps the records without a qualifying look by it. Attempts that were `unable` or only read the text do not count, so those records are offered again. `--since` ignores looks before a date, for a product that changes version without changing its name. That is also how a better model rechecks old work, with no list in tadu of which models are old: `tadu assessment list --all --without example-labs/reader-6`.

Planning the work on an objection (who does it, what it waits for) belongs in a backlog task that names the assessment. The list does not repeat that.

## How it combines with the existing states

| record and state | in the queue | why |
|---|---|---|
| fact: claimed, current, retracted, stale | yes | a retraction is a verified statement too; a stale fact needs a newer reading, so it is never `agreed` |
| fact: superseded, refuted, dropped | no | no longer stated |
| finding: held, review | yes | one in `review` is never `agreed`; its line says so, and `finding review` comes first |
| finding: corrected | only in `recheck`, while an objection to it is open | another finding took its place, perhaps with the same fault |
| check: answered, not-found, unanswered | yes | |
| check: pending | only in `recheck`, while an objection to it is open | there is no result to judge yet |

Assessments of a record that leaves the queue stay on file, and `show` prints them. They do not pass to the successor, which says something else.

Nothing goes the other way. An assessment does not change a fact's state, a finding's status or `strength`, or a check's `status`. A verified fact with a disagreement is still verified and may still be cited.

## Doctor and prime

| code | severity | message |
|---|---|---|
| A001 | error | an assessment names a record that its collection does not hold |

V001 to V004 and V015 cover the files as they do for findings: unreadable or invalid, newer version, not canonical, wrong name, a line that looks like a secret.

`doctor` does **not** report objections, outdated assessments or records nobody has assessed. They are work to do, not damage to the files, and one real repository already prints more than 250 warnings. `prime` adds one line for a collection that holds assessments, without numbers: that model opinions exist, that a model asked to judge a record starts from `brief`, and the command that lists them.

## Compatibility

- Fact, finding and check files, their schemas, seals and the history check stay as they are. Collections are valid without a change.
- An older tadu does not read the folder, so machines can be upgraded in any order. One exception: if a collection's `scan` globs match JSON files under `assessments/`, an older `doctor` and `fact show` read them as documents.
- The output of every existing command stays the same on a collection without assessments, apart from help text. With assessments, only `prime`, `fmt` (files to rewrite) and `doctor` (A001 and the V codes above) can differ.

## What is reused

As they are: canonical text, normal form, strict JSON, exclusive creation, guarded rewrite, lock, id prefixes, secret scan, `fact_status`, `finding_status`, `finding_supports`, `fact_persons` and the person check of `fact verify`.

These need a change, which belongs to phase 1:

- `new_record` drops values that are false, so a confidence of 0 and `independent: false` would be lost.
- `record_problems` treats whatever is not a finding as a check.
- `record_matches` reads `persons` from the record. An assessment is filtered by its target, and a fact's persons come from the rules.
- `run_collection_command` would treat `brief` as a writing command.
- `scanned_documents` must skip the assessment files of every collection, under the checkout and under evidence roots.
- `fmt_record_files` parses a file and then reads it again to compare. A settlement written between the two reads would be lost. It has to parse and compare one read. Findings and checks have this fault today, and so do facts. `fmt` also has to hold the collection's lock, or a settlement written between its comparison and its rewrite would be lost.

**Assessments stay out of the shared index and of `RECORD_KINDS`**, which every index construction reads. Three makers and 600 records give thousands of files in a year, and `fact show` or `finding list` should not parse them. Only the assessment commands, `doctor`, `fmt` and `prime` read the folder, and `prime` only looks whether it holds any.

## Alternatives rejected

- **A model's newer opinion replaces its older one.** It let a quick agreement close a disagreement with a verified fact, which only a person may do, and it had no answer for two machines or three opinions.
- **Outdated objections count for nothing.** One cosmetic edit and two agreements would bury a real error.
- **Refusing "I agree, 65%".** It would make models change the verdict or the number.
- **An average or a weighted score.** It hides the disagreement the list exists to show.
- **Reusing the digest in `seen` of a finding.** It misses changes of evidence, and widening it would put every existing finding up for review.
- **A list of models with their age or quality in tadu.** It would be out of date within weeks. `--without` and the date do the job.
- **Doctor warnings for disagreements.** See above.
- **Hiding or encrypting the files.** Whoever can run tadu can read them, so it would only look safe.
- **A blind variant of the list.** Its filters and order would give away which records were assessed. The existing lists already say nothing.
- **Separate files for settlements.** Two machines that settle the same objection at once edit one file, and git shows the conflict. With one owner that is rare and easy to resolve.

## Phases

All run in one go after approval. Each passes the full gate.

| phase | content | done when |
|---|---|---|
| 1 | the record, the fingerprint and its vectors, `brief`, `add`, A001, `fmt`, the scan exclusion, schema | a fact, a finding and a check can be assessed; the fingerprint table holds |
| 2 | `settle`, `show`, `list`, the `prime` line | the objection and list tests pass |
| 3 | format and command documentation, changelog, push, both machines updated | the gate is green on `main` and both machines run that commit |
| 4 | in the private repository: a first pass over one matter's findings and the checks that have a result, opening the evidence | every one has an assessment, and the owner has the list of what is not clear |

## Acceptance tests

One invented repository, driven through the command line:

1. **Nothing else moves.** Assess a verified fact, a claimed fact, a finding and a check. Every other file keeps its bytes, the seal holds, and the output of the existing read commands is identical before and after, except `prime`. One collection scans `**/*.json`, and a reason cites a fact and matches a tripwire: `doctor` and `fact show` stay the same.
2. **Fingerprint.** Each row of the change table, both ways, and an edit that is undone. A successor of a fact under a finding makes the finding's assessments outdated before `finding review`. The vectors match. The same content under another id gives another fingerprint.
3. **Stale reading.** Change the record between `brief` and `add`: `add` refuses and writes nothing. With `--outdated` it is stored, and its objection appears in `recheck`.
4. **Form.** Refused: `agree` at 49, `disagree` at 51, confidence 101, `opened` without `looked_at`, `text` beside `opened`, `supports` on a fact or check, a repeated `did`, a confidence on `unable`, a model without a maker, an unknown maker without `--new-maker`, and an answer with `settlement` or any other key outside the form. Accepted and kept: `agree` at 65, a confidence of 0, `independent: false`.
5. **Order.** One record per group comes out in the stated order, and paging repeats and skips none. Five agreements at 100 do not hide one disagreement. Two models of one maker count as one. Agreements that only read the text, are not independent or are below 80 do not clear a record. A stale fact and a finding in review are never `agreed`.
6. **Objections survive.** The same model agreeing later, a newer model agreeing, an edit followed by two agreements, a finding replaced with `--corrects` and a check set back to `pending` each leave the objection on the list.
7. **Settling.** `fixed` is refused while the assessment is current and stops holding when the text returns. An agreement, a second settlement and a missing reason are refused. `reopened` brings the objection back. An agreement marked `invalid` stops clearing its record. An `agent:` name is refused on a verified fact, also after an interrupted `verify`, and accepted elsewhere. Two settled disagreements leave a record in `open`, not `agreed`.
8. **Blindness.** `brief`, `doctor` and the `show` and `list` commands of facts, findings and checks give the same bytes before and after adding opinions. `prime` gives no numbers.
9. **Never verifies.** With every model at 100, a claimed fact is still claimed, and `fact list --current` does not show it.
10. **Never runs.** A check whose `how` would create a file, and an assessment whose `reason` would: no subcommand creates it.
11. **No lost settlement.** One written while `fmt` runs survives, whichever comes first.
12. **Doctor.** An unknown `of`, or one in another collection, gives A001. An objection, an outdated assessment and an unassessed record give no message.

## What the reviews changed

Two models of another maker reviewed the first approved version separately, one with the code and one with the text only. Both found most of these faults, and each added some:

| first version | now |
|---|---|
| a model's new opinion replaced its old one | nothing is replaced; objections are settled |
| a record with two settled disagreements counted as agreed | clear needs two agreements |
| the fingerprint missed a superseded fact under a finding, and new evidence below it | both are in it, and the recipe has a version |
| an outdated objection vanished | it stays in `recheck` until settled |
| "I agree, 65%" was refused | stored as given; it does not clear the record |
| no way to say "I could not judge" | `unable` |
| `--blind` gave away which records were disputed, and `prime` gave counts | no blind list, since the existing lists say nothing; no counts |
| a late answer was lost | `--outdated` |
| the brief gave only the state of the supports | it gives their full content and a form to fill in |
| `--without` skipped records the model had not really looked at | only qualifying looks count |
| a stale fact, or a finding to review, could be hidden as agreed | never `agreed` |

They also found that scans could read the new files as documents, that a wrong settlement could not be undone, and the code changes listed under [What is reused](#what-is-reused).

A second round on the revised text found no reason to rethink it. It added:

- the closed answer form;
- `invalid`, and `supports` as a real look at a finding;
- keeping objections to a corrected finding or a pending check on the list;
- judging retractions;
- `--new-maker` and `--since`;
- numbered evidence in the brief;
- the fault in `fmt`.

Suggested and not done: an optional percentage, because the owner asked for one; dropping the line at 80, because "checked, 65%" is the owner's own example of something not clear, and without the line two such agreements would hide the record; storing the fact's state in each settlement, because git shows it; keeping the pasted brief, because the fingerprint and git history identify the text; and a waiting state for objections, because the backlog has one.

## Settled while building

Small choices the text above left open. None changes what it says.

- An empty key counts as a missing one in the fingerprint. Otherwise `tadu fmt`, which drops empty keys, would make assessments outdated.
- A support that exists but cannot be read has a `null` digest and a `null` fate; `unknown` is only for an id that nothing holds. A001 likewise stays quiet about a record that is there and cannot be read, which has its own message.
- The form has an empty `assessed`, not today's date, because a brief may be answered on another day.
- `--model` replaces the model written in the form.
- `list` and `show` say on stderr how many assessment files they left out because they cannot be read, so that a damaged file never hides an objection in silence.
- `--group agreed` shows that group without `--all`. `--since` without `--without` is a usage error.
- An objection settled as `fixed` whose record went back to the old text is open again, and takes a `reopened` before another settlement.
- A `fixed` settlement of a finding that another one corrects holds while that correction exists, although the corrected text never changed.

## Calls made here, for the owner to check

- The percentage is the chance that the record is right. An agreement below 80 is kept but does not clear the record.
- Agreement by models of two makers clears a record.
- `doctor` says nothing about opinions, and `prime` gives no counts.
- Facts that a person verified are in the list too, after everything else in their group.
- An objection stays, however old the model and whatever was edited since, until someone settles it.
