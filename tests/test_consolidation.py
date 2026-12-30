"""Check repository moves without fetching, building or importing a sibling."""
import json
from pathlib import Path
import tomllib
import unittest


ROOT = Path(__file__).resolve().parents[1]
ROUTES = {
    "compute-economics": "compute-runners",
    "compute-planner": "compute-runners",
    "inference-benchmarks": "model-serving",
    "model-tokenizers": "model-data",
    "model-architectures": "model-pretraining",
    "research-artifacts": "experiment-kit",
}


class ConsolidatedPackages(unittest.TestCase):
    def setUp(self):
        self.catalog = json.loads((ROOT / "src/lab/composition.json").read_text())
        self.components = self.catalog["components"]
        self.project = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]

    def test_components_share_a_pin_but_have_distinct_directories(self):
        for name, owner in ROUTES.items():
            with self.subTest(name=name):
                package = self.components[name]
                self.assertEqual(package["repository"], f"alvarovillalbaa/{owner}")
                self.assertEqual(package["subdirectory"], f"packages/{name}")
                self.assertRegex(package["revision"], r"^[a-f0-9]{40}$")
                self.assertEqual(package["revision"], self.components[owner]["revision"])
        identities = [(c["repository"], c.get("subdirectory")) for c in self.components.values()]
        self.assertEqual(len(set(identities)), len(identities))

    def test_selectors_use_the_right_distribution_and_full_git_path(self):
        def requirement(name):
            item = self.components[name]
            path = "#subdirectory=" + item["subdirectory"] if "subdirectory" in item else ""
            return f"{name} @ git+https://github.com/{item['repository']}.git@{item['revision']}{path}"

        self.assertEqual(self.project["dependencies"], [requirement("experiment-kit")])
        extras = self.project["optional-dependencies"]
        for selector in ("economics", "planning", "compute"):
            with self.subTest(selector=selector):
                members = self.catalog["profiles"][selector]
                targets = [name for name in members if name != "experiment-kit"]
                self.assertCountEqual(extras[selector], [requirement(n) for n in targets])
        self.assertEqual(extras["economics"], [requirement("compute-economics")])
        self.assertEqual(extras["planning"], [requirement("compute-planner")])
        self.assertCountEqual(extras["compute"], extras["economics"] + extras["planning"])
