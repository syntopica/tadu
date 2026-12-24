import hashlib
from pathlib import Path

from claimed_fact import claimed_fact
from fact_context import fact_context
from sample_fact_tree import A, B, C, D
from sealed_fact import sealed_fact

from tadu.fact_evidence_findings import fact_evidence_findings
from tadu.sound_fact_files import sound_fact_files

E = "f-eeeeeeee-0000-4000-8000-000000000005"


def source(path: str, sha: str, quote: str = "notified") -> dict[str, object]:
    return {
        "kind": "document",
        "path": path,
        "sha256": sha,
        "quote": quote,
        "checks": {"hash": "ok", "quote": "found"},
    }


def test_each_evidence_code_with_its_severity(tmp_path: Path) -> None:
    (tmp_path / "ok.txt").write_text("it was notified today")
    digest = hashlib.sha256((tmp_path / "ok.txt").read_bytes()).hexdigest()
    (tmp_path / "pic.png").write_bytes(b"\x89PNG")
    pic = hashlib.sha256(b"\x89PNG").hexdigest()
    facts = [
        sealed_fact(A, subject="a", sources=[source("ok.txt", digest)]),
        sealed_fact(B, subject="b", sources=[source("ok.txt", "0" * 64)]),
        sealed_fact(C, subject="c", sources=[source("gone.txt", digest), source("../x", digest)]),
        sealed_fact(
            D, subject="d", sources=[source("ok.txt", digest, "never said"), source("pic.png", pic)]
        ),
        claimed_fact(
            E,
            subject="e",
            sources=[source("gone.txt", digest), source("ok.txt", digest, "never said")],
        ),
    ]
    collection, files, _ = fact_context(tmp_path, facts)
    found = fact_evidence_findings(collection, sound_fact_files(files, collection))
    assert [(f.code, f.severity, Path(f.path).stem) for f in found] == [
        ("V009", "warning", E),
        ("V019", "warning", E),
        ("V008", "error", B),
        ("V009", "warning", C),
        ("V020", "error", C),
        ("V019", "error", D),
        ("V010", "warning", D),
    ]
