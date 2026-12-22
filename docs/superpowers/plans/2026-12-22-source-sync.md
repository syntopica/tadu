# Closing the source of a task (adopt, settle, release) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add `tadu adopt`, `tadu settle` and `tadu release`, which join an item of another system to tasks and complete it once those tasks are done on the remote.

**Architecture:** Three commands registered outside `OPERATIONS`, like `fact`, so neither MCP nor the board can offer them. Everything they decide on is read from commits just fetched, never from the working tree; links are written by git plumbing on top of the fetched commit. One bounded runner starts both providers and network git. A pure function holds the decision table.

**Tech Stack:** Python >= 3.12, stdlib plus the existing `filelock` and `platformdirs`; git CLI; pytest.

**Spec:** `docs/superpowers/specs/2026-12-21-source-sync-design.md`. Read it whole before any task; this plan cites its sections and does not repeat its table.

## Global Constraints

- One top-level unit per file, at most 80 lines; each module has its own test file under `tests/` (at most 200 lines). Data-only modules go under `[roles] data` in `codeality-py.toml`.
- 100% line coverage and a 60 s suite budget: git tests stay small and share repositories where they only read.
- No new runtime dependency.
- Gate before every commit: `uv sync && uv run pytest -v && uv run ruff check . && uv run ruff format --check . && uv run mypy tadu tests && uv run codeality-py gate`.
- Every command is a dry run until `--write`. A dry run still fetches.
- Providers come only from the user's default `config.toml`: never from a repository, a workspace, `--config` or `$TADU_CONFIG`. `--no-config` means no providers.
- `command` runs without a shell, its first element an absolute path. Provider timeout: 60 seconds.
- Provider text is limited in length, printed without control characters, never run, never stored.
- Exit status of settle: 0 nothing needs a person, 1 something does, 2 it could not run. adopt and release: 0 or 2.
- Format 1 backlogs are refused. Existing commands keep their output and exit status, except the one inbox line.
- The repository is public: invented data only. Messages in English, `feat:`, `test:`, `docs:`.

## Settled before writing this plan

- **Committing on the remote branch without touching the checkout.** Tried with git 2.56.1 in a checkout behind its remote, with an unstaged change, a staged file and a `.gitignore` of `*`. `hash-object -w --stdin`, `read-tree` and `update-index --index-info` on a temporary `GIT_INDEX_FILE`, `write-tree`, `commit-tree -p <fetched>` and `push origin <commit>:refs/heads/<branch>` added only the link. HEAD, status and the index's checksum did not change, and a second push from the old base was rejected as non-fast-forward. `commit-tree` runs no commit hook; the push runs the workspace's `pre-push` hook as usual.
- **Default branch.** After the remote changed its HEAD, the clone had no usable `origin/HEAD`, while `git ls-remote --symref origin HEAD` named the new branch. So ask the remote every time.
- **What counts comes from the remote, the workspace file included.** A checkout that is behind may still name an old branch, remote or backlog folder. So `tadu-workspace.toml` is read from the fetched workspace commit, like the links; only the checkout paths come from this machine.
- **Local replacement objects.** `git replace` can put another tree under a fetched commit ID, so every read of a fetched commit runs with `GIT_NO_REPLACE_OBJECTS=1`.
- **`refs/remotes` only.** `fetch --no-tags --no-write-fetch-head origin +refs/heads/B:refs/remotes/origin/B` writes no `FETCH_HEAD`.

## Review Focus

1. The provider starts a child that keeps the pipe open, or git asks for a password with nobody there: the run must end at the timeout, not hang. Task 1.
2. The checkout's `origin` is a fork, not the remote the workspace names: tasks read there prove nothing, so they are unreadable. Task 3.
3. The workspace or the backlog sits in a subfolder of its repository: links and tasks must be found and written there. Tasks 3 and 5.
4. The push lands but its answer is lost: adopt must say it happened, not leave the person to add a second link. Task 5.
5. The machine has no git identity: adopt must refuse before it writes the task. Task 6.

## Names used by several tasks

| Name | Shape |
| ---- | ----- |
| `Provider` | frozen: `name: str`, `command: tuple[str, ...]`, `auto: tuple[Path, ...]` |
| `ProviderItem` | frozen: `id`, `state`, `revision: str \| None`, `title: str \| None`, `parts: tuple[str, ...]` |
| `LinkedTask` | frozen: `repository`, `task`, `mark` |
| `SourceLink` | frozen: `name` (file name), `source`, `revision`, `tasks: tuple[LinkedTask, ...]`, `released: str \| None` |
| `RemoteTip` | frozen: `root: Path` (checkout top), `branch`, `commit`, `place` (folder inside the repository, `""` or ending in `/`) |
| `RemoteTask` | frozen: `state` (`open`, `done`, `cancelled`, `absent`, `unreadable`), `reason: str \| None` |
| `SettleRow` | frozen: `code`, `person: bool`, `detail: str` |

Each lives in the snake_case file of its name. Errors: `ProgramError`, `ProviderError`, `SourceLinkError`, each a `ValueError` with a readable message; git failures stay `HistoryError`.

---

### Task 1: Run a program with a time limit

