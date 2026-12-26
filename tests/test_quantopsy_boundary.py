"""Check the source CLI contract without installing Lab extras or loading weights."""

import json
from pathlib import Path
import re
import tomllib
import unittest


ROOT = Path(__file__).resolve().parents[1]


class QuantopsyBoundary(unittest.TestCase):
    def test_guide_uses_the_selected_source_revision(self):
        manifest = json.loads((ROOT / "src/lab/composition.json").read_text())
        tool = manifest["components"]["quantopsy"]
        self.assertEqual(tool["repository"], "alvarovillalbaa/quantopsy")
        self.assertRegex(tool["revision"], r"^[0-9a-f]{40}$")
        self.assertEqual(tool["distribution"], "source")
        guide = (ROOT / "docs/references/quantopsy.md").read_text()
        self.assertIn(tool["entrypoint"] + " compare-behavior", guide)
        refs = re.findall(r"github\.com/alvarovillalbaa/quantopsy/(?:tree|blob)/([^/)]+)", guide)
        self.assertEqual(set(refs), {tool["revision"]})

    def test_install_profiles_remain_independent(self):
        manifest = json.loads((ROOT / "src/lab/composition.json").read_text())
        for profile, members in manifest["profiles"].items():
            self.assertNotIn("quantopsy", members, profile)
        project = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
        for group in [project["dependencies"], *project["optional-dependencies"].values()]:
            for requirement in group:
                self.assertNotIn("quantopsy", requirement.lower())
