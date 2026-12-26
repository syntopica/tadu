import json

from tadu.doctor_lines import doctor_lines
from tadu.finding import Finding

UI = "category 'ui' is not declared in tadu.json"


def warning(path: str, message: str = UI, code: str = "J008") -> Finding:
    return Finding(code, "warning", path, 0, message)


FINDINGS = [
    warning("shop/.tadu/closed/t-1.json"),
    warning("shop/.tadu/open/t-2.json"),
    warning("shop/.tadu/open/t-2.json", "needs triage: type untriaged", "J010"),
    warning("shop/.tadu/archive/2026/t-3.json"),
    warning("shop/.tadu/open/t-4.json", "category 'web' is not declared in tadu.json"),
    warning("blog/todo/closed/t-5.json"),
    warning("blog/todo/closed/t-6.json"),
    warning("shop/.tadu/open/t-4.json", "needs triage: type untriaged", "J010"),
]


def test_text_has_one_line_per_undeclared_name_of_a_backlog() -> None:
    assert doctor_lines(FINDINGS, as_json=False) == [
        f"shop/.tadu/open/t-2.json:0: warning J008 {UI} (3 tasks, 1 open)",
        "shop/.tadu/open/t-2.json:0: warning J010 needs triage: type untriaged",
        "shop/.tadu/open/t-4.json:0: warning J008 category 'web' is not declared in tadu.json",
        f"blog/todo/closed/t-5.json:0: warning J008 {UI} (2 tasks, 0 open)",
        "shop/.tadu/open/t-4.json:0: warning J010 needs triage: type untriaged",
    ]


def test_json_has_every_finding() -> None:
    lines = doctor_lines(FINDINGS, as_json=True)
    assert [json.loads(line)["path"] for line in lines] == [f.path for f in FINDINGS]
