from sample_task import sample_id

from tadu.v1_task import v1_task


def test_an_estimate_is_kept_only_as_whole_minutes() -> None:
    def estimate(text: str) -> object:
        block = ("- [ ] Ship it", "", f"  Estimate: {text}")
        return v1_task(block, None, "TODO.md:1")[0].get("estimate")

    assert estimate("90") == 90
    assert estimate("\u00b2") is None
    assert estimate("1h") is None


def test_an_id_that_is_not_a_task_id_stays_in_the_notes() -> None:
    def converted(text: str) -> dict[str, object]:
        block = ("- [ ] Ship it", "", f"  ID: {text}")
        return v1_task(block, None, "TODO.md:1")[0]

    assert converted(sample_id(1))["id"] == sample_id(1)
    derived = v1_task(("- [ ] Ship it",), None, "TODO.md:1")[0]["id"]
    for text in ("../../../x", "a/b", "SHOP-12"):
        task = converted(text)
        assert (task["id"], task["notes"]) == (derived, [f"ID: {text}"])
