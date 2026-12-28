import functools
import itertools
import os
import re
import sys
from collections.abc import Callable, Generator, Iterator
from contextlib import AbstractContextManager
from http.server import ThreadingHTTPServer
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
from board_clock import BoardClock
from board_run import RunningBoard, refuse_to_serve, running_board
from board_server import BoardServer
from browser import chromium
from config_home_variable import CONFIG_HOME
from coverage_paused import coverage_paused
from fact_history_repo import HistoryRepo, fact_history_repo
from fake_github import FakeGithub, fake_github
from fake_github_web import fake_github_web
from git_repo import QUIET, git_repo
from hypothesis import settings
from live_board import LiveBoard
from team_board import serve_team_board
from team_workspace import team_workspace

if TYPE_CHECKING:
    from playwright.sync_api import Browser, BrowserContext

# The variables a test run keeps. Git's own are not among them: git gives its hooks GIT_INDEX_FILE
# and the like, and with those the tests' git commands would write that repository. The rest of a
# shell's or CI runner's hundred variables only cost time: each program a test starts copies all.
KEPT = re.compile(
    r"PATH|HOME|TMPDIR|LANG|USER|LOGNAME|SHELL|TERM|COLUMNS|CI|VIRTUAL_ENV|CHROME_PATH|\w+_PROXY"
    # Without these Windows starts no socket, finds no program and has no folder for the user.
    r"|SYSTEMROOT|SYSTEMDRIVE|WINDIR|COMSPEC|PATHEXT|TE?MP|USERPROFILE|(LOCAL)?APPDATA|PROGRAM\w*"
    r"|(TADU|PYTHON|PYTEST|COV|COVERAGE|HYPOTHESIS|CODEALITY|PLAYWRIGHT|CODEX|NODE|LC|LD|DYLD|SSL)"
    r"\w*",
    re.IGNORECASE,
)
# Dropped at import, before any fixture starts a program.
for name in [name for name in os.environ if not KEPT.fullmatch(name)]:
    del os.environ[name]

if sys.platform == "win32":
    # Python on Windows writes each line end as CRLF unless told otherwise, as tadu always tells it.
    Path.write_text = functools.partialmethod(Path.write_text, newline="\n")


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption(
        "--update-golden", action="store_true", help="rewrite tests/golden instead of comparing"
    )


@pytest.hookimpl(wrapper=True)
def pytest_collection() -> Generator[None, object, object]:
    with coverage_paused():
        return (yield)


@pytest.fixture
def update_golden(request: pytest.FixtureRequest) -> bool:
    return bool(request.config.getoption("--update-golden"))


@pytest.fixture(scope="session")
def private_folder(tmp_path_factory: pytest.TempPathFactory) -> Callable[[], Path]:
    """`private_folder()`: a new empty folder.

    `mktemp` lists every folder made before it, which adds up when each test makes three.
    """
    base, numbers = tmp_path_factory.mktemp("private"), itertools.count()

    def make() -> Path:
        folder = base / str(next(numbers))
        folder.mkdir()
        return folder

    return make


@pytest.fixture(autouse=True)
def private_item_cache(monkeypatch: pytest.MonkeyPatch, private_folder: Callable[[], Path]) -> Path:
    """Every test gets its own item cache directory, never the user's ~/.cache."""
    directory = private_folder()
    monkeypatch.setenv("TADU_CACHE_DIR", str(directory))
    monkeypatch.delenv("TADU_NO_CACHE", raising=False)
    return directory


@pytest.fixture(autouse=True)
def private_state_dir(monkeypatch: pytest.MonkeyPatch, private_folder: Callable[[], Path]) -> Path:
    """Every test gets its own state directory, never the user's."""
    directory = private_folder()
    monkeypatch.setenv("TADU_STATE_DIR", str(directory))
    return directory


@pytest.fixture(autouse=True)
def config_home(monkeypatch: pytest.MonkeyPatch, private_folder: Callable[[], Path]) -> Path:
    """Every test gets an empty user config directory, never the user's ~/.config/tadu.

    Its `tadu/config.toml` is the default config file, there only when a test writes it.
    """
    directory = private_folder()
    monkeypatch.setenv(CONFIG_HOME, str(directory))
    monkeypatch.delenv("TADU_CONFIG", raising=False)
    return directory


@pytest.fixture
def user_file(config_home: Path) -> Path:
    """The user's default config file, for a test to write."""
    path = config_home / "tadu" / "config.toml"
    path.parent.mkdir()
    return path


@pytest.fixture
def board_github() -> Iterator[FakeGithub]:
    """A fake GitHub where Ana-Dev reads acme/shop and acme/vault."""
    with fake_github({"Ana-Dev": {"acme/shop", "acme/vault"}}) as fake:
        yield fake


