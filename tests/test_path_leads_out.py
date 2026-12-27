from pathlib import Path

from tadu.path_leads_out import path_leads_out


def test_a_link_reached_through_a_link_inside_is_followed(tmp_path: Path) -> None:
    top = tmp_path / "shop"
    (top / "docs" / "deep").mkdir(parents=True)
    (top / "open").symlink_to(top / "docs")
    assert not path_leads_out(top, top / "open")
    (top / "docs" / "deep" / "t.json").symlink_to(tmp_path / "private.json")
    assert path_leads_out(top, top / "open")


def test_a_loop_of_links_ends(tmp_path: Path) -> None:
    top = tmp_path / "shop"
    (top / "docs").mkdir(parents=True)
    (top / "docs" / "up").symlink_to(top)
    (top / "a").symlink_to(top / "b")
    (top / "b").symlink_to(top / "a")
    assert not path_leads_out(top, top / "docs")
    assert not path_leads_out(top, top / "a")
