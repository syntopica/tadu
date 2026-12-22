# Closing the source of a task: adopt, settle and providers

Status: approved by the owner on 2026-12-21, implemented on 2026-12-22 (`5348b74..7a622e4`). Not
rolled out: no provider is configured on any machine yet.

## Why

Work often starts in another system: a message, an issue, a ticket. Today it is
copied into tadu by hand and then closed twice, once in tadu and once where it
came from. The second close is easy to forget and tedious to do.

## Goals

- Turn one item of another system into a task, on request.
- Complete that item by itself once all its tasks are done.
- Let any system take part through a small external program, so tadu holds no
  code for a private one.

## Non-goals of the first version

- Importing lists, or creating items in the other system.
- Copying titles, comments, dates or states between the two.
- Changing a task because its source changed. That is reported only.
- Webhooks, a daemon, or closing the source inside `tadu close`.
- Format 1 backlogs.

It has failed, even if it works, when it closes something a person had reopened,
closes something because a repository or provider could not be read, or puts
private text in a public backlog.

## Approaches

- **A. A periodic command (chosen by the owner, 2026-12-21).** Compares each
  link with its source and completes what is due. Late by minutes; a failed run
  is repaired by the next.
- **B. `tadu close` calls the source.** Immediate, but misses closes that arrive
  by git, and needs a retry queue.
- **C. A bridge outside tadu.** Quickest, but no base for other systems.

## Words

- **Source**: an item of another system, named `PROVIDER:ID`. tadu never reads
  meaning into the ID.
- **Provider**: a program that answers for one system.
- **Link**: the private record joining one source to one or more tasks.
- **Mark**: a random `urn:uuid:` in the `links` of a task, one per task, so it
  says nothing in a public backlog, not even that two tasks share a source.
- **Revision**: an opaque string from the provider. It changes whenever someone
  completes, dismisses or reopens the source, and never returns to an earlier
  value.

## Where things live

| What | Where | Why |
| ---- | ----- | --- |
| Providers | the user's own `config.toml` | names a program to run, so it is never read from a repository, a workspace or `--config` |
| Links | `source-links/<uuid>.json` beside `tadu-workspace.toml` | shared through the workspace's remote |
| Last result | the user's state directory | belongs to one machine and is never committed |

```toml
version = 1

[providers.mail]
command = ["/usr/local/bin/mailapp", "tadu-provider"]
auto = ["/home/ana/work"]   # workspaces that may complete; default none
```

A workspace not listed in `auto` only gets a report of what would be completed.
Whoever can push to a listed workspace can complete sources, so the setup
documentation says to list only private repositories the user controls.
`command` must be an absolute path. `[providers]` is parsed apart from the
option tables, which would reject it.

```json
{
  "version": 1,
  "source": "mail:<opaque id>",
  "revision": "r1",
  "tasks": [{ "repository": "shop", "task": "t-...", "mark": "urn:uuid:..." }]
}
```

`repository` is a workspace key. A released link also has `released`, a date.

**The remote copy of a link is the only one that counts.** Otherwise a machine
that has not pulled could complete a source after another one added a task or
released the link. So `adopt` and `release` fetch the workspace, commit the link
on top of its remote branch without touching the working tree, and push. A
rejected push is retried once from a new fetch. If it still fails they say so,
and the change has not happened.

## Commands

All take `--workspace DIR` and are dry runs until `--write`. A dry run still
fetches, which updates remote-tracking branches and nothing else.

### `tadu adopt SOURCE --repository KEY (--title TEXT | --task ID)`

- Asks the provider for the source and prints its title and its `parts`: the
  separate things it asks for. Completing the source completes all of them, so
  the person sees what one task would stand for.
- `--title` adds a task, taking the same field options as `tadu add`; `--task`
  uses an existing open one, and is refused when the remote has it done or cancelled (one the remote
  does not have yet is accepted). Text from the source is never copied by itself.
- Writes the task and its mark first and pushes the link second. A crash between
  them leaves an ordinary task, and running it again with `--task` finishes the
  job. The task file is committed by the person, as always.
- Adopting a source that has a link adds the task to that link and stores the
  current revision. This is also how a reopened source is armed again.
- After the push it asks the provider again and warns if the source was
  completed meanwhile.
- Refuses a source that is already completed or missing, a repository that has
  no remote, and one the workspace gives no write access to.

### `tadu settle`

For every link not released, it reads the tasks, asks the provider and applies
the first row that matches:

| Source | Tasks | Result |
| ------ | ----- | ------ |
| provider failed, or `unknown` | any | reported, nothing changed |
| `missing` | any | reported, nothing changed |
| `completed` | all closed | settled, silent |
| `completed` | any other | reported: the source is closed, the tasks are not |
| `open`, revision differs from the link | any | held: someone decided on it since; reported |
| `open` | any cancelled | needs a person |
| `open` | any unreadable | waiting, reported with the reason |
| `open` | any open, or not on the remote yet | waiting, silent |
| `open` | all done | completed with `--write` in an `auto` workspace, else reported |