**Files:**
- Create: `tadu/finished_program.py`, `tadu/program_error.py`, `tadu/run_program.py`, `tadu/run_remote_git.py`
- Modify: `tadu/git_process.py` (docstring only: it is no longer the one place that starts a program)
- Test: `tests/test_run_program.py`, `tests/test_run_remote_git.py`

**Interfaces:**
- Consumes: `HistoryError`.
- Produces: `run_program(argv: tuple[str, ...], cwd: Path, data: bytes = b"", *, seconds: float, limit: int = 1_048_576, env: Mapping[str, str] | None = None) -> FinishedProgram` with `code: int, out: bytes, err: bytes`; `ProgramError` when it cannot start, runs out of time or writes more than `limit` bytes to either stream. `run_remote_git(root: Path, args: tuple[str, ...], *, seconds: float = 60) -> str`, raising `HistoryError` as `run_git` does.

- [ ] **Step 1: Write the failing tests**

```python
def test_a_child_holding_the_pipe_does_not_outlive_the_limit(tmp_path):
    script = "import subprocess, sys; subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(30)']); print('x')"
    start = time.monotonic()
    with pytest.raises(ProgramError, match="no answer within 1 second"):
        run_program((sys.executable, "-c", script), tmp_path, seconds=1)
    assert time.monotonic() - start < 10


def test_output_status_and_input(tmp_path):
    done = run_program(
        (sys.executable, "-c", "import sys; print(sys.stdin.read()); sys.exit(3)"),
        tmp_path,
        b"hi",
        seconds=20,
    )
    assert (done.code, done.out.split()) == (3, [b"hi"])


def test_endless_output_is_stopped(tmp_path):
    with pytest.raises(ProgramError, match="more than 1000 bytes"):
        run_program(
            (sys.executable, "-c", "while True: print('x' * 99)"), tmp_path, seconds=20, limit=1000
        )
    # the same for standard error


def test_a_program_that_is_not_there(tmp_path):
    with pytest.raises(ProgramError, match="cannot run"):
        run_program((str(tmp_path / "none"),), tmp_path, seconds=1)


def test_git_never_waits_for_a_password(tmp_path, monkeypatch):
    # monkeypatch run_program in tadu.run_remote_git to record its arguments
    assert seen["env"]["GIT_TERMINAL_PROMPT"] == "0"
    assert seen["env"]["LC_ALL"] == "C"
    assert seen["seconds"] == 60


def test_a_git_failure_gives_its_first_line(tmp_path):
    with pytest.raises(HistoryError, match="not a git repository"):
        run_remote_git(tmp_path, ("fetch",))
```

- [ ] **Step 2: Run them.** `uv run pytest tests/test_run_program.py tests/test_run_remote_git.py -v --no-cov`. Expected: FAIL, modules not found.
- [ ] **Step 3: Implement.** Read both streams as they arrive and count the bytes, so the output is never held whole before it is checked. Start the program in a new session; on timeout or too much output end the whole process group, then collect it. The new session also takes away the terminal, so ssh cannot ask there. On Windows, which has no process groups, end the process alone and stop waiting for its pipes. `run_remote_git` does not set `GIT_SSH_COMMAND`: it would override the user's `core.sshCommand`.
- [ ] **Step 4: Run them again.** Expected: PASS.
- [ ] **Step 5: Gate, then commit** `feat: run a program with a time limit`.

### Task 2: Providers and their protocol

**Files:**
- Create: `tadu/provider.py`, `tadu/provider_item.py`, `tadu/provider_error.py`, `tadu/default_config_file.py`, `tadu/parse_provider.py`, `tadu/load_providers.py`, `tadu/shown_text.py`, `tadu/provider_answer.py`, `tadu/provider_items.py`, `tadu/provider_items_each.py`, `tadu/parse_provider_item.py`, `tadu/complete_source.py`, `tadu/split_source.py`
- Modify: `tadu/user_config_file.py` (use `default_config_file`), `tadu/check_config_keys.py`
- Test: one file per module, plus `tests/fake_provider.py`

**Interfaces:**
- Consumes: `run_program`, `read_toml`, `ConfigError`.
- Produces:
  - `default_config_file() -> Path | None`
  - `load_providers(*, no_config: bool) -> dict[str, Provider]`, raising `ConfigError`
  - `split_source(source: str) -> tuple[str, str]`: name and ID, split at the first `:`; `ProviderError` for a name that is not `[a-z][a-z0-9-]*`, or an ID that is empty, over 1000 characters or holds a control character
  - `shown_text(text: str, limit: int = 300) -> str`
  - `provider_answer(provider: Provider, request: dict[str, object]) -> dict[str, object]`: runs `command` in a new empty temporary directory; checks exit status, JSON object and `protocol` 1 (the integer, not `true` or `1.0`); `run_program` limits the size
  - `provider_items(provider: Provider, ids: tuple[str, ...], *, details: bool = False) -> dict[str, ProviderItem]`
  - `provider_items_each(provider: Provider, ids: tuple[str, ...]) -> dict[str, ProviderItem | str]`: the item, or the failure's text, for every ID. One request for all; after a non-zero exit or an answer that does not fit, one request per ID, so one bad item fails alone. After a program that cannot start or runs out of time, everything still unanswered fails with that text and nothing more is asked
  - `complete_source(provider: Provider, source_id: str, revision: str) -> tuple[str, str | None]`: result and reason
  - Test helper `fake_provider(directory: Path, items: dict[str, dict], *, answer: str | None = None, exit_code: int = 0) -> list[str]`: writes a script and its state file and returns `command`. The script keeps the items in the file, appends every request to `requests.jsonl`, completes atomically with a new revision, and prints `answer` instead when given.

