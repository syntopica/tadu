from tadu.github_sign_in import GithubSignIn
from tadu.session_cookie import session_cookie
from tadu.sign_in_settings import SESSION_COOKIE


def test_only_the_name_this_board_gives_is_read() -> None:
    tls = GithubSignIn("id", "secret", "https://board.example.com")
    assert session_cookie(tls, {f"__Host-{SESSION_COOKIE}": "a", SESSION_COOKIE: "b"}) == "a"
    assert session_cookie(tls, {SESSION_COOKIE: "b"}) is None
