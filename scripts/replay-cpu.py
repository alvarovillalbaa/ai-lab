"""Replay the source-only CPU checks from trusted local Git objects."""
import argparse
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / "docs/roadmap/2027/source-replay.json"


def stage(roots, directory):
    selected = json.loads(SOURCES.read_bytes())
    if roots.keys() != selected.keys():
        raise ValueError(f"Expected local repositories for {sorted(selected)}")
    paths = []
    for owner, record in selected.items():
        data = subprocess.check_output(
            ["git", "-C", roots[owner], "archive", "--format=tar", record["commit"],
             "--", *record["roots"]],
            env=dict(os.environ, GIT_NO_LAZY_FETCH="1", GIT_NO_REPLACE_OBJECTS="1"))
        with tarfile.open(fileobj=io.BytesIO(data), mode="r:") as archive:
            for entry in archive:
                if not entry.isfile() or not entry.name.endswith(".py"):
                    continue
                path = directory / owner / entry.name
                if not path.resolve().is_relative_to(directory / owner):
                    raise ValueError("Unexpected archive path")
                path.parent.mkdir(parents=True, exist_ok=True)
                with path.open("xb") as target:
                    target.write(archive.extractfile(entry).read())
        for source in record["roots"]:
            path = directory / owner / source
            if not any(path.glob("*/__init__.py")):
                raise ValueError(f"Missing package in {owner}/{source}")
            paths.append(path)
    return paths


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("roots", type=Path, help="JSON object mapping owner names to checkout paths")
    args = parser.parse_args()
    with TemporaryDirectory(prefix="lab-source-replay-") as tmp:
        paths = stage(json.loads(args.roots.read_bytes()), Path(tmp).resolve())
        env = dict(os.environ, PYTHONNOUSERSITE="1",
                   PYTHONPATH=os.pathsep.join(map(str, [ROOT / "src", *paths])))
        for command in (["-m", "unittest", "discover", "-s", "tests"],
                        ["-m", "unittest", "discover", "-s", "tests/integration",
                         "-p", "test_decimal_verification.py"],
                        ["experiments/reference_program/check_batches.py"]):
            subprocess.run([sys.executable, "-B", "-P", "-S", *command],
                           env=env, cwd=ROOT, timeout=120, check=True)
    if Path(tmp).exists():
        raise RuntimeError("The temporary staging directory remains")


if __name__ == "__main__":
    main()