- [ ] **Step 1: Write the failing tests** (`user_file` is the existing fixture)

```python
def test_a_provider_of_the_user(user_file):
    user_file.write_text(
        'version = 1\n[providers.mail]\ncommand = ["/bin/mailapp", "x"]\nauto = ["/home/ana/work"]\n'
    )
    assert load_providers(no_config=False) == {
        "mail": Provider("mail", ("/bin/mailapp", "x"), (Path("/home/ana/work"),))
    }
    assert load_providers(no_config=True) == {}


@pytest.mark.parametrize(
    "body",
    [
        'command = ["mailapp"]',
        "command = []",
        'command = "x"',
        'command = ["/a"]\nauto = ["work"]',
        'command = ["/a"]\nextra = 1',
    ],
)
def test_a_provider_that_is_not_valid(user_file, body):
    user_file.write_text(f"version = 1\n[providers.mail]\n{body}\n")
    with pytest.raises(ConfigError, match="providers.mail"):
        load_providers(no_config=False)


def test_only_the_default_file_names_providers(tmp_path, monkeypatch):
    other = tmp_path / "other.toml"
    other.write_text('version = 1\n[providers.mail]\ncommand = ["/bin/x"]\n')
    monkeypatch.setenv("TADU_CONFIG", str(other))
    assert load_providers(no_config=False) == {}
    assert main(["list", str(tmp_path)]) == 2  # rejected as an unknown key, as today


def test_other_commands_accept_a_config_with_providers(
    user_file, tmp_path
): ...  # main(["list", ...]) does not fail on [providers]


def test_control_characters_and_length():
    assert shown_text("a\x1b[31mb\nc\u202ed") == "a[31mb cd"
    assert len(shown_text("x" * 900)) == 300


@pytest.mark.parametrize(
    "answer",
    [
        "",
        "[]",
        '{"protocol": 2, "items": []}',
        '{"protocol": 1, "items": []}',
        '{"protocol": 1, "items": [{"id": "b", "state": "open", "revision": "r"}]}',
        '{"protocol": 1, "items": [{"id": "a", "state": "closed", "revision": "r"}]}',
        '{"protocol": 1, "items": [{"id": "a", "state": "open"}]}',
        '{"protocol": true, "items": []}',
        '{"protocol": 1, "items": [{"id": "a", "state": "open", "revision": "r", "title": 3}]}',
        '{"protocol": 1, "items": [{"id": "a", "state": "open", "revision": "r", "parts": ["x", null]}]}',
        '{"protocol": 1, "items": [{"id": "a", "state": "open", "revision": "r"}, {"id": "a", "state": "open", "revision": "r"}]}',
    ],
)
def test_an_answer_that_does_not_fit(tmp_path, answer):
    provider = Provider("mail", tuple(fake_provider(tmp_path, {}, answer=answer)), ())
    with pytest.raises(ProviderError):
        provider_items(provider, ("a",))


def test_complete(tmp_path):
    provider = Provider(
        "mail", tuple(fake_provider(tmp_path, {"a": {"state": "open", "revision": "r1"}})), ()
    )
    assert complete_source(provider, "a", "r0") == ("changed", None)
    assert complete_source(provider, "a", "r1") == ("completed", None)
    assert provider_items(provider, ("a",))["a"].state == "completed"


def test_a_refusal_needs_a_reason(
    tmp_path,
): ...  # {"result": "refused"} and a reason that is no text: ProviderError
def test_one_bad_item_fails_alone(
    tmp_path,
): ...  # "b" has no revision: "a" and "c" are items, "b" is a text
def test_a_timeout_is_not_repeated_for_each_id(
    tmp_path, monkeypatch
): ...  # run_program raises ProgramError: called once
```

- [ ] **Step 2: Run them.** Expected: FAIL, modules not found.
- [ ] **Step 3: Implement.** An answer must hold exactly the requested IDs, once each. `revision` is required, non-empty and at most 200 characters for `open` and `completed`, and may be absent or null for `missing` and `unknown`. `result` is `completed`, `changed` or `refused`; `refused` needs a `reason`. Unknown extra keys in an answer are ignored, so version 1 can grow. `check_config_keys` accepts `providers` only when `path` is `default_config_file()`; local and workspace files already reject the key, so a provider there never runs. `shown_text` turns whitespace runs into one space and drops Unicode categories `Cc` and `Cf`.
- [ ] **Step 4: Run them again.** Expected: PASS.
- [ ] **Step 5: Gate, then commit** `feat: read providers and speak their protocol`.

### Task 3: Read a backlog as the remote has it

**Files:**
- Create: `tadu/remote_tip.py`, `tadu/remote_default_branch.py`, `tadu/check_origin.py`, `tadu/fetch_remote_tip.py`, `tadu/parse_task_text.py`, `tadu/remote_task.py`, `tadu/remote_task_files.py`, `tadu/read_remote_task.py`, `tadu/fetched_env.py` (data: `GIT_NO_REPLACE_OBJECTS=1`), `tadu/parse_workspace.py`, `tadu/fetched_workspace.py`
- Modify: `tadu/read_task_file.py` (its parsing moves to `parse_task_text`), `tadu/load_workspace.py` (its parsing moves to `parse_workspace`), `tadu/git_process.py`, `tadu/run_git.py`, `tadu/git_object_reader.py` (new keyword `env: Mapping[str, str] | None = None`, added to the environment; existing calls stay as they are)
- Test: one file per module, plus `tests/remote_repo.py`

