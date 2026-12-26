import os
import time
from pathlib import Path

from tadu.item_cache_settings import CACHE_MARK_SECONDS, CACHE_UNUSED_SECONDS
from tadu.mark_cache_used import mark_cache_used
from tadu.remove_unused_caches import remove_unused_caches
from tadu.write_item_cache import write_item_cache


def used(path: Path, seconds: float) -> Path:
    path.write_text("{}")
    then = time.time() - seconds
    os.utime(path, (then, then))
    return path


def test_a_write_removes_only_caches_unused_for_long(tmp_path: Path) -> None:
    old = used(tmp_path / f"items-{'a' * 24}.json", CACHE_UNUSED_SECONDS + 60)
    recent = used(tmp_path / f"checks-{'a' * 24}.json", CACHE_UNUSED_SECONDS - 60)
    other = used(tmp_path / "notes.json", CACHE_UNUSED_SECONDS + 60)
    folder = tmp_path / f"items-{'c' * 24}.json"
    folder.mkdir()
    os.utime(folder, (0, 0))
    write_item_cache(tmp_path / f"items-{'b' * 24}.json", {})
    assert not old.exists()
    assert recent.exists()
    assert other.exists()
    assert folder.is_dir()


def test_a_cache_still_read_is_marked_and_kept(tmp_path: Path) -> None:
    cache = used(tmp_path / f"items-{'a' * 24}.json", CACHE_UNUSED_SECONDS + 60)
    mark_cache_used(cache)
    remove_unused_caches(tmp_path)
    assert cache.exists()


def test_the_mark_is_not_written_on_every_read(tmp_path: Path) -> None:
    cache = used(tmp_path / f"items-{'a' * 24}.json", CACHE_MARK_SECONDS / 2)
    before = cache.stat().st_mtime_ns
    mark_cache_used(cache)
    assert cache.stat().st_mtime_ns == before


def test_a_missing_directory_or_file_is_no_error(tmp_path: Path) -> None:
    remove_unused_caches(tmp_path / "missing")
    mark_cache_used(tmp_path / "missing.json")
