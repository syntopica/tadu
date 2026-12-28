from pathlib import Path


def absolute_program(name: str) -> str:
    """An absolute path of the system the tests run on, for a program nothing starts."""
    return Path("/bin", name).absolute().as_posix()