**Interfaces:**
- Consumes: `run_remote_git`, `run_git`, `git_checkout`, `GitObjectReader`, `task_location_finding`, `task_problems`, `forge_remote_parts`.
- Produces:
  - `parse_task_text(path: Path, text: str) -> TaskFile`, raising `TaskFileError`
  - `fetch_remote_tip(directory: Path, remote: str | None = None, branch: str | None = None) -> RemoteTip`, raising `HistoryError`
  - `parse_workspace(directory: Path, data: dict[str, object]) -> Workspace`, and `fetched_workspace(directory: Path) -> tuple[Workspace, RemoteTip]`: fetches the workspace's own repository and parses `tadu-workspace.toml` from that commit; `WorkspaceError` when it is missing or not valid
  - `remote_task_files(tip: RemoteTip, backlog: str) -> dict[str, tuple[str, ...]]`: every `todo/**/<id>.json` by ID; `HistoryError` when that commit has no valid format 2 `todo/tadu.json`
  - `read_remote_task(tip: RemoteTip, files: dict[str, tuple[str, ...]], linked: LinkedTask) -> RemoteTask` (`LinkedTask` is created here)
  - Test helper `remote_repo(directory: Path) -> tuple[Path, Path]`: a bare remote and a clone with one pushed commit and a repository-local identity

- [ ] **Step 1: Write the failing tests**

```python
def test_the_tip_is_the_remotes_and_not_the_checkouts(tmp_path):
    ...
    # a second clone pushes; tip.commit == its sha; the first clone's HEAD and `git status` are unchanged


def test_a_changed_default_branch_is_followed(
    tmp_path,
): ...  # bare HEAD moved to "next": tip.branch == "next"
def test_the_branch_of_the_workspace_wins(
    tmp_path,
): ...  # branch="release": tip.branch == "release"
def test_a_fork_is_not_the_remote(tmp_path):
    with pytest.raises(HistoryError, match="origin is not the remote the workspace names"):
        fetch_remote_tip(clone, remote="https://example.com/shop/api")


def test_the_address_git_uses_is_the_one_checked(tmp_path):
    ...
    # HistoryError for: url.<other>.insteadOf rewriting origin, a pushurl elsewhere, two urls,
    # and ssh://host:2222/a/b against ssh://host/a/b; the message shows no URL.
    # https://host/a/b and git@host:a/b.git are the same remote


def test_the_workspace_file_is_the_remotes(
    tmp_path,
): ...  # a second clone pushes another branch, remote and backlog for shop: fetched_workspace gives the new ones
def test_a_replaced_commit_is_not_read(
    tmp_path,
): ...  # `git replace` swaps the tip for a commit where the task is done: still open
@pytest.mark.parametrize("branch", ["-x", "a:b", "a..b"])
def test_a_branch_name_that_is_not_one(tmp_path, branch): ...  # HistoryError, "not a branch name"
def test_no_origin_and_an_unreachable_one(tmp_path): ...  # HistoryError both times
```

`read_remote_task`, with the backlog in the subfolder `apps/api` and everything pushed:

| Pushed state | Expected `state` | `reason` contains |
| ------------ | ---------------- | ----------------- |
| no file with that ID | `absent` | |
| open, with the mark | `open` | |
| open, without the mark | `unreadable` | `mark` |
| done in `closed/`, with the mark | `done` | |
| done in `archive/2025/03/`, closed 2025-03-04, with the mark | `done` | |
| cancelled, with the mark | `cancelled` | |
| done or cancelled, without the mark | `unreadable` | `mark` |
| state done but the file still in `open/` | `unreadable` | `open/` |
| the ID in `open/` and in `closed/` | `unreadable` | `2 files` |
| done, but in `todo/backup/` or `archive/` of another month | `unreadable` | the folder |
| the file's `id` is not its file name | `unreadable` | `file name` |
| not JSON, or a `task_problems` finding | `unreadable` | the finding |
| closed locally, not pushed | `open` | |

- [ ] **Step 2: Run them.** Expected: FAIL, modules not found.
- [ ] **Step 3: Implement.** The branch comes from `ls-remote --symref origin HEAD`; check a given one with `git check-ref-format refs/heads/<branch>`, and refuse a leading `-` apart, because that command accepts it. Fetch with the refspec under "Settled", then resolve `refs/remotes/origin/<branch>` once and use only that commit ID. `check_origin` takes the addresses git will really use, from `git remote get-url --all origin` and `--push --all`: each must give exactly one, and both must be the same remote, also when the workspace names none. It compares them by `forge_remote_parts` plus the port when it is not the scheme's own, or as text when neither has parts. List with `git ls-tree -r -z --full-tree --name-only <commit> -- <folder>/todo`. A done task counts only in `closed/` or in its valid `archive/` place; `task_location_finding` alone does not prove that, since it lets other folders pass. After `adopt --task`, a task is reported as unreadable until the person pushes its mark, as the spec says; Task 6 prints that reminder.
- [ ] **Step 4: Run them again**, with `tests/test_read_task_files.py` and `tests/test_load_workspace.py`. Expected: PASS.
- [ ] **Step 5: Gate, then commit** `feat: read tasks from the remote's current commit`.

