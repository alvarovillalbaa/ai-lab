"""Verify the candidate composition using local, caller-selected synthetic fixtures."""
import argparse
from contextlib import redirect_stdout, redirect_stderr
from hashlib import sha256
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from data_feedback.io import read
from data_feedback.training import materialize
from inference_benchmarks.decisions import compare, fingerprint
from lab.cli import main
from model_architectures import decisions, family
from model_data.reference import prepare_reference, write_reference
from model_serving.decisions import DecisionRuntime, memory_projection
from model_tokenizers.utf16 import UTF16Tokenizer

ROOT = Path(__file__).resolve().parents[2]
RECIPE = ROOT / "recipes/document-review.yaml"
SMOKE = ROOT / "configs/experiments/lab_300m_pretrain_smoke.json"
PILOT = ROOT / "configs/experiments/lab_300m_pretrain_pilot.json"


def check(ok, label):
    if not ok:
        raise ValueError(f"failed check: {label}")


def cli(*args, error=None):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = main(list(map(str, args)))
    if error is not None:
        check(code == 1 and error in err.getvalue(), f"expected {error}, received {err.getvalue()}")
        return
    check(code == 0, err.getvalue())
    return json.loads(out.getvalue())


def reference(directory, source, pin):
    counts = cli("reference")["models"]
    check(len(counts) == 5 and min(m["parameters"] for m in counts.values()) == 300459008,
          "reference floor")
    kv = memory_projection(family.manifest("lab-32b"), live_tokens=8 * 4096)
    check(kv["bf16_kv_bytes"] == 11625 * 2**30 // 1000 and not kv["observed"], "32B KV projection")
    pilot = cli("reference", PILOT)["schedule"]
    check(pilot["updates"] == 2048 and pilot["evaluation_steps"] == list(range(128, 2049, 128)),
          "pilot schedule")
    release = directory / "packed"
    data = prepare_reference(source.read_bytes(), expected_sha256=pin, tokenizer=UTF16Tokenizer())
    manifest_sha256 = write_reference(data, release)
    flags = ["--data-dir", release, "--manifest-sha256", manifest_sha256]
    result = cli("reference", SMOKE, *flags)
    check(result["schedule"]["checkpoint_steps"] == [64, 128] and not result["training_launched"],
          "smoke schedule")
    check(result["data"]["splits"]["train"]["eos_targets"] == data.manifest["splits"]["train"]["records"],
          "EOS labels")
    cli("reference", PILOT, *flags, error="differ")
    shard = next((release / "data/shards/train").glob("*.json"))
    shard.write_bytes(shard.read_bytes() + b" ")
    cli("reference", SMOKE, *flags, error="SHA-256")
    return {"manifest": manifest_sha256, "model": result["schedule"]["model_manifest_sha256"],
            "data": result["data"]["splits"], "missing_tokens": result["data"]["single_pass_shortfall"]}


def journal(directory, manifest):
    release = directory / "views"
    receipt = materialize(read(manifest), root=manifest.parent, directory=release,
                          seed=42, revision="fixture-v1")
    pin = sha256((release / "receipt.json").read_bytes()).hexdigest()
    frozen = directory / "plan.json"
    flags = ["--data-dir", release, "--receipt-sha256", pin, "--samples", 1]
    workspace = directory / "journal"
    denied = directory / "unapproved.json"
    recipe = json.loads(RECIPE.read_bytes())
    recipe["source"]["approved"] = False
    denied.write_text(json.dumps(recipe), encoding="utf-8")
    cli("pt", "plan", "--recipe", denied, "--out", frozen, error="unapproved")
    check(not frozen.exists(), "denied plan written")
    for backend in ("tinker", "trl"):
        proposal_path = directory / (backend + ".json")
        proposal = cli("pt", "plan", "--recipe", RECIPE, "--backend", backend, "--max-usd", 20,
                       "--out", proposal_path)
        check(not proposal["executable"], "provider dispatch")
        cli("pt", "run", "--plan", proposal_path, "--workspace", workspace,
            error="only the synthetic fixture")
        check(not workspace.exists(), "provider proposal created a journal")
    result = cli("pt", "plan", "--recipe", RECIPE, *flags, "--out", frozen)
    check(result["journal"]["inputs"]["source_data"]["sha256"] == receipt["views"]["sft"]["sha256"],
          "bound training digest")
    check(result["journal"]["inputs"]["holdout"]["sha256"] == receipt["partition_sha256"]["development"],
          "development digest")
    options = ["--workspace", workspace, "--plan-sha256", result["plan_sha256"]]
    prefix = cli("pt", "run", "--plan", frozen, "--until", "verify", *options)
    check(prefix["completed"] == ["prepare", "verify"], "partial run")
    directory_run = workspace / result["run_id"]
    before = {p: (p.stat().st_ino, p.read_bytes()) for p in directory_run.glob("*.json")}
    resumed = cli("pt", "resume", "--run-id", result["run_id"], *options)
    check(before and all((p.stat().st_ino, p.read_bytes()) == v for p, v in before.items()),
          "journal prefix preserved")
    check(resumed["decision"] == "hold" and "missing_metrics" in resumed["stage_reasons"],
          "no decision from missing evidence")
    check(resumed == cli("pt", "resume", "--run-id", result["run_id"], *options),
          "terminal resume")
    check(resumed == cli("pt", "compare", "--candidate", result["run_id"], "--baseline", "base-skills",
                         "--split", "development", *options), "replay")
    cli("pt", "resume", "--run-id", result["run_id"], "--workspace", workspace,
        "--plan-sha256", "0" * 64, error="pin")
    (release / "sft.jsonl").write_text("{}\n")
    cli("pt", "plan", "--recipe", RECIPE, *flags, error="digest_mismatch")
    return {"receipt": pin, "plan": result["plan_sha256"], "journal": resumed["journal_sha256"],
            "decision": resumed["decision"], "reasons": resumed["stage_reasons"]}


def typed_control():
    """One deterministic request for format checks. No learned candidate or timed comparison."""
    runtime = DecisionRuntime()
    raw = decisions.rule_artifact()
    pin = sha256(raw).hexdigest()
    request = decisions.revision_case("r1", before=3, after=5)
    runtime.load(raw, expected_sha256=pin, adapter=decisions)
    try:
        result = runtime.request(request)
    finally:
        runtime.unload()
    trace = result["trace"]
    check(not runtime.status()["ready"] and trace["input_sha256"] == fingerprint(request),
          "runtime handoff")
    answer = result["response"]["answers"][0]
    check(answer["chosen"] == "increase" and sorted(answer["evidence"]) == ["after", "before"],
          "analytic answer")
    scorer = sha256(Path(__file__).read_bytes()).hexdigest()
    workload = {"schema": "decision-workload/v1", "conditions_sha256": fingerprint("format-only"),
                "scorer_sha256": scorer, "currency": "USD", "timeout_ns": 10**10,
                "requests": [{"request_id": "r1", "input_sha256": fingerprint(request),
                              "family": "duration", "state": "s1", "seed": 42, "block": "one",
                              "scheduled_ns": 0, "decisions": 1}]}
    brier = sum((p - (key == "increase"))**2 for key, p in
                zip(answer["option_ids"], answer["probabilities"], strict=True))
    observation = {"request_id": "r1", "input_sha256": trace["input_sha256"], "outcome": "ok",
                   "validated_ns": trace["elapsed_ns"], "variable_cost": None, "score": {
                       "scorer_sha256": scorer, "correct": 1, "covered": 1, "critical": False,
                       "workflow": True, "brier": brier}}
    arm = {"workload_sha256": fingerprint(workload), "artifact_sha256": pin,
           "fixed_cost": None, "observations": [observation]}
    paired = compare(workload, arm, {**arm, "observations": []})
    check(paired["candidate"]["failures"] == 1 and paired["effects"]["cost_ratio"] is None
          and paired["paired_bounds"] is None, "missing candidate must stay missing")
    return {"rule_sha256": pin, "absent_response_charged_as_failure": True}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--source-sha256", required=True)
    parser.add_argument("--training-manifest", type=Path, required=True)
    args = parser.parse_args()
    with TemporaryDirectory(prefix="lab-handoff-") as tmp:
        folder = Path(tmp)
        report = {"scope": "software_fixtures", "reference": reference(folder, args.source, args.source_sha256),
                  "pt": journal(folder, args.training_manifest), "decision": typed_control()}
    check(not folder.exists(), "temporary resource teardown")
    print(json.dumps(report, indent=2))