An invalid link (no tasks, or two active links for one source) is reported and
completes nothing.

**A task counts as done only on the remote.** settle asks the remote for its
default branch (or uses the workspace's `branch`), fetches it, and reads every
task of that repository from that one commit. It looks the task up by full ID,
archive included and without a date limit. The task is done only if there is
exactly one file, valid, in the closed place, and carrying the link's mark. Two
files, a broken file or a missing mark is unreadable. If the workspace itself
cannot be fetched, the run changes nothing and exits 2.

**Before each completion it fetches again** the workspace and that link's
repositories, and evaluates the row again. A task reopened in the seconds after
that is not seen in time: the source closes, and the next run reports it.

**settle stores no state it depends on.** Completing passes the link's revision,
and the provider refuses if it is no longer current. So:

- a crash or a lost answer after completing is harmless: the next run sees
  `completed`;
- if a person reopens the source after that crash, the revision differs and the
  link is held;
- two machines running it at once cannot complete a source twice.

One failing link never stops the others. Exit status: 0 when nothing needs a
person, 1 when something does, 2 when it could not run.

An unattended run must not hide its questions. `settle --write` saves its time,
result and counts, without IDs or text, and `tadu inbox --workspace` prints one
line from them: how many links need a person, or that settle failed, is more
than a day old or has never run on this machine. It prints nothing when no
provider is configured, and leaves the JSON output and the board as they are.

### `tadu release SOURCE`

Marks the link released: the source stays as it is and settle ignores it. This
is the "leave it open" answer for cancelled tasks; to close it, the person
closes it in its own system. The marks stay on the tasks and mean nothing
without the link. Adopting a released source starts a new link with only the new
task, which also repairs a link whose task or repository key moved.

## Provider protocol, version 1

tadu runs `command` without a shell, from a new empty directory and with its own environment,
writes one JSON object to standard input, closes it, and reads one from standard output. A non-zero
exit, a timeout (60 seconds), more than 1 MiB on standard output or on standard error, or an answer
that does not fit the schema or the requested IDs is a provider failure. At either limit the process
group is killed. The start of standard error appears in tadu's messages after a non-zero exit.
Failing during `complete` means the outcome is not known; the next run finds out.

```json
{"protocol": 1, "operation": "get", "ids": ["a"], "details": true}
{"protocol": 1, "items": [
  {"id": "a", "state": "open", "revision": "r1", "title": "Quote", "parts": ["Send the quote"]}
]}
```

```json
{"protocol": 1, "operation": "complete", "id": "a", "revision": "r1"}
{"protocol": 1, "result": "completed"}
```

- An ID is opaque: 1 to 1000 characters without control characters or surrogates; it may hold `:`
  and spaces. `protocol` is the integer 1 in every answer.
- One `get` asks at most 100 IDs. When a request for more than one fails, tadu asks again with one
  ID per request, unless the program could not start or ran out of time.
- `state` is `open`, `completed`, `missing` or `unknown`. A state the provider cannot map is
  `unknown`, never a guess.
- `revision` is 1 to 200 characters, required for `open` and `completed`; one sent with `missing` or
  `unknown` must still be valid.
- `title` (which may be null) and `parts` (which may be left out, but not null) come only with
  `details`, which only `adopt` asks for.
- `result` is `completed`, `changed` (the revision was not current, or the item is gone; nothing was
  done) or `refused` with a `reason`, not empty once control characters are removed.
- `complete` affects that one item and nothing else. After it, `get` says `completed` with a new
  revision.
- Checking the revision and completing must be one atomic step. A provider whose system cannot do
  that answers `refused`, so it can report but never close.

Everything a provider returns is untrusted text: length-limited, printed with control characters
removed and never run. `title` and `parts` are never stored. The `revision` is stored in the link
and pushed with it, so it must hold nothing private.

## Later, each with its own design

- Providers for GitHub Issues, Jira and Linear. The plan for each starts by
  finding out whether its API can close conditionally; if not, the owner decides
  whether a small window is acceptable there.
- Cancelling a source, and reopening one.
- Links to one part of a source.

## Left to the builder

File and symbol names, message wording, how fetches are grouped, and the JSON
output of the three commands, following the existing ones. The commands run
programs and use the network, so they are offered on the command line only, not
by the MCP server or the board. Tests use a fake provider and local git remotes,
with one test per table row plus: crash after completing, reopened after
completing, failed fetch, a stale checkout after another machine adopted or
released, a rejected push, a changed default branch, a task with two files, and
a provider defined in a workspace file being ignored.