### Task 4: Link files

**Files:**
- Create: `tadu/source_link.py`, `tadu/source_link_error.py`, `tadu/source_link_folder.py` (data: `"source-links"`), `tadu/parse_source_link.py`, `tadu/source_link_text.py`, `tadu/read_source_links.py`, `tadu/active_link.py`
- Test: one file per module

**Interfaces:**
- Consumes: `RemoteTip`, `LinkedTask`, `split_source`, `GitObjectReader`.
- Produces:
  - `parse_source_link(name: str, text: str) -> SourceLink`, raising `SourceLinkError`
  - `source_link_text(link: SourceLink) -> str`: the spec's JSON, two-space indent, ending in a newline
  - `read_source_links(tip: RemoteTip) -> tuple[tuple[SourceLink, ...], tuple[tuple[str, str], ...]]`: valid links by file name, and (file name, reason) of each invalid one
  - `active_link(links: tuple[SourceLink, ...], source: str) -> SourceLink | None`, raising `SourceLinkError` for two

- [ ] **Step 1: Write the failing tests**

```python
LINK = SourceLink("0b6f.json", "mail:a:b", "r1", (LinkedTask("shop", TASK, MARK),), None)


def test_a_link_survives_the_file():
    assert parse_source_link("0b6f.json", source_link_text(LINK)) == LINK
    released = replace(LINK, released="2026-12-22")
    assert parse_source_link("0b6f.json", source_link_text(released)) == released


@pytest.mark.parametrize(
    "change",
    [
        {"version": 2},
        {"tasks": []},
        {"source": "mail"},
        {"revision": ""},
        {"extra": 1},
        {"released": "soon"},
        {"tasks": [{"repository": "shop", "task": "t-1", "mark": MARK}]},
        {"tasks": [{"repository": "shop", "task": TASK, "mark": "https://example.com"}]},
    ],
)
def test_a_link_that_is_not_valid(change):
    with pytest.raises(SourceLinkError):
        parse_source_link("0b6f.json", json.dumps({**json.loads(source_link_text(LINK)), **change}))


def test_only_the_remote_copy_counts(tmp_path):
    ...
    # a link pushed from a second clone is read; one only in the first clone's working tree is not


def test_two_active_links_for_one_source():
    with pytest.raises(SourceLinkError, match="2 active links"):
        active_link((LINK, replace(LINK, name="1c7a.json")), LINK.source)


def test_a_released_link_is_not_active():
    assert active_link((replace(LINK, released="2026-12-22"),), LINK.source) is None
```

- [ ] **Step 2: Run them.** Expected: FAIL, modules not found.
- [ ] **Step 3: Implement.** Unknown keys are an error, because rewriting the file would lose them. A repeated (repository, task) pair is an error. No `source-links/` folder means no links.
- [ ] **Step 4: Run them again.** Expected: PASS.
- [ ] **Step 5: Gate, then commit** `feat: read and write source links`.

### Task 5: Publish a link on the remote branch

**Files:**
- Create: `tadu/link_commit.py`, `tadu/is_ancestor.py`, `tadu/publish_link.py`
- Test: `tests/test_link_commit.py`, `tests/test_is_ancestor.py`, `tests/test_publish_link.py`

**Interfaces:**
- Consumes: `fetch_remote_tip`, `read_source_links`, `source_link_text`, `run_git`, `run_remote_git`.
- Produces:
  - `link_commit(tip: RemoteTip, link: SourceLink, message: str) -> str`: commit ID, not pushed
  - `is_ancestor(root: Path, commit: str, tip: str) -> bool`: exit 0 is True, 1 is False, anything else `HistoryError`; `run_git` cannot tell the last two apart
  - `publish_link(directory: Path, edit: Callable[[tuple[SourceLink, ...]], SourceLink], message: str) -> SourceLink`: fetches, calls `edit` with the links of that commit, commits and pushes; `HistoryError` when the change has not happened, or when that is not known, each with its own message

- [ ] **Step 1: Write the failing tests**

```python
def test_the_checkout_is_not_touched(tmp_path):
    # clone behind its remote, one unstaged change, one staged file, .gitignore "*", workspace in the subfolder "ops"
    before = checkout_state(clone)  # HEAD, status --porcelain, sha256 of .git/index
    publish_link(clone / "ops", lambda links: LINK, "chore: link a source")
    assert checkout_state(clone) == before
    assert git(bare, "show", "--name-status", "--format=", "main").split() == [
        "A",
        "ops/source-links/0b6f.json",
    ]


def test_a_rejected_push_is_retried_on_the_new_links(tmp_path):
    # the first call of `edit` pushes OTHER from a second clone before it returns
    assert seen == [(), (OTHER,)]
    assert {link.name for link in remote_links(bare)} == {LINK.name, OTHER.name}


def test_a_second_rejection_changes_nothing(
    tmp_path,
): ...  # every `edit` pushes first: HistoryError, LINK not on the remote
def test_a_push_whose_answer_was_lost_counts(tmp_path, monkeypatch):
    ...
    # run_remote_git pushes, then raises HistoryError: publish_link returns LINK and the remote has one new commit


def test_an_outcome_that_cannot_be_checked_says_so(tmp_path, monkeypatch):
    ...
    # the push and the fetch after it both fail: "not known whether the link was published; run the command again"


def test_a_branch_moved_back_or_deleted_is_not_restored(tmp_path):
    ...
    # between fetch and push the remote branch goes back one commit: the old commits do not return by this push


def test_a_hook_that_refuses_is_not_retried(
    tmp_path,
): ...  # pre-push hook exits 1: HistoryError, the hook ran once
def test_no_change_makes_no_commit(tmp_path): ...  # edit returns the link as it is: no new commit
```

