import json
from pathlib import Path

GOLDEN = Path(__file__).parent / "golden"


def golden_check(name: str, text: str, *, update: bool) -> None:
    """Compare text with tests/golden/<name>, or rewrite that file when update is set."""
    path = GOLDEN / name
    if update:
        path.parent.mkdir(exist_ok=True)
        path.write_text(text, encoding="utf-8")
    assert path.read_text(encoding="utf-8") == text, f"{name} differs from the golden file"


def golden_json(value: object) -> str:
    return json.dumps(value, indent=2, ensure_ascii=False, sort_keys=True) + "\n"
