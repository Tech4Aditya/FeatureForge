import difflib
from pathlib import Path


def ablate_text(src: str, c) -> str:
    """Keep signature + docstring; replace the implementation (and its comments) with NotImplementedError."""
    lines = src.splitlines(keepends=True)
    stub = " " * c.indent + f'raise NotImplementedError("{c.qualname} has been removed; implement it")\n'
    return "".join(lines[: c.doc_end] + [stub] + lines[c.end_line:])


def make_patch(relpath: str, old: str, new: str) -> str:
    return "".join(difflib.unified_diff(old.splitlines(True), new.splitlines(True),
                                        f"a/{relpath}", f"b/{relpath}"))
