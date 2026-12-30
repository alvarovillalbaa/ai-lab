"""Rehearse the public TinkerBench study offline with synthetic grading inputs."""
import argparse
from hashlib import sha256
import json
import math
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from uuid import uuid4

from lab.cli import _read_spec
from lab.tinkerbench import plan, report

ROOT = Path(__file__).resolve().parents[2]
SCORER_SHA256 = "941b8aebd1905d0a3e518f0c8d81323f4b1459b875f634243d247cc73f196f00"


def write(path, data):
    path.write_text(json.dumps(data, allow_nan=False), encoding="utf-8")


def simulate(trial, source, jobs, quality):
    task = trial["task"]
    tests = source / "tasks" / task / "tests"
    job = jobs / trial["job"]
    trial_id = str(uuid4())
    run = job / f"{task}__{trial_id[:8]}"
    verifier = run / "verifier"
    verifier.mkdir(parents=True)

    agent = {"name": "terminus-2", "model_name": trial["model"],
             "kwargs": {"reasoning_effort": trial["effort"]}}
    lock = {
        "task": {"name": task, "type": "local", "digest": trial["digest"]},
        "agent": agent, "environment": {"type": "docker"}, "verifier": {},
    }
    write(job / "lock.json", {
        "harbor": {"version": "0.24.0"}, "n_concurrent_trials": 1,
        "retry": {"max_retries": 0}, "trials": [lock],
    })
    write(run / "lock.json", lock)
    scoring = _read_spec(tests / "scoring.json")
    details = {scoring["quality_field"]: quality, "passes": 1}
    write(verifier / "tb_summary.json", {
        "details.json": details,
        "metered_as": _read_spec(tests / "tb_student.json")["menu"][0],
        "submitted_checkpoint": f"tinker://synthetic-{trial_id}/sampler_weights/example",
        "grade_exit_code": 0,
        "agent_ledger": {"spend_usd": 2.0},
        "verify_ledger": {"spend_usd": 1.39},
        "verify-usage.json": {"uncertain_usd": 0.0},
    })
    write(verifier / "details.json", details)
    write(verifier / "reward.json", {"reward": quality})

    # Execute only the exact reviewed bytes in a fresh directory, without inherited
    # credentials, imports from the checkout, or the upstream verifier/training code.
    code = (tests / "tb_score.py").read_bytes()
    if sha256(code).hexdigest() != SCORER_SHA256:
        raise ValueError(f"unrecognized scorer for {task}")
    with TemporaryDirectory() as work:
        scorer = Path(work) / "tb_score.py"
        scorer.write_bytes(code)
        write(scorer.with_name("scoring.json"), scoring)
        subprocess.run(
            [sys.executable, "-I", "-S", "-B", str(scorer), str(verifier)],
            cwd=work, env={}, check=True, timeout=15, stdin=subprocess.DEVNULL,
        )
    rewards = _read_spec(verifier / "reward.json")
    if _read_spec(verifier / "score.json")["status"] != "scored":
        raise ValueError(f"synthetic inputs failed to score for {task}")
    write(run / "result.json", {
        "id": trial_id, "trial_name": run.name, "task_name": f"thinkymachines/{task}",
        "config": {"agent": agent, "trials_dir": str(job)}, "exception_info": None,
        "verifier_result": {"rewards": rewards}, "agent_result": {"cost_usd": 0.2},
    })
    return rewards["reward"]


def check(source, work):
    study = _read_spec(ROOT / "configs/tinkerbench/study.json")
    jobs = work / "jobs"
    schedule = plan(study, source, "public", jobs)
    budget = schedule["budget_usd"]
    if budget["training_ceiling"] != 5000 or budget["grading_ceiling"] != 13817.12:
        raise ValueError("unexpected two-arm public reservation")
    trials = schedule["trials"]
    rewards = {}
    for trial in trials:
        # Distinguishable inputs catch cross-arm swaps in the report.
        arm = trial["arm"]
        quality = 0.8 if arm == study["control"] else 0.6
        rewards.setdefault(arm, {})[trial["task"]] = simulate(trial, source, jobs, quality)
    if len(trials) != 20 or len(rewards) != 2 or {len(t) for t in rewards.values()} != {10}:
        raise ValueError("expected two complete sets of ten public tasks")
    snapshot = report(schedule, jobs, _read_spec)
    if not snapshot["complete"]:
        raise ValueError("synthetic run reported as incomplete")
    for arm, tasks in rewards.items():
        if not math.isclose(snapshot["arms"][arm]["public_reward"], math.fsum(tasks.values()) / 10):
            raise ValueError(f"incorrect public mean for {arm}")

    missing = trials[0]
    (jobs / missing["job"]).rename(work / "withheld")
    partial = report(schedule, jobs, _read_spec)
    if partial["complete"] or partial["arms"][missing["arm"]]["public_reward"] is not None:
        raise ValueError("missing trial did not suppress the public score")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Local checkout of the pinned release")
    args = parser.parse_args()
    with TemporaryDirectory(prefix="lab-tinkerbench-") as directory:
        check(args.source.resolve(), Path(directory))
    print("Synthetic offline check passed. 10 scorers, 20 trials, 2 means, 1 missing-job control.")
