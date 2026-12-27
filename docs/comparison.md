# tadu and other tools

Several tools keep the work of coding agents, and for some projects another one is the better choice.
This page says which. It was checked on 2026-12-27 against the README and documentation of Backlog.md
2.1.0, Beads 1.4.2, Task Master 0.43.1, ticket 0.3.2 and git-bug 0.12.0; we have not measured them
against each other. If something here is wrong or out of date, please
[open an issue](https://github.com/syntopica/tadu/issues).

## Which one to choose

| If you want | Look at |
| ----------- | ------- |
| to review a specification, a plan and the acceptance criteria of each task before an agent writes code | [Backlog.md](https://github.com/MrLesk/Backlog.md) |
| many agents taking work from one shared queue at the same moment, with long chains of dependencies | [Beads](https://github.com/gastownhall/beads) |
| a requirements document turned into tasks by a model | [Task Master](https://github.com/eyaltoledano/claude-task-master) |
| one shell script and Markdown files, and nothing else | [ticket](https://github.com/wedow/ticket) |
| a bug tracker inside git that adds no files to the project and syncs with GitHub or GitLab | [git-bug](https://github.com/git-bug/git-bug) |
| issues that anyone can open, with notifications and discussion | GitHub Issues, which agents can use through [GitHub's MCP server](https://github.com/github/github-mcp-server) |
| to follow the steps of the job an agent is doing now | the agent's own task list |
| to know, over weeks and several repositories, what agents found, what they finished, how they knew, and what waits for you | tadu |

## How they work

| | tadu | Backlog.md | Beads |
| - | ---- | ---------- | ----- |
| Where a task is | a JSON file in `.tadu/`, in the commits of the code | a Markdown file with YAML front matter, in the commits of the code | a row in a [Dolt](https://github.com/dolthub/dolt) database, synced through a git remote |
| Agents use it through | command line, MCP server | command line (2.0 removed its MCP server) | command line, MCP server |
| People use it through | command line, web board | command line, terminal interface, web interface | command line; the community makes interfaces |
| Closing a task as done | needs evidence: `tadu close` asks for it and `tadu doctor` reports a task without it | needs every acceptance criterion and Definition of Done item checked, or `--force`; a final summary is optional | takes a reason; checking the sections of an issue on close is a setting, off by default |
| What waits for a person | decisions in `tadu inbox` | questions, proposed decisions and drafts in "Waiting for you" | human gates, and issues labelled `human` |
| What happened lately | `tadu changes`: each task closed, started, reopened or added in a period and by whom, from the git history of every repository in the workspace | statistics over a number of days, and the history of each task | filters by date, `bd diff` between two commits, and the history of each issue |
| Two agents take one task | refused in one checkout; on two branches nobody is told until they merge | an assignment on another branch is seen, and has to be confirmed to be replaced | an atomic claim in the shared database |
| Several repositories | read together as a workspace | a workspace, with milestones shared between repositories | issues of other repositories imported into one database |

## Where tadu is weaker

- **Claims stop at the branch.** `tadu claim` protects a task among the agents of one checkout. Two
  agents on two branches can do the same work twice. Beads and Backlog.md handle this better.
- **It does not plan.** tadu does not split a document into tasks or review a plan. It keeps a
  "done when" text for a task, without boxes to check one by one.
- **Dependencies are simple.** A task can wait on others in its own repository, not on one in another.
  Closing a task lists those that waited on it, and somebody decides whether each can start.
- **JSON is less pleasant to edit by hand** than Markdown. Tasks are meant to be changed with the
  commands or the board.
- **The report is as good as your commits.** `tadu changes` reads git, so work that nobody committed
  is missing, and the name it gives is the author of the commit.
- **The board of a team proposes changes.** With GitHub sign-in, an edit becomes a pull request, or an
  issue from someone who may not push. It can be
  [merged at once](team-board.md), but nobody edits a live shared list.
- **It is young.** The others have more users, and more questions already answered.

## What tadu puts first

- **Evidence is part of the format.** A task that is done says how that is known, and a check in
  pre-commit or CI finds the ones that do not. tadu cannot tell whether the evidence is true.
- **One look back over everything.** `tadu changes --workspace DIR` answers "what did the agents finish
  in these two weeks?" for all your repositories, without a server.
- **A promise about what will not break.** [What stays stable](stability.md) covers the commands, exit
  statuses, JSON output, MCP tools and files during all of 1.x.
