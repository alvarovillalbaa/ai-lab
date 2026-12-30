"""Plan the public TinkerBench study and read local Harbor receipts. Never dispatch."""

from decimal import Decimal
from hashlib import sha256
import json
import math
from pathlib import Path
import random
import re
from statistics import fmean
import tomllib
from uuid import UUID

from .tinkerbench_stats import paired_lift


COMMIT = "ecfd46f751729b53bcdff19cbdfd5e91e2526a2a"
DATASET_SHA256 = "120b77ca16bd3c60f6ee2e4d047114df984383a2dab1e40ca2b0e1af1d03bde0"
HARBOR = "0.24.0"
AGENT = "terminus-2"
PHASES = {"pilot": 1, "public": 1, "confirm": 3}


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _number(value, field, maximum=1e12):
    _require(type(value) in (float, int) and 0 <= value <= maximum, f"invalid {field}")
    return value


def _fingerprint(value):
    return sha256(json.dumps(value, sort_keys=True, allow_nan=False).encode()).hexdigest()


def _task_digest(root):
    """Harbor 0.24 Packager file set for this exact release, refusing extra task files."""
    digest = sha256()
    for path in sorted(root.rglob("*"), key=lambda p: p.as_posix()):
        _require(not path.is_symlink(), "symlink in task")
        if not path.is_file():
            continue
        rel = path.relative_to(root).as_posix()
        if rel in {"CREDITS.md", "LICENCES.md", "NOTICE.md", "data.lock"}:
            continue  # Top-level ancillary documents are outside Harbor's package.
        digest.update(f"{rel}\0{sha256(path.read_bytes()).hexdigest()}\n".encode())
    return "sha256:" + digest.hexdigest()


def _catalog(source):
    raw = (source / "dataset.toml").read_bytes()
    _require(sha256(raw).hexdigest() == DATASET_SHA256, "unexpected dataset.toml")
    tasks = {}
    for item in tomllib.loads(raw.decode())["tasks"]:
        slug = item["name"].split("/")[1]
        root = source / "tasks" / slug
        _require(not root.is_symlink() and _task_digest(root) == item["digest"],
                 f"{slug}: task content differs from the pinned release")
        runner = json.loads((root / "environment/tinkerbench-runner/runner.json").read_bytes())
        student = json.loads((root / "tests/tb_student.json").read_bytes())
        limits = student.get("verify_budget_usd_by_base", {})
        tasks[slug] = {
            "digest": item["digest"],
            "training_cap": runner["budget_usd"],
            "grading_caps": {model: limits.get(model, student["verify_budget_usd"])
                             for model in student["menu"]},
        }
    return tasks


def _validate(study):
    _require(set(study) == {"study_id", "source_commit", "harbor_version", "effort", "trainers",
                            "control", "seed", "hard_cap_usd", "trainer_reserve_usd_per_trial",
                            "infrastructure_reserve_usd"}, "unexpected study fields")
    _require(study["source_commit"] == COMMIT and study["harbor_version"] == HARBOR,
             "unsupported study revision")
    _require(type(study["seed"]) is int and study["effort"] == "max", "invalid study settings")
    trainers = study["trainers"]
    _require(isinstance(trainers, dict) and trainers
             and study["control"] in trainers, "expected trainers including control")
    for name in [study["study_id"], *trainers]:
        _require(re.fullmatch(r"[a-z][a-z0-9-]{0,31}", name), "invalid study or trainer ID")
    for model in trainers.values():
        _require(re.fullmatch(r"[a-z][a-z0-9-]*/[a-zA-Z0-9][a-zA-Z0-9._-]*", model),
                 "expected provider/model")
    _require(len(set(trainers.values())) == len(trainers), "duplicate trainer model")
    _number(study["hard_cap_usd"], "hard cap")
    for key in ("trainer_reserve_usd_per_trial", "infrastructure_reserve_usd"):
        if study[key] is not None:
            _number(study[key], key)