- [ ] **Step 2: Run them.** Expected: FAIL, modules not found.
- [ ] **Step 3: Implement.** Use the plumbing listed under "Settled", with the temporary index in a temporary directory. Push with `--force-with-lease=refs/heads/<branch>:<fetched commit>`: the new commit's parent is that commit, so this never overwrites anything, and it refuses a branch that went back or was deleted. After any failed push, the second included, fetch again: when the new tip contains the commit (`is_ancestor`), it happened; when the tip moved, run the whole thing once more, `edit` included; otherwise raise the push's error. The push gets 1800 seconds, because the workspace's own `pre-push` hook may take minutes.
- [ ] **Step 4: Run them again.** Expected: PASS.
- [ ] **Step 5: Gate, then commit** `feat: publish a source link without touching the checkout`.

### Task 6: `tadu adopt`

**Files:**
- Create: `tadu/add_source_parsers.py`, `tadu/run_adopt.py`, `tadu/adopt_refusal.py`, `tadu/source_scope.py`, `tadu/adopted_task.py`, `tadu/adopted_link.py`, `tadu/print_source.py`
- Modify: `tadu/build_parser.py`, `tadu/command_runners.py` (`"adopt": "run_adopt"` in `DATED_COMMANDS`), `docs/commands.md`, `docs/workspace-and-board.md`
- Test: one file per module, plus `tests/source_workspace.py`

**Interfaces:**
- Consumes: everything above; `scope_workspace`, `access_allows`, `task_backlog_dir`, `task_add_refusal`, `new_task`, `task_to_change`, `save_task`, `with_backlog_lock`, `ADD_FIELD_PARAMS`, `TASK_LINK_PARAMS`.
- Produces:
  - `source_scope(args: argparse.Namespace) -> tuple[Workspace, RemoteTip, LocalConfig, dict[str, Provider]]`; the workspace is the fetched one
  - `adopted_link(links: tuple[SourceLink, ...], source: str, revision: str, task: LinkedTask) -> SourceLink`
  - `add_source_parsers(commands) -> None`; Tasks 7 and 8 add their commands to it. All take `--workspace DIR`, `--write`, `--json`.
  - Test helper `source_workspace(tmp_path: Path, items: dict[str, dict], *, auto: bool = True) -> SourceWorkspace`: a workspace clone with its bare remote, repositories `shop` and `blog` with theirs, the user's config and the fake provider, with `push_task(repository, task)` and `links()`

- [ ] **Step 1: Write the failing tests**

```python
def test_a_new_task_and_its_link(tmp_path, capsys):
    work = source_workspace(
        tmp_path,
        {
            "a": {
                "state": "open",
                "revision": "r1",
                "title": "Quote",
                "parts": ["Send it", "Call Ana"],
            }
        },
    )
    argv = [
        "adopt",
        "mail:a",
        "--workspace",
        str(work.root),
        "--repository",
        "shop",
        "--title",
        "Prepare the quote",
        "--category",
        "sales",
    ]
    assert main(argv) == 0
    assert work.links() == () and work.open_tasks("shop") == []  # dry run
    assert "Send it" in capsys.readouterr().out
    assert main([*argv, "--write"]) == 0
    (link,), (task,) = work.links(), work.open_tasks("shop")
    assert (link.source, link.revision, link.tasks) == (
        "mail:a",
        "r1",
        (LinkedTask("shop", task["id"], task["links"][0]),),
    )
    assert task["links"][0].startswith("urn:uuid:") and "Quote" not in json.dumps(task)


def test_an_existing_task_after_a_crash(tmp_path):
    ...
    # publish_link raises: exit 2, the task is there and stderr names `--task <id>`; running that finishes the job


def test_adopting_again_adds_the_task_and_arms_the_link(
    tmp_path,
): ...  # second repository, provider now at r2: one link, two tasks, "r2"
def test_the_same_task_again_only_stores_the_revision(
    tmp_path,
): ...  # one task, its first mark kept
def test_a_released_source_starts_a_new_link(
    tmp_path,
): ...  # two files, the new one holds only the new task
def test_the_source_completed_meanwhile(
    tmp_path, capsys
): ...  # exit 0, stderr says it was completed meanwhile
def test_the_second_question_fails(
    tmp_path, capsys
): ...  # timeout, missing, bad answer: exit 0, the link is there, stderr says it was linked but could not be checked again
def test_every_add_option_reaches_the_task(
    tmp_path,
): ...  # category, type, priority, kind, milestone and each of ADD_FIELD_PARAMS and TASK_LINK_PARAMS
def test_a_task_that_names_the_source_is_refused_as_a_tool(): ...  # "adopt" is not in OPERATIONS nor in the MCP tool list
```

