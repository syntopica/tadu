from golden_format2_first_id import FORMAT2_FIRST_ID
from golden_task import task


def format2_tasks() -> list[dict[str, object]]:
    return [
        task(201, "Draft the onboarding guide", "pending", priority="high", labels=["docs"]),
        task(202, "Review the export format", "in_progress", blocked_by=[FORMAT2_FIRST_ID]),
        task(
            203,
            "Keep a vendor note",
            "pending",
            **{"x-vendor": {"x-ticket": "V-1", "plain": [1, 2]}, "unknown_key": "kept"},
        ),
        task(
            204,
            "Export the lock file",
            "done",
            closed="2026-10-21",
            result="Exported.",
            evidence=["CI passes"],
        ),
        task(
            205,
            "Recommend a merge driver",
            "cancelled",
            closed="2026-10-12",
            resolution="Rejected.",
        ),
        task(
            206,
            "Retire the old importer",
            "done",
            closed="2025-01-05",
            result="Removed.",
            evidence=["CI passes"],
        ),
        task(208, "Renew the certificate", "pending", due="2026-11-10", check_on="2026-11-14"),
    ]