@pytest.fixture
def github() -> Iterator[FakeGithub]:
    """A fake GitHub: Ana-Dev reads acme/shop and acme/vault, bo reads acme/shop."""
    with fake_github({"Ana-Dev": {"acme/shop", "acme/vault"}, "bo": {"acme/shop"}}) as fake:
        yield fake


@pytest.fixture
def shop_github() -> Iterator[FakeGithub]:
    """A fake GitHub where Ana-Dev reads acme/shop."""
    with fake_github({"Ana-Dev": {"acme/shop"}}) as fake:
        yield fake


@pytest.fixture
def clock(monkeypatch: pytest.MonkeyPatch) -> BoardClock:
    """`time.time` moved by hand, starting at a fixed moment."""
    return BoardClock(monkeypatch)


@pytest.fixture
def board_url() -> str | None:
    """The public URL a team board is served behind; None is its own address."""
    return None


@pytest.fixture
def board(tmp_path: Path, github: FakeGithub, board_url: str | None) -> Iterator[BoardServer]:
    """A team board over team_workspace, signing in with the github fixture."""
    with serve_team_board(team_workspace(tmp_path), github, board_url) as server:
        yield server


@pytest.fixture
def start_board(
    board_github: FakeGithub, monkeypatch: pytest.MonkeyPatch
) -> Callable[[list[str]], AbstractContextManager[RunningBoard]]:
    """`start_board(argv)`: `tadu board ...argv` running against board_github."""
    return functools.partial(running_board, github=board_github, monkeypatch=monkeypatch)


@pytest.fixture
def refusing(monkeypatch: pytest.MonkeyPatch) -> None:
    """A board that should not start fails the test instead of serving forever."""
    refuse_to_serve(monkeypatch)


@pytest.fixture(scope="session")
def browser() -> Iterator["Browser"]:
    """A real headless Chromium; see tests/browser.py for where it comes from."""
    with chromium() as launched:
        yield launched


@pytest.fixture
def browser_context(browser: "Browser") -> Iterator["BrowserContext"]:
    """A fresh browser profile: its own cookies and storage, its tabs sharing them."""
    context = browser.new_context()
    context.set_default_timeout(10_000)
    yield context
    context.close()


@pytest.fixture(params=["", "/tadu"], ids=["root", "subfolder"])
def live_team_board(request: pytest.FixtureRequest, tmp_path: Path) -> Iterator[LiveBoard]:
    """A running team board at the root of its host or in a subfolder; Ana-Dev reads shop.

    Its fake GitHub approves the sign-in at once, as Ana-Dev.
    """
    with fake_github_web({"Ana-Dev": {"acme/shop"}}) as (github, _approving):
        board = LiveBoard(team_workspace(tmp_path), github, request.param)
        board.start()
        yield board
        board.stop()


@pytest.fixture
def serving(monkeypatch: pytest.MonkeyPatch) -> list[ThreadingHTTPServer]:
    """`tadu board` stops at once, each server kept to look at its handler; the GitHub
    app's client is in the environment.
    """
    servers: list[ThreadingHTTPServer] = []

    def interrupt(server: ThreadingHTTPServer, _poll_interval: float = 0.5) -> None:
        servers.append(server)
        raise KeyboardInterrupt

    monkeypatch.setattr(ThreadingHTTPServer, "serve_forever", interrupt)
    monkeypatch.setenv("TADU_GITHUB_CLIENT_ID", "Iv1.abc")
    monkeypatch.setenv("TADU_GITHUB_CLIENT_SECRET", "s3cret")
    return servers


@pytest.fixture(autouse=True)
def plain_http_github(monkeypatch: pytest.MonkeyPatch) -> None:
    """The fake GitHub serves http on 127.0.0.1; oauthlib insists on https without this.

    The board itself always talks to https://github.com.
    """
    monkeypatch.setenv("OAUTHLIB_INSECURE_TRANSPORT", "1")


# Property-based tests (hypothesis): quick and the same every run by default; a longer,
# random search with `pytest --hypothesis-profile=thorough`, for CI or before a release.
settings.register_profile("default", max_examples=100, derandomize=True, deadline=None)
settings.register_profile("thorough", max_examples=2000, deadline=None)
settings.load_profile("default")


@pytest.fixture(autouse=True)
def isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    """Git run by tadu in a test never reads the user's or the system's configuration."""
    for name, value in QUIET.items():
        monkeypatch.setenv(name, value)


@pytest.fixture(scope="module")
def fact_repo(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """One git repository per test module; each test makes its own collection directory in it."""
    return git_repo(tmp_path_factory.mktemp("fact_repo"))


@pytest.fixture(scope="session")
def shared_history_repo(tmp_path_factory: pytest.TempPathFactory) -> HistoryRepo:
    """A read-only repository with facts changed in history; copy it before changing it."""
    return fact_history_repo(tmp_path_factory.mktemp("history"))
