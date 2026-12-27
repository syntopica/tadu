"""The session cookie of a request to a board that signs people in."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.cookie_name import cookie_name
from tadu.sign_in_settings import SESSION_COOKIE

if TYPE_CHECKING:
    from tadu.github_sign_in import GithubSignIn


def session_cookie(sign_in: GithubSignIn, cookies: dict[str, str]) -> str | None:
    """The value under the name this board gives its session cookie; None when there is none."""
    return cookies.get(cookie_name(sign_in, SESSION_COOKIE))
