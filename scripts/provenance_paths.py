"""Resolve current files while leaving historical Git paths untouched."""
from pathlib import Path


def current_file(root: Path, path: str) -> Path:
    root = root.resolve()
    # Components can be at either side of the documentation migration.
    # Choose one layout per checkout so a stale file cannot mask a missing one.
    if path.startswith("docs/sources/") and (root / "docs/provenance").is_dir():
        suffix = path.removeprefix("docs/sources/")
        path = "SOURCES.md" if suffix == "README.md" else "docs/provenance/" + suffix
    target = (root / path).resolve()
    if not target.is_relative_to(root):
        raise ValueError(f"Unsafe mapped path: {path}")
    return target
