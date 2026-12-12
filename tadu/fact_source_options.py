"""The fields each kind of source takes from the command line, in file order."""

from __future__ import annotations

FACT_SOURCE_OPTIONS: dict[str, tuple[str, ...]] = {
    "document": ("root", "path", "page", "reference", "issuer", "quote"),
    "statute": ("citation", "article", "version_date", "url", "quote"),
    "ruling": ("court", "date", "ecli", "number", "paragraph", "root", "path", "quote"),
    "url": ("url", "retrieved", "quote"),
    "message": ("channel", "id", "date", "from", "quote"),
    "attestation": ("by", "date", "quote"),
}
