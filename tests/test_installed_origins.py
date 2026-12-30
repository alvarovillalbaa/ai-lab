"""Offline negative controls for the migration checker. No installation required."""
from copy import deepcopy
import importlib.util
import json
from pathlib import Path
import unittest
from unittest.mock import Mock, patch


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("check_installed", ROOT / "scripts/check-installed.py")
CHECK = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CHECK)
CATALOG = json.loads((ROOT / "src/lab/composition.json").read_text(encoding="utf-8"))


def evidence(key):
    pin = CATALOG["components"][key]
    item = {
        "url": f"https://github.com/{pin['repository']}.git",
        "vcs_info": {"vcs": "git", "commit_id": pin["revision"]},
    }
    if "subdirectory" in pin:
        item["subdirectory"] = pin["subdirectory"]
    return item


class InstalledOrigins(unittest.TestCase):
    def test_selected_origins_including_sdk(self):
        for name in set(CHECK.MODULES) - {"clous-llm-lab"}:
            with self.subTest(distribution=name):
                key = "open-evals" if name == "open-evals-sdk" else name
                receipt = CHECK.check_origin(name, evidence(key), CATALOG, require_git=True)
                self.assertEqual(receipt["revision"], CATALOG["components"][key]["revision"])

    def test_legacy_origins_rejected_before_import(self):
        for name in ("compute-planner", "compute-economics"):
            item = evidence(name)
            item["url"] = f"https://github.com/alvarovillalbaa/{name}.git"
            distribution = Mock()
            distribution.read_text.return_value = json.dumps(item)
            with self.subTest(name=name), patch.object(CHECK.metadata, "distribution",
                                                       return_value=distribution), \
                    patch.object(CHECK.importlib, "import_module") as loader:
                with self.assertRaisesRegex(RuntimeError, "repository mismatch"):
                    CHECK.check_install(name, CATALOG)
                loader.assert_not_called()

    def test_same_repository_wrong_package_and_commit(self):
        name = "compute-planner"
        item = evidence(name)
        for directory in (None, "packages/compute-economics", "../compute-planner"):
            with self.assertRaisesRegex(RuntimeError, "directory mismatch"):
                CHECK.check_origin(name, dict(item, subdirectory=directory), CATALOG)
        item["vcs_info"]["commit_id"] = "0" * 40
        with self.assertRaisesRegex(RuntimeError, "commit mismatch"):
            CHECK.check_origin(name, item, CATALOG)

    def test_missing_origin_never_counts_as_git_proof(self):
        for item in ({}, {"archive_info": {"hashes": {}}}):
            self.assertEqual(CHECK.check_origin("experiment-kit", item, CATALOG)["source"],
                             "unverified_non_vcs")
            with self.assertRaisesRegex(RuntimeError, "lacks Git"):
                CHECK.check_origin("experiment-kit", item, CATALOG, require_git=True)
        for item in ({"dir_info": {"editable": True}}, {"vcs_info": None}, [], None):
            with self.assertRaises(RuntimeError):
                CHECK.check_origin("experiment-kit", item, CATALOG)

    def test_same_schema_stale_installed_catalog(self):
        copy = deepcopy(CATALOG)
        CHECK.check_catalog(copy, CATALOG)
        copy["components"]["compute-economics"]["revision"] = "0" * 40
        with self.assertRaisesRegex(RuntimeError, "installed Lab composition"):
            CHECK.check_catalog(copy, CATALOG)


if __name__ == "__main__":
    unittest.main()
