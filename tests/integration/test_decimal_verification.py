"""T2: Lab forwards actual decimal checker evidence and exit status."""

from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


ROOT = Path(__file__).resolve().parents[2]
EXAMPLE = ROOT / "tests/fixtures/decimal-verification-v1.json"


class DecimalVerificationTests(unittest.TestCase):
    def invoke(self, module, *args):
        return subprocess.run([sys.executable, "-B", "-m", module, *map(str, args)],
                              capture_output=True, timeout=15)

    def verify(self, path):
        return self.invoke("lab.cli", "verify", "--checker", "decimal_tolerance/v1", path)

    def test_returns_byte_identical_verifier_evidence_for_accepted_and_rejected_answers(self):
        with TemporaryDirectory() as scratch:
            path = Path(scratch) / "request.json"
            request = json.loads(EXAMPLE.read_bytes())
            for token, status, reason in (("100.1", 0, "within_tolerance"),
                                          ("100.10000000000000001", 1, "outside_tolerance"),
                                          ("NaN", 1, "invalid_candidate_decimal")):
                with self.subTest(token=token):
                    path.write_text(json.dumps({**request, "candidate": token}), encoding="utf-8")
                    direct = self.invoke("verification_runtime.numeric", path)
                    result = self.verify(path)
                    self.assertEqual(result.returncode, status, result.stderr)
                    self.assertEqual((direct.returncode, direct.stdout), (status, result.stdout))
                    report = json.loads(result.stdout)
                    self.assertEqual(report["verifier"], "decimal_tolerance/v1")
                    self.assertEqual((report["accepted"], report["reason"]), (status == 0, reason))
                    self.assertEqual(report["candidate_sha256"], sha256(token.encode()).hexdigest())

    def test_invalid_requests_are_cli_errors_without_evidence(self):
        source = EXAMPLE.read_text(encoding="utf-8")
        invalid = (source.replace('"relative": "0.001"', '"relative": "-1"'),
                   source.replace('"reference": "100"', '"reference": "100", "reference": "200"'),
                   source.replace('"candidate": "100.1"', '"candidate": 100.1'),
                   source + " " * 65536)
        with TemporaryDirectory() as scratch:
            path = Path(scratch) / "request.json"
            for payload in invalid:
                with self.subTest(payload=payload[:200]):
                    path.write_text(payload, encoding="utf-8")
                    result = self.verify(path)
                    self.assertEqual((result.returncode, result.stdout), (2, b""))
                    self.assertTrue(result.stderr.startswith(b"ERROR:"), result.stderr)

    def test_unselected_checker_uses_the_legacy_exact_match_entry_point(self):
        path = ROOT / "configs/experiments/verification.json"
        direct = self.invoke("verification_runtime.cli", path)
        lab = self.invoke("lab.cli", "verify", path)
        self.assertEqual((lab.returncode, lab.stdout), (0, direct.stdout), lab.stderr)
        self.assertEqual(json.loads(lab.stdout)["verifier"], "exact_match/v1")