Each refusal exits 2 and leaves neither a task nor a link: unknown provider, source `completed`, `missing` or `unknown`, provider failure, repository not in the workspace, no checkout on this machine, no remote, workspace access `read`, format 1 backlog, `--task` that is closed, not found or not open in its own state, `--task` with an add option, no git identity in the workspace's repository (`git var GIT_AUTHOR_IDENT` and `GIT_COMMITTER_IDENT`, each tested missing alone, with `user.useConfigOnly=true`).

- [ ] **Step 2: Run them.** Expected: FAIL, invalid choice `adopt`.
- [ ] **Step 3: Implement.** Take the parameters of `ADD_OPERATION` except `title` and `no_id`, and set what the helpers read: `no_id=False` for `task_add_refusal`, and `id` from `--task` for `task_to_change`. Call `add_source_parsers` just before `add_fact_parser`: `tests/test_add_fact_parser.py` wants the fact commands last. Order: refusals, fetch of the repository and of the workspace, provider with `details`, output, then with `--write` the task under `with_backlog_lock`, `publish_link`, the second provider question. The lock is not held during network calls. The mark is `urn:uuid:` plus a new UUID4. When the link already holds the task and the task still carries that mark, keep it. All provider text goes through `shown_text`. The link's commit message is `chore: link a source to a task`, without the source.
- [ ] **Step 4: Document** `adopt`, `[providers]`, `auto` with its warning to list only private repositories the user controls, `source-links/` and the protocol. Run every command the text shows.
- [ ] **Step 5: Run them again.** Expected: PASS.
- [ ] **Step 6: Gate, then commit** `feat: adopt the source of a task`.

### Task 7: `tadu release`

**Files:**
- Create: `tadu/run_release.py`, `tadu/released_link.py`
- Modify: `tadu/add_source_parsers.py`, `tadu/command_runners.py`, `docs/commands.md`
- Test: one file per module

**Interfaces:**
- Consumes: `publish_link`, `active_link`, `source_scope`.
- Produces: `released_link(links: tuple[SourceLink, ...], source: str, today: date) -> SourceLink`, raising `SourceLinkError` when there is no active link.

- [ ] **Step 1: Write the failing tests:** a dry run changes nothing; `--write` sets `released` to today and keeps the tasks; the provider is never asked (no `requests.jsonl`); no active link and a push rejected twice exit 2; the marks stay on the tasks; from a stale clone, a link another clone released gives "no active link".
- [ ] **Step 2: Run them.** Expected: FAIL, invalid choice `release`.
- [ ] **Step 3: Implement and document.** Releasing needs no provider in the config, so a person can release after removing one.
- [ ] **Step 4: Run them again.** Expected: PASS.
- [ ] **Step 5: Gate, then commit** `feat: release a source`.

### Task 8: `tadu settle`

**Files:**
- Create: `tadu/settle_row.py`, `tadu/decide_link.py`, `tadu/remote_reader.py`, `tadu/evaluate_links.py`, `tadu/complete_link.py`, `tadu/may_complete.py`, `tadu/settle_exit.py`, `tadu/print_settle.py`, `tadu/run_settle.py`
- Modify: `tadu/add_source_parsers.py`, `tadu/command_runners.py`, `docs/commands.md`, `docs/workspace-and-board.md`
- Test: one file per module, plus `tests/test_settle_table.py` and `tests/test_settle_races.py`

**Interfaces:**
- Consumes: everything above.
- Produces:
  - `decide_link(link: SourceLink, item: ProviderItem | str, tasks: tuple[RemoteTask, ...]) -> SettleRow`: pure; `item` is the failure's text when the provider failed
  - `RemoteReader(workspace: Workspace, local: LocalConfig)` with `task(linked: LinkedTask) -> RemoteTask`: fetches each repository at most once per instance; a failed fetch, an unknown key or no checkout makes its tasks `unreadable` with the reason
  - `may_complete(provider: Provider, workspace_root: Path) -> bool`: resolved paths are equal
  - `complete_link(...) -> SettleRow`

- [ ] **Step 1: Write the failing tests.** `decide_link` for every row, in the spec's order:

| Item | Tasks | `code` | `person` |
| ---- | ----- | ------ | -------- |
| `"timed out"` or `unknown` | done | `provider_failed` | yes |
| `missing` | done | `missing` | yes |
| `completed` | done, cancelled | `settled` | no |
| `completed` | done, open | `tasks_not_closed` | yes |
| `open`, `r2` against `r1` | done | `held` | yes |
| `open` | cancelled, unreadable | `cancelled` | yes |
| `open` | unreadable, open | `unreadable` | yes |
| `open` | open, done | `waiting` | no |
| `open` | absent, done | `waiting` | no |
| `open` | done, done | `due` | yes |

The command, with real remotes and the fake provider:

