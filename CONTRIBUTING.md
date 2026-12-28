# Contributing to tadu

Bug reports, questions and pull requests are welcome. Ask or propose an idea in
[Discussions](https://github.com/syntopica/tadu/discussions); report a bug in
[Issues](https://github.com/syntopica/tadu/issues/new/choose). A security problem goes through the
[private form](SECURITY.md), not an issue. For anything larger than a fix, open a discussion before
you write it, so the work is not wasted.

## Set up

You need git, [uv](https://docs.astral.sh/uv/) and [Node.js](https://nodejs.org) with npm.

```bash
git clone https://github.com/syntopica/tadu && cd tadu
uv sync --all-extras
npm ci                                   # the duplication check, the board's script tests, commitlint
uv run playwright install chromium       # the board's browser tests; they are skipped without it
```

To run the checks before each commit and push, install [lefthook](https://lefthook.dev) and
[gitleaks](https://github.com/gitleaks/gitleaks), then run `lefthook install`.

## Check a change

```bash
uv run pytest                            # the tests, one worker per CPU core
uv run codeality-py gate                 # everything a change must pass: lint, types, structure, tests, audit
uv run pytest -m node                    # the board's scripts and page audits, with Node.js (slow)
uv run pytest -m crash                   # stop every writing command at each file change (slow)
TADU_LIVE_GITHUB_TOKEN=$(gh auth token) uv run pytest -m live   # the GitHub client against the real API (read only)
```

## What a change needs

- One top-level function, class or constant per source file, named after it, with its own test file
  in `tests/`. The gate keeps files under 80 lines (tests under 200) and coverage at 100%.
- The documentation in the same commit: [docs/commands.md](docs/commands.md) for a command or an
  option, [docs/doctor.md](docs/doctor.md) for a finding code, [CHANGELOG.md](CHANGELOG.md) under
  `Unreleased` for what a user would notice.
- Nothing that breaks what [docs/stability.md](docs/stability.md) promises.
- English everywhere, and invented names in examples and tests: the repository is public.
- A commit message in the form of [Conventional Commits](https://www.conventionalcommits.org), such
  as `fix: keep evidence whose first line is empty`.

[AGENTS.md](AGENTS.md) has the same rules for coding agents. The project keeps its own backlog with
tadu: `uv run tadu list --open` shows what is planned.

## Where things are

```text
tadu/           the package: one module per function, named after it (run_show.py, card_history.py, ...)
tadu/board/     the board page: plain ES modules, HTML and CSS, no build step
tests/          test_<module>.py for the package's modules, plus shared helpers (git_repo.py, sample_task.py, ...)
spec/           the format specs and JSON schemas
docs/           user documentation; `uv run docs/demo/record_demo.py` records the README's terminal demo again
skills/         the agent skills, shipped by the plugins in .claude-plugin/ and .codex-plugin/
hooks/          the hooks the plugins install
release/        the scripts of a release
bench/          the format study and benchmark scripts
.tadu/          tadu's own backlog, in format 2
```

## The checks in detail

The gate is what a change must pass:

| Check | Command | Requires |
| ----- | ------- | -------- |
| Lint and format | `uv run ruff check . && uv run ruff format --check tadu tests` | the rules in `ruff.toml` |
| Types | `uv run mypy tadu tests` | strict mode (`mypy.ini`) |
| Structure | `uv run codeality-py check` | one function or class per module, named after it, and short files (limits in `codeality-py.toml`) |
| Tests | `uv run pytest --cov=tadu` | 100% line and branch coverage; `-m node`, `-m crash` and `-m live` run apart |
| Duplicated code | `npm run duplicates` (also a test) | no clone [jscpd](https://github.com/kucherenko/jscpd) finds anywhere in the repository (`.jscpd.json`) |
| Accessibility | `uv run pytest -m node` | no violation [axe-core](https://github.com/dequelabs/axe-core) finds in any state of the board page, and WCAG AA contrast for every text colour in both themes (`tests/test_board_contrast.py`, part of the suite) |
| The board in a browser | `uv run pytest` (the `browser` tests, Chromium through Playwright) | in Chromium, no console error and no failed request while it blocks an item, drags a card, adds an item and shows every view, light and dark, on a desktop and a phone; no horizontal overflow on the phone |

Tests run in parallel ([pytest-xdist](https://pytest-xdist.readthedocs.io), `-n auto` in
`pyproject.toml`), each in its own temporary directories and real git repositories, never against
your configuration; `uv run pytest -n0` runs them in one process, as debugging with `--pdb` needs.
With `--cov=tadu` the suite must keep 100% coverage. Three groups are marked:

- `browser` runs by default: it drives the board in a real Chromium through Playwright. Run
  `uv run playwright install chromium` once, or point `TADU_TEST_BROWSER` at a Chromium or Chrome
  program; without one those tests are skipped, unless `TADU_REQUIRE_BROWSER` is set, as it should
  be in CI. With `TADU_SCREENSHOTS=DIR` they also save a screenshot of each step and view there,
  for a look at the page's layout.
- `node` is left out of the default run because it is slow: `uv run pytest -m node` tests the
  board's scripts with Node.js (pure functions directly, and the page's elements on a small fake
  DOM, `tests/fake_dom.py`) and runs the accessibility audit, which loads the whole page in jsdom
  against a real board server, goes through every view, the detail, the filters and the change
  dialog, and runs axe-core on each. It and the duplication check are skipped until `npm ci` has
  run. The duplication check scans every file of the repository that `.gitignore` does not leave
  out, except the format study's frozen results and draft (`bench/format-study/results/` and
  `proposal/`) and the test fixtures.
- `crash` is left out too: `uv run pytest -m crash` takes a few minutes on one core and under a
  minute on four. It stops every command that writes (each format's `init`, `add`, `mark`, `set`,
  `claim`, `close`, `fmt`, `archive`, `migrate`, its completion and `--recover`) right before each
  filesystem change it makes, with SIGKILL (no cleanup runs) and with Ctrl-C, in a real process.
  After each stop, `doctor` must tell every half-done state from a finished one (there is no
  exception), and the same command run again must end exactly as it does when nothing stops it;
  the commands that only read must write nothing. Run it before changing how a command writes.
  `tests/fixtures/old_migration` is what an older tadu's migrate wrote of a backlog, kept to test
  `--recover` and the completion of an older migration.

## The Codex plugin

After installing the plugin and trusting its hooks, this checks them against a real Codex app server,
without running a model:

```bash
TADU_TEST_CODEX=1 uv run pytest -n 0 -q tests/test_codex_native.py
```

`TADU_CODEX_PROJECT=/absolute/project/path` checks another project than this one.

## Release

Before tagging, write the new version in `pyproject.toml` and in both places of `server.json`; a test
fails while they differ.

A release is an annotated tag `vX.Y.Z` on `main`. Pushing it runs
[publish.yml](.github/workflows/publish.yml): a first job checks that the tag is annotated, on `main`
and that the Quality workflow passed on its commit, checks the version and the changelog, runs the gate
and builds the files. A second one publishes those files to PyPI. Then one creates the GitHub
release with that version's section of the changelog, and another publishes `server.json` to the MCP
Registry. When a job after the build fails, "Re-run failed jobs" repeats it with the same files.