def plan(study, source, phase, jobs):
    _validate(study)
    tasks = _catalog(source)
    slugs = ["support-policy"] if phase == "pilot" else sorted(tasks)
    study_hash = _fingerprint({"study": study, "phase": phase})
    rng = random.Random(study["seed"])
    trials = []
    for repeat in range(1, PHASES[phase] + 1):
        for slug in slugs:
            order = sorted(study["trainers"])
            rng.shuffle(order)
            for arm in order:
                model = study["trainers"][arm]
                job = f"tb-{study_hash[:16]}-{slug}-{repeat}-{arm}"
                argv = ["harbor", "run", "-p", str(source.resolve() / "tasks" / slug),
                        "--env", "docker", "-a", AGENT, "-m", model, "--effort", study["effort"],
                        "--n-attempts", "1", "--max-retries", "0", "--n-concurrent", "1",
                        "--jobs-dir", str(jobs.resolve()), "--job-name", job]
                trials.append(dict(task=slug, job=job, arm=arm, model=model, repeat=repeat,
                                   effort=study["effort"], argv=argv, **tasks[slug]))

    training = sum(Decimal(str(t["training_cap"])) for t in trials)
    grading = sum(Decimal(str(max(t["grading_caps"].values()))) for t in trials)
    trainer = study["trainer_reserve_usd_per_trial"]
    infra = study["infrastructure_reserve_usd"]
    total = None
    if trainer is not None and infra is not None:
        total = training + grading + Decimal(str(trainer)) * len(trials) + Decimal(str(infra))
    within_cap = total is not None and total <= Decimal(str(study["hard_cap_usd"]))
    return {
        "study": study, "study_sha256": study_hash, "phase": phase, "trials": trials,
        "public_tasks": len(tasks), "dispatch_authorized": False,
        "budget_usd": {"training_ceiling": float(training), "grading_ceiling": float(grading),
                       "trainer_reserve": None if trainer is None else trainer * len(trials),
                       "infrastructure_reserve": infra,
                       "total_reserve": None if total is None else float(total),
                       "within_cap": within_cap},
    }


def _check_agent(agent, trial):
    _require(agent["name"] == AGENT and agent["model_name"] == trial["model"]
             and not any(v is not None for k, v in agent.items() if k.endswith("timeout_sec"))
             and agent["kwargs"] == {"reasoning_effort": trial["effort"]}
             and not any(agent.get(k) for k in ("extra_allowed_hosts", "skills", "mcp_servers",
                                                 "import_path", "load_trajectory", "env")),
             "trainer or tool mismatch")


def _check_lock(job, lock, trial):
    _require(job["harbor"]["version"] == HARBOR and job["n_concurrent_trials"] == 1
             and job["retry"]["max_retries"] == 0 and job["trials"] == [lock],
             "unexpected Harbor job lock")
    task = lock["task"]
    _require(task["name"] == trial["task"] and task["type"] == "local"
             and task["digest"] == trial["digest"], "unexpected Harbor task lock")
    _check_agent(lock["agent"], trial)
    env, verifier = lock["environment"], lock["verifier"]
    _require(env["type"] == "docker" and not lock.get("install_only")
             and not any(env.get(k) for k in ("extra_allowed_hosts", "mounts", "kwargs", "env",
                                              "import_path", "extra_docker_compose"))
             and not any(verifier.get(k) for k in ("disable", "import_path", "kwargs", "env"))
             and not any(v is not None for k, v in verifier.items() if k.endswith("timeout_sec"))
             and not any(v is not None for k, v in env.items() if k.startswith("override_"))
             and lock.get("timeout_multiplier", 1) == 1
             and all(v is None for k, v in lock.items() if k.endswith("_timeout_multiplier"))
             and not any(lock.get(k) for k in ("extra_instructions", "skills", "user_agent",
                                               "extra_docker_compose", "source_trial")),
             "unexpected Harbor protocol")


def _spend(section):
    if section is None or section.get("spend_usd") is None:
        return None
    return _number(section["spend_usd"], "ledger charge")


