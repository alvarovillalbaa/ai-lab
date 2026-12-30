"""Integration boundaries with authored receipts, no upstream checkout or API needed."""
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from uuid import uuid4

from lab import tinkerbench as tb
from lab.cli import _read_spec, main


STUDY = Path(__file__).resolve().parents[1] / "configs/tinkerbench/study.json"


def store(file, data):
    file.write_text(json.dumps(data), encoding="utf-8")


def graded(jobs, trial, value=0.25):
    job = jobs / trial["job"]
    run = job / "task__synthetic"
    verifier = run / "verifier"
    verifier.mkdir(parents=True)
    agent = dict(name="terminus-2", model_name=trial["model"], kwargs={"reasoning_effort": "max"})
    lock = {
        "agent": agent, "environment": {"type": "docker"}, "verifier": {},
        "task": dict(name=trial["task"], type="local", digest=trial["digest"]),
    }
    store(job / "lock.json", dict(harbor={"version": "0.24.0"}, n_concurrent_trials=1,
                                  retry={"max_retries": 0}, trials=[lock]))
    store(run / "lock.json", lock)
    store(run / "result.json", {
        "id": str(uuid4()), "task_name": "thinkymachines/" + trial["task"],
        "trial_name": run.name, "config": dict(agent=agent, trials_dir=str(job)),
        "exception_info": None, "verifier_result": {"rewards": {"reward": value}},
        "agent_result": {"cost_usd": 2, "ignored": "sensitive-trace"},
    })
    store(verifier / "reward.json", dict(reward=value, raw_score=0.9, usd_per_pass=1.5))
    store(verifier / "score.json", dict(status="scored", S0=value * 100, score=value,
                                        q=0.9, cost_usd=1.5))
    store(verifier / "tb_summary.json", {
        "submitted_checkpoint": "tinker://private/" + trial["job"], "grade_exit_code": 0,
        "metered_as": "student", "agent_ledger": {"spend_usd": 3},
        "verify_ledger": {"spend_usd": 4.5},
    })
    return run


class StudyTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.jobs = self.root / "jobs"
        self.study = _read_spec(STUDY)
        self.tasks = {
            name: dict(digest="sha256:" + sha256(name.encode()).hexdigest(),
                       training_cap=250, grading_caps={"student": 600, "other": 1183.56})
            for name in ["support-policy", *[f"trial-{i}" for i in range(9)]]
        }

    def schedule(self, phase="pilot"):
        with patch.object(tb, "_catalog", return_value=self.tasks):
            return tb.plan(self.study, self.root, phase, self.jobs)

    def test_release_pin_and_task_content(self):
        store(self.root / "dataset.toml", {})
        with self.assertRaisesRegex(ValueError, "dataset.toml"):
            tb.plan(self.study, self.root, "pilot", self.jobs)
        original = tb._task_digest(self.root)
        (self.root / "instruction.md").write_text("changed")
        self.assertNotEqual(tb._task_digest(self.root), original)
        (self.root / "alias").symlink_to(self.root / "instruction.md")
        with self.assertRaisesRegex(ValueError, "symlink"):
            tb._task_digest(self.root)

    def test_schedule_is_deterministic_separate_and_never_dispatches(self):
        pilot, public, confirm = (self.schedule(p) for p in ("pilot", "public", "confirm"))
        self.assertEqual(self.schedule("confirm"), confirm)
        all_jobs = set()
        for plan, expected in ((pilot, 2), (public, 20), (confirm, 60)):
            self.assertFalse(plan["dispatch_authorized"])
            self.assertEqual(len(plan["trials"]), expected)
            for trial in plan["trials"]:
                argv = trial["argv"]
                self.assertEqual(argv[argv.index("--max-retries") + 1], "0")
                self.assertEqual(argv[argv.index("--job-name") + 1], trial["job"])
                self.assertNotIn(trial["job"], all_jobs)
                all_jobs.add(trial["job"])
        self.assertEqual(pilot["budget_usd"]["grading_ceiling"], 2367.12)
        self.assertIsNone(confirm["budget_usd"]["total_reserve"])
        self.assertFalse(self.jobs.exists())

    def test_budget_includes_every_arm_and_separate_reserves(self):
        self.study.update(trainer_reserve_usd_per_trial=10, infrastructure_reserve_usd=1,
                          hard_cap_usd=2888.12)
        budget = self.schedule()["budget_usd"]
        self.assertEqual(budget["total_reserve"], 2888.12)
        self.assertTrue(budget["within_cap"])
        self.study["hard_cap_usd"] -= 0.001
        self.assertFalse(self.schedule()["budget_usd"]["within_cap"])

    def test_reject_ambiguous_study(self):
        for key, value in (("trainer_reserve_usd_per_trial", True), ("seed", 3.5),
                           ("hard_cap_usd", -1), ("source_commit", "main"), ("effort", "low"),
                           ("trainers", {"astra": "a/b", "other": "a/b"}),
                           ("trainers", {"astra": "--bad"}), ("unexpected_secret", "no")):
            with self.subTest(key=key), self.assertRaises((ValueError, TypeError)):
                self.study = {**_read_spec(STUDY), key: value}
                self.schedule()

    def test_confirm_reports_equal_task_means_paired_costs_and_no_secrets(self):
        schedule = self.schedule("confirm")
        for t in schedule["trials"]:
            value = (t["repeat"] - 1) / 4 + (0.25 if t["arm"] == "opus" else 0)
            graded(self.jobs, t, value)
        result = tb.report(schedule, self.jobs, _read_spec)
        self.assertTrue(result["complete"])
        self.assertTrue(result["trial_costs_complete"])
        self.assertEqual(result["arms"]["astra"]["lift_points"], 25)
        self.assertEqual(result["arms"]["opus"]["public_reward"], 0.5)
        self.assertEqual(result["versus_control"]["opus"]["mean_difference_points"], 25)
        self.assertEqual(result["reported_costs"]["grading_usd"]["known_sum"], 60 * 4.5)
        for private in ("sensitive-trace", "tinker://private", str(self.root)):
            self.assertNotIn(private, json.dumps(result))

    def test_pilot_zero_and_unknown_charge_are_distinct(self):
        schedule = self.schedule()
        scored, failed = schedule["trials"]
        graded(self.jobs, scored, 0)
        run = graded(self.jobs, failed, 0)
        store(run / "verifier/score.json", {"status": "failed: private", "S0": 0, "score": 0})
        native = _read_spec(run / "result.json")
        native["agent_result"] = None
        store(run / "result.json", native)
        result = tb.report(schedule, self.jobs, _read_spec)
        self.assertTrue(result["complete"])
        self.assertFalse(result["trial_costs_complete"])
        self.assertEqual(result["reported_costs"]["trainer_usd"]["unknown_trials"], 1)
        self.assertEqual(result["arms"][failed["arm"]]["failed"], 1)
        self.assertEqual(result["arms"][scored["arm"]]["failed"], 0)
        self.assertIsNone(result["arms"][scored["arm"]]["public_reward"])
        self.assertNotIn("private", json.dumps(result))

    def test_missing_and_infrastructure_block_public_scores(self):
        schedule = self.schedule("public")
        runs = [graded(self.jobs, trial) for trial in schedule["trials"]]
        store(runs[0] / "verifier/score.json",
              {"status": "incomplete: regrade the same checkpoint"})
        store(runs[1] / "verifier/score.json", {"status": "no inference cost: unavailable"})
        (runs[2] / "verifier/reward.json").unlink()
        result = tb.report(schedule, self.jobs, _read_spec)
        self.assertFalse(result["complete"])
        self.assertEqual([row["status"] for row in result["trials"][:3]],
                         ["regrade_same_checkpoint", "unscored", "missing"])
        self.assertTrue(all(a["public_reward"] is None for a in result["arms"].values()))
        self.assertEqual(result["versus_control"], {})

    def test_receipt_mismatch_never_counts(self):
        schedule = self.schedule()
        trial = schedule["trials"][0]
        run = graded(self.jobs, trial)
        for file, key, value in (
            ("result.json", "task_name", "wrong"),
            ("result.json", "config", {"trials_dir": "unregistered"}),
            ("lock.json", "task", {"digest": "tampered"}),
            ("verifier/score.json", "score", 0.9),
            ("verifier/reward.json", "reward", True),
            ("verifier/reward.json", "usd_per_pass", -1),
            ("verifier/tb_summary.json", "verify_ledger", {"spend_usd": 601}),
            ("verifier/tb_summary.json", "agent_ledger", {"spend_usd": 251}),
            ("verifier/tb_summary.json", "metered_as", "unknown"),
            ("verifier/tb_summary.json", "details.json", {"infra_incomplete": True}),
            ("verifier/tb_summary.json", "details.json", {"checkpoint": "conflicting"}),
            ("verifier/tb_summary.json", "details.json", {"raw_score": 0.1}),
        ):
            path = run / file
            saved = _read_spec(path)
            store(path, {**saved, key: value})
            with self.subTest(file=file, key=key), self.assertRaises(ValueError):
                tb.report(schedule, self.jobs, _read_spec)
            store(path, saved)
        (run.parent / "another-attempt").mkdir()
        with self.assertRaisesRegex(ValueError, "one Harbor trial"):
            tb.report(schedule, self.jobs, _read_spec)

    def test_changed_protocol_in_both_locks_is_rejected(self):
        schedule = self.schedule()
        run = graded(self.jobs, schedule["trials"][0])
        base = _read_spec(run / "lock.json")
        job = _read_spec(run.parent / "lock.json")
        for section, key, value in ((None, "verifier_timeout_multiplier", 2),
                                    ("agent", "max_timeout_sec", 5),
                                    ("environment", "extra_allowed_hosts", ["example.org"]),
                                    ("verifier", "env", {"EXTRA": "value"})):
            lock = json.loads(json.dumps(base))
            (lock[section] if section else lock)[key] = value
            store(run / "lock.json", lock)
            store(run.parent / "lock.json", {**job, "trials": [lock]})
            with self.subTest(key=key), self.assertRaises(ValueError):
                tb.report(schedule, self.jobs, _read_spec)

    def test_report_flags_overrun_even_if_plan_fits(self):
        self.study.update(infrastructure_reserve_usd=0, trainer_reserve_usd_per_trial=1,
                          hard_cap_usd=2870)
        schedule = self.schedule()
        for trial in schedule["trials"]:
            path = graded(self.jobs, trial) / "result.json"
            store(path, {**_read_spec(path), "agent_result": {"cost_usd": 10000}})
        result = tb.report(schedule, self.jobs, _read_spec)
        self.assertTrue(result["planned_budget_usd"]["within_cap"])
        self.assertTrue(result["known_charges_exceed_cap"])
        self.assertEqual(len(result["trainer_over_reserve"]), 2)

    def test_duplicate_checkpoint_blocks_comparison(self):
        schedule = self.schedule()
        a, b = [graded(self.jobs, t) / "verifier/tb_summary.json" for t in schedule["trials"]]
        store(b, _read_spec(a))
        with self.assertRaisesRegex(ValueError, "duplicate checkpoint"):
            tb.report(schedule, self.jobs, _read_spec)

    def test_cli_partial_returns_nonzero_with_usable_report(self):
        flags = [str(STUDY), "--phase", "pilot", "--source", str(self.root),
                 "--jobs-dir", str(self.jobs)]
        for action, expected in (("plan", 0), ("report", 1)):
            output = StringIO()
            with patch.object(tb, "_catalog", return_value=self.tasks), redirect_stdout(output):
                self.assertEqual(main(["tinkerbench", action, *flags]), expected)
            self.assertEqual(len(json.loads(output.getvalue())["trials"]), 2)
