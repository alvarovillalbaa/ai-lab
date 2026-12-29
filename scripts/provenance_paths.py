"""Resolve current files while leaving historical Git paths untouched."""
from pathlib import Path


def current_file(root: Path, path: str) -> Path:
    root = root.resolve()
    # Components can be at either side of the documentation migration.
    # Choose one layout per checkout so a stale file cannot mask a missing one.
    if (root / "docs/provenance").is_dir():
        if path.startswith("docs/sources/"):
            suffix = path.removeprefix("docs/sources/")
            path = "SOURCES.md" if suffix == "README.md" else "docs/provenance/" + suffix
        elif path.startswith("reports/templates/"):
            path = "reports/" + path.removeprefix("reports/templates/")
        elif path == "templates/llm_run_card.yaml":
            path = "examples/llm/llm_run_card.yaml"
        elif path == "templates/cost_ledger.csv":
            path = "examples/cost_ledger.csv"
    target = (root / path).resolve()
    if not target.is_relative_to(root):
        raise ValueError(f"Unsafe mapped path: {path}")
    return target
