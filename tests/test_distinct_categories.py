from tadu.distinct_categories import distinct_categories


def test_names_that_make_one_slug_stay_apart() -> None:
    shown = ["C#", "C++", "c#", "Bug fixes", "bug-fixes", "C 2", None]
    slugs = ["c", "c", "c", "bug-fixes", "bug-fixes", "c-2", "general"]
    found: list[tuple[dict[str, object], str | None, bool]] = [
        ({"category": slug}, name, name is None) for slug, name in zip(slugs, shown, strict=True)
    ]
    kept = [task["category"] for task, _, _ in distinct_categories(found)]
    assert kept == ["c", "c-2", "c", "bug-fixes", "bug-fixes", "c-2-2", "general"]