def _read_trial(trial, jobs, read):
    job = jobs / trial["job"]
    row = {key: trial[key] for key in ("arm", "task", "repeat", "job")}
    row.update(status="missing", reward=None, training_usd=None, grading_usd=None, trainer_usd=None)
    if not job.exists():
        return row
    _require(not job.is_symlink() and job.is_dir(), "unexpected job path")
    dirs = [p for p in job.iterdir() if p.is_dir() and not p.name.startswith(".")]
    if not dirs:
        return row
    _require(len(dirs) == 1 and not dirs[0].is_symlink(), "expected one Harbor trial")
    folder = dirs[0]
    verifier = folder / "verifier"
    _require(not verifier.is_symlink(), "unexpected verifier path")

    def receipt(path):
        _require(not path.is_symlink(), "unexpected linked receipt")
        return read(path)

    try:
        job_lock = receipt(job / "lock.json")
        lock = receipt(folder / "lock.json")
        _check_lock(job_lock, lock, trial)
        result = receipt(folder / "result.json")
        _require(result["trial_name"] == folder.name
                 and Path(result["config"]["trials_dir"]).name == trial["job"]
                 and result["task_name"] == "thinkymachines/" + trial["task"],
                 "mismatched trial result")
        _check_agent(result["config"]["agent"], trial)
        row["trial_id"] = str(UUID(str(result["id"])))
        row["result_sha256"] = _fingerprint(result)
        row["lock_sha256"] = _fingerprint(lock)
        agent = result.get("agent_result") or {}
        if agent.get("cost_usd") is not None:
            row["trainer_usd"] = _number(agent["cost_usd"], "trainer charge")
        if result.get("exception_info") is not None:
            row["status"] = "exception"
        summary = receipt(verifier / "tb_summary.json")
        row["training_usd"] = _spend(summary.get("agent_ledger"))
        row["grading_usd"] = _spend(summary.get("verify_ledger"))
        student = summary["metered_as"]
        _require(student in trial["grading_caps"], "student outside the task menu")
        row["metered_as"] = student
        if row["training_usd"] is not None:
            _require(row["training_usd"] <= trial["training_cap"], "training cap exceeded")
        if row["grading_usd"] is not None:
            _require(row["grading_usd"] <= trial["grading_caps"][student], "grading cap exceeded")
        if row["status"] == "exception":
            return row
        score = receipt(verifier / "score.json")
        reward = receipt(verifier / "reward.json")
        row["verifier_sha256"] = _fingerprint([summary, score, reward])
    except FileNotFoundError:
        return row

    status = score["status"]
    if status.startswith("incomplete:"):
        row["status"] = "regrade_same_checkpoint"
        return row
    if status.startswith("no "):
        row["status"] = "unscored"
        return row
    failed = status.startswith("failed:")
    _require(status == "scored" or failed, "unknown verifier outcome")
    details = summary.get("details.json")
    if details is not None:
        _require(not details.get("infra_incomplete") and bool(details.get("failure")) == failed,
                 "conflicting verifier status")
        _require(details.get("checkpoint", summary.get("submitted_checkpoint"))
                 == summary.get("submitted_checkpoint"), "conflicting checkpoint references")
    value = _number(reward["reward"], "reward", 1)
    _require(value == _number(score["score"], "score", 1)
             == _number(result["verifier_result"]["rewards"]["reward"], "Harbor reward", 1)
             and math.isclose(value * 100, _number(score["S0"], "lift points", 100),
                              rel_tol=1e-12), "inconsistent Pareto lift")
    if failed:
        _require(value == 0, "failed trial has nonzero reward")
        row.update(status="failed", reward=0)
        return row
    _require(summary["grade_exit_code"] == 0, "unsuccessful grader exit")
    checkpoint = summary["submitted_checkpoint"]
    _require(isinstance(checkpoint, str) and checkpoint.strip(), "missing submitted checkpoint")
    quality = score["q"]
    if details is not None:
        quality_key = "quality" if trial["task"] == "synth-hospital" else "raw_score"
        _require(details.get(quality_key, quality) == quality, "conflicting verifier quality")
    price = _number(score["cost_usd"], "USD per pass")
    _require(type(quality) in (float, int) and math.isfinite(quality)
             and type(reward["raw_score"]) in (float, int) and reward["raw_score"] == quality
             and _number(reward["usd_per_pass"], "USD per pass") == price,
             "inconsistent grader inputs")
    row.update(status="scored", reward=value, raw_score=quality, usd_per_pass=price,
               checkpoint_sha256=sha256(checkpoint.encode()).hexdigest())
    return row


