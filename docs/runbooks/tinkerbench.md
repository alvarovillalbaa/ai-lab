# Reproduce the public TinkerBench study

[Experimental design](../research/training-factory/tinkerbench.md) · [Study inputs](../../configs/tinkerbench/study.json) · [Thinking Machines Lab release](https://github.com/thinking-machines-lab/tinkerbench/tree/ecfd46f751729b53bcdff19cbdfd5e91e2526a2a)

The Lab CLI creates a schedule and imports results. Harbor owns execution.
The checked-in configuration permits **$0**. Planning, testing and importing
require Python 3.11+ and local files. They use no account, GPU or provider SDK.

## Rehearse locally

Use an external checkout for benchmark material. Fetch once, then disconnect.
Run these commands from the Lab root. A clean checkout matters because even an
extra cache file inside a task changes the input set.

```sh
export PYTHONPATH="$PWD/src"
study=configs/tinkerbench/study.json
source_dir="$HOME/benchmarks/tinkerbench"
jobs="$HOME/benchmarks/receipts"
git clone https://github.com/thinking-machines-lab/tinkerbench.git "$source_dir"
git -C "$source_dir" checkout --detach ecfd46f751729b53bcdff19cbdfd5e91e2526a2a
python3 -B -m unittest discover -s tests -p 'test_tinkerbench*.py'
python3 -B experiments/tinkerbench/check.py "$source_dir"
```

The check verifies the release manifest and all ten Harbor task digests.
It runs each [upstream score calculator](https://github.com/thinking-machines-lab/tinkerbench/blob/ecfd46f751729b53bcdff19cbdfd5e91e2526a2a/tasks/support-policy/tests/tb_score.py)
against two synthetic sets of quality and cost observations in temporary
directories. It verifies both means, withholds one job and checks that the
public result disappears. Only the pinned calculator runs. Neither the
training sandbox nor the hidden task grader runs here. No performance claim
follows from a passing rehearsal.

## Freeze a plan

```sh
mkdir -p outputs
phase=pilot
python3 -B -m lab.cli tinkerbench plan "$study" --phase "$phase" \
  --source "$source_dir" --jobs-dir "$jobs" > "outputs/$phase-plan.json"
```

| Phase | Jobs with both trainers | Training cap | Maximum grading allowance | Report |
| --- | ---: | ---: | ---: | --- |
| `pilot` | 2 | $500 | $2,367.12 | One support workflow per trainer |
| `public` | 20 | $5,000 | $13,817.12 | Optional single pass over all public tasks |
| `confirm` | 60 | $15,000 | $41,451.36 | Three independent repeats and paired analysis |

These are separate designs. The optional pass contributes no confirmation
trials. Caps are upper allowances in the pinned gateway configurations.
Price changes, grader retries, trainer calls and hosting require independent
review. The published $250 training cap is per task attempt. The manifest
uses the maximum verifier allowance among permitted students for each task.
The controller must reconcile actual charges against the live ledger.

Before reserving resources, make a private study copy. Record a unique
`study_id`, one or more distinct provider/model IDs, the control arm, seed,
trainer allowance per trial, infrastructure allowance and approved hard cap.
The two example trainers request max effort through the same Terminus 2
harness. Verify that both provider routes honor the requested model and
effort. Stop on unsupported options or silent fallbacks. Freeze the Lab
revision, Python and provider versions, resolved model snapshots, prompt,
rates, study file and generated plan together. Keep the same seed for
replay. It controls arm order and the bootstrap, not provider randomness.

The study hash includes phase and all input fields. Changed settings create
new job names. Unknown reserves leave the total unknown and `within_cap`
false. A positive budget check only establishes arithmetic feasibility.
`dispatch_authorized` stays false because Lab cannot grant permission.

## Handoff for approved trials

1. Resolve [gates 0–4](../HUMAN_GATES.md) and [record the decisions](../decisions/experiment-decisions.md).
   Include licences, provider access, evaluator isolation, checkpoint limits,
   per-job, soft and hard stops, and the maximum spend before review. Verify
   the Storage Guard preflight before installing or building.
2. On a dedicated x86-64 Linux worker prepare Python 3.12+, Harbor 0.24.0,
   Docker Compose v2 and nftables. Use local Docker. Follow the
   [upstream instructions](https://github.com/thinking-machines-lab/tinkerbench/blob/ecfd46f751729b53bcdff19cbdfd5e91e2526a2a/README.md)
   for the gateway. Supply Tinker and trainer credentials through the worker's
   secret store. Keep them out of the study, command arguments and Git.
3. Review each plan entry's `argv` with the execution owner. The list is the
   exact argument vector for one Harbor job. The owner can append
   `--print-config` for a configuration check. Confirm the working tree is
   unchanged, the output directory is fresh and the runner has reserved
   the full approved amount. Execute one reviewed vector at a time through
   the approved runner with shell expansion disabled. Checkpoint and
   reconcile before advancing. Never rerun an ambiguous job automatically.
4. Save the original job folder, provider receipts and immutable checkpoint
   identity in restricted storage. Capture actual realized agent and student
   choices, timing, lineage, failure cause and invoice outside Git. Verify
   the pilot before opening a fresh confirmation schedule.

## Read and audit results

```sh
python3 -B -m lab.cli tinkerbench report "$study" --phase "$phase" \
  --source "$source_dir" --jobs-dir "$jobs" > "outputs/$phase-report.json"
```

The reader expects the [Harbor job and trial locks](https://github.com/harbor-framework/harbor/blob/v0.24.0/src/harbor/models/job/lock.py),
one trial per job and the [trial result](https://github.com/harbor-framework/harbor/blob/v0.24.0/src/harbor/models/trial/result.py).
For each planned job, retain these files in their native locations.

| Relative to the job | Used for |
| --- | --- |
| `lock.json` | Harbor version, retries, concurrency and resolved trial |
| `<trial>/lock.json` | Local task digest, Docker, trainer and effort |
| `<trial>/result.json` | UUID, job and trial identities, reward, exception and trainer estimate |
| `<trial>/verifier/tb_summary.json` | Student, checkpoint reference and separate training and verification ledgers |
| `<trial>/verifier/score.json` and `reward.json` | Status, lift, raw score and cost per pass |

Exit 0 for a complete receipt set. An incomplete report exits 1 and
identifies unresolved jobs. The CLI withholds all public means until every
scheduled reward is present. Contradictions or malformed inputs exit 1 with
an error instead. Retain the original evidence for review. A regrade needs
its own authorization, unchanged checkpoint and separate accounting.
Regrade forks are excluded from this protocol. Preserve the hold until
independent reconciliation under a newly frozen protocol.

`complete` describes reward coverage. Check `trial_costs_complete` separately.
A missing charge stays unknown. The output shows subtotals by source and
counts missing amounts. Avoid adding `usd_per_pass` to verifier charges.
Report fingerprints identify canonical JSON values and checkpoint reference
strings. They do not authenticate the producer or verify remote weights.
Audit original artifact hashes, protocol compliance and billing externally.
Apply [Gate 5](../HUMAN_GATES.md) before publishing any results.

Stop if `trainer_over_reserve` lists any job or `known_charges_exceed_cap`
is true. A false breach flag only describes known charges. Missing receipts
and infrastructure costs still require reconciliation. The original
`planned_budget_usd` block never certifies actual costs.
