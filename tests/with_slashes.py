def with_slashes(text: str) -> str:
    """Printed text with its paths written as every system but Windows writes them."""
    return text.replace("\\", "/")
