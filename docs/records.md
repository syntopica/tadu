# Facts, checks, findings and assessments

A task says what to do. When the work depends on what is true, such as a date in a letter or what
was searched for, tadu keeps that in four more records, so the next agent or person finds it with
its evidence instead of working it out again. They live in a collection: a directory with a
`tadu-facts.json`, inside a git checkout, with or without a backlog beside it.

## Which record to use

| You have | Record | Made by | Who closes it |
| -------- | ------ | ------- | ------------- |
| something to do, decide or wait for | [task](commands.md#add), `t-` | `tadu add` | `tadu close`, with evidence |
| something a source says: a date, an amount, a status, a rule | [fact](commands.md#fact), `f-` | `tadu fact add` | a person, with `tadu fact verify` |
| a question you looked into, "not there" included | [check](commands.md#check), `c-` | `tadu check add` | nobody: repeat it and `tadu check set` |
| a conclusion or advice drawn from facts and checks | [finding](commands.md#finding), `n-` | `tadu finding add` | nobody: review, change or correct it |
| what a model thinks of one of those three | [assessment](commands.md#assessment), `a-` | `tadu assessment add` | `tadu assessment settle`, when it objects |

- If you can quote a source for it, it is a fact. If you had to reason, it is a finding.
- An agent adds facts as `claimed`. Only a person verifies one, and a verified fact is never edited:
  a correction is a new fact with `--supersedes`, which a person verifies too.
- An assessment never changes the record it judges, and never verifies a fact, however many models
  agree.
- tadu calls no model and never runs what a record says: `how` is for whoever repeats the check.

## One example with all five

An office wants to know whether the repair of its heater is still under warranty. The commands run
as they are in a git checkout with these two files, except that tadu makes new ids: use the ones it
prints.

`facts/tadu-facts.json`. An evidence root is relative to the collection:

```json
{
  "tadu": 2,
  "record": "fact",
  "name": "office",
  "topics": { "equipment": "What the office owns" },
  "predicates": {
    "delivered-on": { "value": "date" },
    "warranty-months": { "value": "number" }
  },
  "evidence_roots": { "papers": "../papers" }
}
```

`papers/invoice-118.txt`:

```text
Invoice 118
Office heater, model H-20
Delivered on 2024-03-04
Warranty: 24 months from delivery
```

**The fact.** An agent claims it with its source, and Alex reads the invoice and verifies it:

```bash
tadu fact add --topic equipment --subject heater --predicate delivered-on --value 2024-03-04 \
  --as-of 2024-03-04 --title "The heater was delivered on 2024-03-04" \
  --statement "Invoice 118 gives the delivery day." --by agent:reader \
  --source-kind document --root papers --path invoice-118.txt \
  --issuer "Example Heating" --quote "Delivered on 2024-03-04" --write
tadu fact check f-9c67e1bd
tadu fact verify f-9c67e1bd --by alex --write
```

**The check.** It found nothing, and that is worth keeping:

```bash
tadu check add --topic equipment --subject warranty-extension \
  --question "Was the warranty extended?" --how "Read every file in papers/" \
  --status not-found --result "No paper mentions an extension." --by agent:reader --write
```

**The finding.** It rests on both:

```bash
tadu finding add --topic equipment --subject heater-repair --strength firm \
  --statement "The repair is no longer under warranty: it ended on 2026-03-04." \
  --fact f-9c67e1bd --check c-ee416c52 --by agent:reader --write
```

**The task** that follows from it (`tadu init` creates the backlog that holds it, once):

```bash
tadu init --write
tadu add --title "Ask for a price to repair the heater" --category general --write
```

If a letter that extends the warranty turns up later, the check changes and `doctor` asks for a
review of the finding (N003):

```bash
tadu check set c-ee416c52 status=answered "result=A letter of May 2025 adds 12 months." --write
tadu doctor .
tadu finding review n-b137feb6 --by agent:reader
```

The review shows what moved. If the conclusion still holds, repeat it with `--write`. Here it does
not: change it with `tadu finding set`, or add another with `tadu finding add --corrects`.

## The life of an assessment

A second reader often sees what the author missed. The cycle keeps each opinion until someone
answers it.

1. **Brief.** `tadu assessment brief n-b137feb6 > brief.txt` prints all a model needs to judge the
   record, and a form at the end. Give it to the model in a new conversation, with the files it
   lists. It names the other records on the same subject or topic: give the model one when it asks.
   It mentions no earlier opinion: do not add one.
2. **Add.** Save the filled form and record it. `--new-maker` is only for the first model of a
   maker:

   ```bash
   tadu assessment add --answer answer.json --by agent:reader --new-maker --write
   ```

   Say the model answered `doubt`, 60 %: "The delivery day is proved, but nothing here says how long
   the warranty lasts."

3. **List.** What needs an answer, worst first:

   ```bash
   tadu assessment list --group disagree --group doubt
   tadu assessment show a-27204761
   ```

4. **Correct.** Open the evidence again and decide who is right: the model can be wrong too. Here it
   is right, so the finding gets the fact it lacked:

   ```bash
   tadu fact add --topic equipment --subject heater --predicate warranty-months --value 24 \
     --as-of 2024-03-04 --title "The heater's warranty lasts 24 months" \
     --statement "Invoice 118 counts them from delivery." --by agent:reader \
     --source-kind document --root papers --path invoice-118.txt \
     --issuer "Example Heating" --quote "Warranty: 24 months from delivery" --write
   tadu finding set n-b137feb6 "facts+=f-7870ca52" --write
   ```

5. **Settle.** Say what became of the objection:

   ```bash
   tadu assessment settle a-27204761 --as fixed --by agent:reader --write \
     --reason "Added the 24 months of the invoice."
   ```

| `--as` | When |
| ------ | ---- |
| `fixed` | the objection was right and the record is corrected; refused while the record still says the same |
| `stands` | the record was right all along; the reason says why |
| `invalid` | the opinion must not count: wrong file, wrong model, or not independent |
| `reopened` | an earlier settlement was wrong |

Leave an objection open when a document or a person's decision is missing, and record what is
missing as a task or in the finding's `missing`. An objection to a verified fact is settled only by
a person.

After the correction the record is listed under `recheck`: the opinion was about the earlier text,
and a new brief can be judged when it matters. The groups are `disagree`, `doubt`, `recheck`, `open`
(not looked at enough yet) and `agreed`, which the list hides unless asked.

Every option is in [commands.md](commands.md#fact), what `doctor` reports in
[doctor.md](doctor.md#finding-codes), and the files in
[facts-format.md](../spec/facts-format.md).
