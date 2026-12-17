from tadu.fact_manifest_keys import FACT_MANIFEST_KEYS


def test_manifest_keys() -> None:
    assert "claimed_stale_after_days" in FACT_MANIFEST_KEYS
    assert len(FACT_MANIFEST_KEYS) == 11
