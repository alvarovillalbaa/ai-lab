"""Exercise the smoke input schedule on synthetic character streams, in memory only."""
from contextlib import redirect_stdout, redirect_stderr
from hashlib import sha256, shake_256
import io
import json
from pathlib import Path
import sys
from unittest.mock import patch

from lab.cli import main
from model_tokenizers.utf16 import UTF16Tokenizer

ROOT = Path(__file__).resolve().parents[2]
SMOKE = ROOT / "configs/experiments/lab_300m_pretrain_smoke.json"
PILOT = ROOT / "configs/experiments/lab_300m_pretrain_pilot.json"


def check(ok, label):
    if not ok:
        raise ValueError(f"failed check: {label}")


def record(split, index):
    name = f"synthetic-{split}-{index:04}"
    text = shake_256(name.encode()).hexdigest(256)[:511]
    return {"record_id": name, "group_id": name, "split": split, "text": text,
            "source_uri": "urn:fixture:" + split, "source_revision": "stream-v1",
            "license": "synthetic-software-check-only", "language": "zxx", "domain": "fixture",
            "permission": {"status": "permission_confirmed", "basis": "authored software fixture",
                           "allowed_uses": [split]}, "text_sha256": sha256(text.encode()).hexdigest()}


def catalogue():
    tokenizer = UTF16Tokenizer().inspect()
    identity = {key: tokenizer[key] for key in ("revision", "license", "vocabulary_sha256")}
    identity["sha256"] = tokenizer["artifact_sha256"]
    return {"schema": "model-data.catalogue/v1", "revision": "stream-v1", "tokenizer": identity,
            "sequence_length": 512, "records": [
                *(record(s, 0) for s in ("test", "validation", "calibration")),
                *(record("train", i) for i in range(2048))]}


def invoke(data, *, recipe=SMOKE, pin=None, error=None):
    raw = json.dumps(data, sort_keys=True, separators=(",", ":")).encode()
    out, err = io.StringIO(), io.StringIO()
    with io.TextIOWrapper(io.BytesIO(raw)) as stream, patch.object(sys, "stdin", stream):
        with redirect_stdout(out), redirect_stderr(err):
            code = main(["batches", "--recipe", str(recipe), "--source", "-",
                         "--source-sha256", pin or sha256(raw).hexdigest()])
    if error:
        check(code == 1 and error in err.getvalue() and not out.getvalue(), err.getvalue())
        return
    check(code == 0 and not err.getvalue(), err.getvalue())
    for row in data["records"]:
        check(row["record_id"] not in out.getvalue() and row["text"] not in out.getvalue(),
              "raw sample in public output")
    return json.loads(out.getvalue())


def verify():
    data = catalogue()
    result = invoke(data)
    sampler, restart = result["sampler"], result["restart"]
    check(result["training_launched"] is False and "torch" not in sys.modules, "input-only invocation")
    check(set(result["views"]) == {"train", "validation"}, "family isolation")
    check(result["views"]["validation"]["non_padding_tokens"] == 512, "validation accounting")
    check(sampler["selected_tokens"] == 1048576 and sampler["padding_tokens"] == 0, "tokens")
    check(sampler["targets"] == 1046528 and result["eos_targets"] == 2048, "scored EOS edges")
    check(sampler["updates"] == 128 and sampler["selected_documents"] == 2048
          and sampler["surplus_documents"] == 0, "single pass")
    check(restart["checkpoint"]["update"] == 64 and restart["matched_batches"] == 64
          and restart["checkpoint"]["token_cursor"] == 524288, "sampler replay")
    invoke(data, pin="0" * 64, error="SHA-256 mismatch")
    invoke(data, recipe=PILOT, error="512-token smoke recipe")
    data["records"][0]["group_id"] = data["records"][-1]["group_id"]
    invoke(data, error="cross-partition group leakage")
    data["records"][0] = record("test", 0)
    data["records"].pop()
    invoke(data, error="insufficient non-padding exposure")
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == "__main__":
    verify()
