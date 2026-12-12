"""The required fields of each source kind."""

from __future__ import annotations

FACT_SOURCE_FIELDS: dict[str, tuple[str, ...]] = {
    "document": ("path", "sha256", "quote"),
    "statute": ("citation", "article", "version_date"),
    "ruling": ("court", "date"),
    "url": ("url", "retrieved", "quote"),
    "message": ("channel", "id", "date", "from", "quote"),
    "attestation": ("by", "date", "quote"),
}
