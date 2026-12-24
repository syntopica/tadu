from pathlib import Path

import pytest
from git_repo import git, git_repo
from remote_repo import remote_repo
from sample_link import LINK

from tadu.fetch_remote_tip import fetch_remote_tip
from tadu.history_error import HistoryError
from tadu.link_commit import link_commit
from tadu.signs_commits import signs_commits

SIGNER = """#!/bin/sh
cat > /dev/null
echo "[GNUPG:] SIG_CREATED D" >&2
echo "-----BEGIN PGP SIGNATURE-----"
echo "-----END PGP SIGNATURE-----"
"""


@pytest.mark.parametrize(("value", "signs"), [("true", True), ("1", True), ("false", False)])
def test_the_setting_as_git_reads_it(tmp_path: Path, value: str, signs: bool) -> None:  # noqa: FBT001 - a case's answer
    root = git_repo(tmp_path)
    assert not signs_commits(root)
    git(root, "config", "commit.gpgSign", value)
    assert signs_commits(root) is signs


def test_a_link_commit_is_signed_like_any_other(tmp_path: Path) -> None:
    _, clone = remote_repo(tmp_path)
    tip = fetch_remote_tip(clone)
    signer = tmp_path / "signer"
    signer.write_text(SIGNER)
    signer.chmod(0o755)
    git(clone, "config", "gpg.program", str(signer))
    assert "gpgsig" not in git(clone, "cat-file", "-p", link_commit(tip, LINK, "chore: link"))
    git(clone, "config", "commit.gpgSign", "true")
    assert "gpgsig" in git(clone, "cat-file", "-p", link_commit(tip, LINK, "chore: link"))
    signer.write_text("#!/bin/sh\nexit 1\n")
    with pytest.raises(HistoryError):
        link_commit(tip, LINK, "chore: link")
