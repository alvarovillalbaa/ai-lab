import json
import unittest
from pathlib import Path

from compute_planner import providers_for
from experiment_kit import validate_record, validate_spec


ROOT = Path(__file__).resolve().parents[1]


class ValidationTests(unittest.TestCase):
    def test_experiment_configs_validate(self):
        for path in sorted((ROOT / "configs" / "experiments").glob("*.json")):
            with self.subTest(path=path.name):
                spec = json.loads(path.read_text(encoding="utf-8"))
                if path.name == "verification.json":
                    # The headless verifier owns this request contract.
                    continue
                validator = validate_record if path.name == "cpu_smoke.json" else validate_spec
                self.assertEqual(validator(spec), [])

    def test_planned_from_scratch_examples(self):
        folder = ROOT / "configs" / "experiments"
        expected = {"smoke": (128, 64), "pilot": (2048, 256)}
        historical = {"lab_20m_tiny_pretrain.json", "lab_124m_pretrain_smoke.json"}
        for path in folder.glob("*.json"):
            if path.name in historical:
                continue
            spec = json.loads(path.read_text(encoding="utf-8"))
            if spec.get("stage") != "pretrain":
                continue
            model = spec["model"]
            self.assertGreaterEqual(model["parameters"], 300_000_000, path)
            self.assertIn(model["name"], {"lab-300m", "lab-1b", "lab-3b", "lab-7b", "lab-32b"})
            if path.stem not in {"lab_300m_pretrain_smoke", "lab_300m_pretrain_pilot"}:
                continue
            self.assertEqual(model["name"], "lab-300m")
            self.assertEqual(model["initialization"], "random")
            self.assertTrue(model["tied_embeddings"])
            d = model["width"]
            self.assertEqual(d, model["head_dim"] * model["query_heads"])
            kv = model["head_dim"] * model["kv_heads"]
            block = 2*d*d + 2*d*kv + 2*d + 3*d*model["ffn_width"]
            count = (model["vocab_size"] + 1)*d + model["layers"]*block
            self.assertEqual(count, model["parameters"])
            self.assertEqual(count, 300_459_008)
            train = spec["training"]
            steps, interval = expected.pop(path.stem.split("_")[-1])
            self.assertEqual(train["tokens_target"], steps * train["global_batch_tokens"])
            self.assertEqual(train["global_batch_tokens"] % train["sequence_length"], 0)
            self.assertEqual(spec["checkpointing"]["interval_steps"], interval)
            self.assertLess(interval, steps)
            self.assertEqual(spec["budget"]["hard_cap_usd"], 0)
        self.assertFalse(expected)

    def test_invalid_spec_reports_missing_keys(self):
        issues = validate_spec({"experiment_id": "bad"})
        self.assertIn("missing top-level key: budget", issues)
        self.assertIn("missing top-level key: resources", issues)

    def test_routing_knows_public_serving(self):
        self.assertEqual(providers_for("serving_public")[0], "baseten")


if __name__ == "__main__":
    unittest.main()
