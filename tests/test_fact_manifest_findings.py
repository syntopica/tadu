import json
from pathlib import Path

from sample_fact_repo import MANIFEST

from tadu.fact_manifest_findings import fact_manifest_findings


def manifest(root: Path, name: str, body: object) -> Path:
    folder = root / name
    folder.mkdir(parents=True)
    path = folder / "tadu-facts.json"
    path.write_text(json.dumps(body))
    return path


def test_each_manifest_defect_with_its_code(tmp_path: Path) -> None:
    good = manifest(tmp_path, "good", MANIFEST)
    unknown = manifest(tmp_path, "unknown", {**MANIFEST, "bogus": 1})
    newer = manifest(tmp_path, "newer", {**MANIFEST, "tadu": 3})
    in_todo = manifest(tmp_path, ".tadu/inner", MANIFEST)
    outer = manifest(tmp_path, "outer", MANIFEST)
    inner = manifest(tmp_path, "outer/inner", MANIFEST)
    manifests = (good, unknown, newer, in_todo, outer, inner)
    found = fact_manifest_findings(tmp_path, tuple(sorted(manifests)))
    got = sorted({(f.code, f.severity, Path(f.path).parent.name) for f in found})
    assert got == [
        ("K001", "error", "newer"),
        ("K001", "error", "unknown"),
        ("K002", "error", "inner"),
    ]
    assert any("upgrade" in f.message for f in found if f.code == "K001")
    assert any("bogus" in f.message for f in found if f.code == "K001")
