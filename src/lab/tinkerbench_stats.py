"""Descriptive comparisons for complete public TinkerBench confirmations."""
from random import Random
from statistics import fmean, quantiles


def paired_lift(control: dict[str, list[float]], candidate: dict[str, list[float]],
                seed: int) -> dict:
    """Compare candidate minus control in lift points, with repeats aligned by index."""
    if type(seed) is not int:
        raise ValueError("bootstrap seed must be an integer")
    if len(control) != 10 or control.keys() != candidate.keys():
        raise ValueError("expected ten matching public tasks")
    if not all(isinstance(task, str) and task for task in control):
        raise ValueError("expected nonempty task names")

    differences = {}
    for task in sorted(control):
        baseline, trial = control[task], candidate[task]
        for rewards in (baseline, trial):
            if not isinstance(rewards, list) or len(rewards) != 3:
                raise ValueError(f"{task} requires three paired repeats")
            if any(type(x) not in (int, float) or not 0 <= x <= 1 for x in rewards):
                raise ValueError(f"{task} rewards must be numbers in [0, 1]")
        differences[task] = [100 * (y - x) for x, y in zip(baseline, trial, strict=True)]

    means = {task: fmean(row) for task, row in differences.items()}
    blocks = list(differences.values())
    rng = Random(seed)
    # Each sampled task gets a fresh resample of its paired repeat differences.
    draws = [
        fmean(value for row in rng.choices(blocks, k=10) for value in rng.choices(row, k=3))
        for _ in range(10_000)
    ]
    # Forty bins put the first and last cuts at the 2.5th and 97.5th percentiles.
    cuts = quantiles(draws, n=40, method="inclusive")
    return {
        "mean_difference_points": fmean(means.values()),
        "task_difference_points": means,
        "leave_one_out_points": {
            omit: fmean(value for task, value in means.items() if task != omit) for omit in means
        },
        "descriptive_95_interval_points": [cuts[0], cuts[-1]],
        "seed": seed,
        "draws": len(draws),
    }