```python
def test_done_on_the_remote_completes_the_source(work):
    work.adopt("mail:a", "shop")
    work.close_and_push("shop")
    assert main(["settle", "--workspace", str(work.root)]) == 1  # due, dry run
    assert work.state("a") == "open"
    assert main(["settle", "--workspace", str(work.root), "--write"]) == 0
    assert work.state("a") == "completed"
    assert main(["settle", "--workspace", str(work.root), "--write"]) == 0  # settled, silent


def test_a_workspace_not_in_auto_only_reports(work): ...  # exit 1, still open
def test_closed_but_not_pushed_waits(work): ...  # exit 0, still open
def test_one_failing_link_does_not_stop_the_others(
    work,
): ...  # same provider, one item without a revision: exit 1, the other source completed
def test_a_repository_that_cannot_be_fetched(work): ...  # unreadable with git's reason, still open
def test_a_workspace_that_cannot_be_fetched(work): ...  # exit 2, no request reached the provider
def test_an_invalid_link_is_reported(work): ...  # no tasks; two active links: neither completes
def test_a_provider_no_longer_configured(work): ...  # provider_failed, exit 1
def test_a_provider_in_a_workspace_file_never_runs(work): ...  # exit 2, no requests.jsonl
```

Races, in `tests/test_settle_races.py`: the provider completes and then exits 1, giving `outcome_unknown` and exit 1, and the next run is `settled`; after that crash a person reopens the source, and the next run is `held`; the source changes between `get` and `complete`, giving `held`; between the evaluation and the completion another clone adds an open task, releases the link, deletes it, releases it and adopts again, or pushes a second active link for the source, and in each case the source stays open; in that same gap, or before the run on a clone never pulled, the workspace file names another branch where the task is open, and the source stays open; a task is reopened and pushed in that same gap, and the source stays open; from a clone never pulled, both changes are also seen; the remote's default branch changes, and the task is read from the new one; `refused` shows the reason and exits 1.

- [ ] **Step 2: Run them.** Expected: FAIL, invalid choice `settle`.
- [ ] **Step 3: Implement.** First pass: one `fetched_workspace`, one `RemoteReader`, one `provider_items_each` per provider with all its IDs. Before each completion: a new `fetched_workspace`, all its links read again, where `active_link` for the source must equal the link of the first pass (otherwise it is reported as `held` and left for the next run), a new `RemoteReader` for its repositories, a new `get`, `decide_link` again, and `complete_source` with the link's revision only when it is still `due`. When that workspace fetch fails, stop completing and exit 2. `changed` becomes `held`; a `ProviderError` from completing becomes `outcome_unknown`. Silent rows appear only with `--json`, one object per link: `source`, `code`, `person`, `detail`, `tasks`. Only the checkout paths come from this machine.
- [ ] **Step 4: Document** the table and the exit statuses. Run them again. Expected: PASS.
- [ ] **Step 5: Gate, then commit** `feat: settle sources whose tasks are done`.

### Task 9: The last result in `tadu inbox`

**Files:**
- Create: `tadu/settle_status.py`, `tadu/state_directory.py`, `tadu/settle_status_path.py`, `tadu/save_settle_status.py`, `tadu/read_settle_status.py`, `tadu/settle_notice.py`, `tadu/print_settle_notice.py`
- Modify: `tadu/run_settle.py`, `tadu/run_inbox.py`, `tests/conftest.py` (every test gets its own `$TADU_STATE_DIR`), `docs/commands.md`
- Test: one file per module; `tests/test_run_inbox.py`

**Interfaces:**
- Produces: `SettleStatus` (frozen: `at: datetime`, `result: str` `ran` or `failed`, `links: int`, `person: int`); `state_directory() -> Path`: `$TADU_STATE_DIR`, else `user_state_dir("tadu", appauthor=False)`; `settle_status_path(workspace: Path) -> Path`: `settle/<sha256 of the resolved path>.json`; `settle_notice(status: SettleStatus | None, now: datetime) -> str | None`.

- [ ] **Step 1: Write the failing tests**

```python
NOW = datetime(2026, 12, 22, 12, tzinfo=UTC)


@pytest.mark.parametrize(
    ("status", "said"),
    [
        (None, "settle has never run on this machine"),
        (SettleStatus(NOW, "failed", 0, 0), "the last settle failed"),
        (
            SettleStatus(NOW - timedelta(hours=25), "ran", 4, 0),
            "settle last ran more than a day ago",
        ),
        (SettleStatus(NOW, "ran", 4, 2), "2 source links need a person"),
        (SettleStatus(NOW, "ran", 4, 0), None),
    ],
)
def test_the_line(status, said): ...
```

And: the saved file holds only `version`, `at`, `result`, `links` and `person`; a run that exits 2 saves `failed`; a dry run saves nothing; a broken status file reads as never run; the inbox line goes to stderr once, only with a workspace and at least one provider; `inbox --json` has the same standard output with and without it; a config whose providers are not valid gives one line and the same exit status.

- [ ] **Step 2: Run them.** Expected: FAIL, modules not found.
- [ ] **Step 3: Implement.** Failed and old results are reported before the count. A state directory that cannot be written is said on stderr and does not change settle's exit status.
- [ ] **Step 4: Document, run them again.** Expected: PASS.
- [ ] **Step 5: Gate, then commit** `feat: show settle's last result in the inbox`.

---

## After both plans are built (not part of this plan)

The rollout is separate work: `~/p` becomes a workspace; a LaunchAgent on the MacBook runs settle every five minutes, once `git fetch` is shown to work under launchd; it starts with the workspace out of `auto`, only reporting; the owner then moves it to automatic. The Vexa design, "Running it", has the details.
