from pathlib import Path

from tadu.parse_strict_json import parse_strict_json


def working_facts(root: Path) -> dict[str, dict[str, object]]:
    """Every fact file under the collection's folders, by id."""
    out: dict[str, dict[str, object]] = {}
    for path in sorted((root / "facts").glob("*/*.json")):
        data = parse_strict_json(path.read_text(encoding="utf-8"))
        assert isinstance(data, dict)
        out[str(data["id"])] = data
    return out