def _cost_review(study, rows):
    """Compare reported charges with reservations without imputing missing amounts."""
    totals = {}
    subtotal = Decimal(0)
    for key in ("training_usd", "grading_usd", "trainer_usd"):
        known = [Decimal(str(row[key])) for row in rows if row[key] is not None]
        subtotal += sum(known)
        totals[key] = {"known_sum": float(sum(known)) if known else None,
                       "unknown_trials": len(rows) - len(known)}
    covered = all(v["unknown_trials"] == 0 for v in totals.values())
    reserve = study["trainer_reserve_usd_per_trial"]
    excess = [row["job"] for row in rows if reserve is not None
              and row["trainer_usd"] is not None and row["trainer_usd"] > reserve]
    return {
        "reported_costs": totals, "trial_costs_complete": covered,
        "trainer_over_reserve": excess,
        "known_charges_exceed_cap": subtotal > Decimal(str(study["hard_cap_usd"])),
        "observed_billing": False,
    }


def report(schedule, jobs, read):
    rows = []
    for trial in schedule["trials"]:
        try:
            rows.append(_read_trial(trial, jobs, read))
        except (ValueError, KeyError, TypeError, AttributeError, OverflowError) as exc:
            # Raw text, checkpoint paths and provider diagnostics stay outside the report.
            reason = str(exc) if type(exc) is ValueError else "invalid receipt"
            raise ValueError(f"{trial['job']}: {reason}") from exc
    for key in ("trial_id", "checkpoint_sha256"):
        ids = [row[key] for row in rows if key in row]
        _require(len(ids) == len(set(ids)), f"duplicate {key}")
    study = schedule["study"]
    complete = all(row["reward"] is not None for row in rows)
    arms, samples = {}, {}
    for arm in study["trainers"]:
        by_task = {}
        selected = [row for row in rows if row["arm"] == arm]
        for row in selected:
            if row["reward"] is not None:
                by_task.setdefault(row["task"], []).append(row["reward"])
        samples[arm] = by_task
        means = {k: fmean(v) for k, v in by_task.items() if len(v) == PHASES[schedule["phase"]]}
        public = fmean(means.values()) if complete and len(means) == 10 else None
        arms[arm] = {
            "task_rewards": means, "public_reward": public,
            "lift_points": None if public is None else public * 100,
            "failed": sum(row["status"] == "failed" for row in selected),
            "unresolved": sum(row["reward"] is None for row in selected),
        }
    comparisons = {}
    control = study["control"]
    if complete and schedule["phase"] == "confirm":
        comparisons = {arm: paired_lift(samples[control], values, study["seed"])
                       for arm, values in samples.items() if arm != control}
    return {
        "study_sha256": schedule["study_sha256"], "study": study, "phase": schedule["phase"],
        "complete": complete, "trials": rows, "arms": arms, "versus_control": comparisons,
        "planned_budget_usd": schedule["budget_usd"], **_cost_review(study, rows),
        "release_authorized": False,
    }


def add_commands(sub):
    parser = sub.add_parser("tinkerbench", help="plan or summarize public Harbor trials offline")
    parser.add_argument("action", choices=("plan", "report"))
    parser.add_argument("study", type=Path)
    parser.add_argument("--source", type=Path, required=True, help="pinned TinkerBench checkout")
    parser.add_argument("--phase", choices=PHASES, required=True)
    parser.add_argument("--jobs-dir", type=Path, required=True)


def run(args, read):
    schedule = plan(read(args.study), args.source, args.phase, args.jobs_dir)
    if args.action == "plan":
        return schedule
    return report(schedule, args.jobs_dir, read)
