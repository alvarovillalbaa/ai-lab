"""Study-level uncertainty checks using authored rewards."""
import unittest

from lab.tinkerbench_stats import paired_lift


def arm(*values):
    return {f"task-{i}": list(values) for i in range(10)}


class PairedLiftTests(unittest.TestCase):
    def test_constant_paired_effect_keeps_zero_spread(self):
        result = paired_lift(arm(0.25, 0.75, 1), arm(0, 0.50, 0.75), seed=42)
        self.assertEqual(result["mean_difference_points"], -25)
        self.assertEqual(result["descriptive_95_interval_points"], [-25, -25])
        self.assertEqual(result["seed"], 42)
        self.assertEqual(result["draws"], 10_000)

    def test_one_improved_task_and_omission_sensitivity(self):
        control, candidate = arm(0, 0, 0), arm(0, 0, 0)
        candidate["task-2"] = [1, 1, 1]
        result = paired_lift(control, candidate, seed=7)
        self.assertEqual(result["mean_difference_points"], 10)
        self.assertEqual(result["task_difference_points"]["task-2"], 100)
        self.assertEqual(result["leave_one_out_points"]["task-2"], 0)
        self.assertAlmostEqual(result["leave_one_out_points"]["task-1"], 100 / 9)
        self.assertEqual(result["descriptive_95_interval_points"], [0, 30])
        reversed_arm = dict(reversed(control.items()))
        self.assertEqual(paired_lift(reversed_arm, candidate, seed=7), result)

    def test_repeat_variation_survives_equal_task_means(self):
        result = paired_lift(arm(1, 0, 0), arm(0, 0, 1), seed=9)
        self.assertEqual(result["mean_difference_points"], 0)
        low, high = result["descriptive_95_interval_points"]
        self.assertLess(low, 0)
        self.assertGreater(high, 0)

    def test_invalid_pairs_do_not_yield_intervals(self):
        control = arm(0, 0, 0)
        renamed = dict(control)
        renamed["other"] = renamed.pop("task-5")
        for candidate in (renamed, {}, arm(0, 0), arm(0, 0, 0, 0)):
            with self.assertRaises(ValueError):
                paired_lift(control, candidate, seed=1)
        for reward in (True, None, "1", -0.5, 1.1, float("nan"), float("inf")):
            with self.subTest(reward=reward), self.assertRaises(ValueError):
                paired_lift(arm(0, reward, 0), control, seed=1)
        with self.assertRaises(ValueError):
            paired_lift(control, control, seed=False)
