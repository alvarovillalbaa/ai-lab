# TinkerBench and the order of post-training stages

[Runbook](../../runbooks/tinkerbench.md) · [Research program](program.md) · [Decision record](../../decisions/experiment-decisions.md) · [Human gates](../../HUMAN_GATES.md)

**Study proposal · 30 December 2026.** Which agent builds better
specialists at a fixed budget? Compare agents on public TinkerBench,
then test whether a promising training strategy
transfers to independent workflows. An agent may select a different student
for every task. Its aggregate score cannot establish the capabilities of a
single general-purpose checkpoint.

## Public benchmark

Freeze [Thinking Machines Lab's release](https://github.com/thinking-machines-lab/tinkerbench/tree/ecfd46f751729b53bcdff19cbdfd5e91e2526a2a)
and its [ten task digests](https://github.com/thinking-machines-lab/tinkerbench/blob/ecfd46f751729b53bcdff19cbdfd5e91e2526a2a/dataset.toml).
Label results **TinkerBench public, 10 tasks**. The [original study](https://thinkingmachines.ai/news/tinkerbench/)
covers twenty tasks. Its ten private tasks are unavailable for this comparison.

One arm is a frozen trainer model, reasoning effort, agent version, prompt,
tool configuration and resource policy. Compare two arms by changing only
the trainer where supported. The proposed pair is GPT-6.3 Astra and
Claude Opus 5.6. If the harness changes, attribute the difference
to the complete systems. Keep each task's original student menu,
training inputs, network isolation, time limits, prices and verifier. Record
the selected student, transformations, stages, failed attempts and submitted
checkpoint. A trainer's result answers how well it can build a specialist.
Directly solving a task with that same trainer is a separate control.

| Phase | Work per arm | Training allowance per arm | Exit evidence |
| --- | --- | ---: | --- |
| Offline rehearsal | Replay authored receipts and inject missing or inconsistent evidence | $0 | A second reader reproduces the summary and detects the broken inputs |
| Pilot | One `support-policy` attempt | $250 | Verify isolation, checkpoint submission, grading, timing and cost reconciliation |
| Public comparison | Ten tasks × three fresh independent repeats | $7,500 | Thirty accounted trials, per-task results, uncertainty and failure counts |
| Independent transfer | Rebuild a shortlisted strategy on separately licensed data | Separately costed | Paired controls and a sealed evaluation on new families |

The pilot is a systems check. Exclude it from the comparison, and keep pilot
grades out of trainer prompts. For each task, take the largest verifier
allowance across eligible bases in its pinned `tests/tb_student.json`.
The [pilot override](https://github.com/thinking-machines-lab/tinkerbench/blob/ecfd46f751729b53bcdff19cbdfd5e91e2526a2a/tasks/support-policy/tests/tb_student.json)
is $1,183.56 for grading alone. All ten sum to $6,908.56 per repeat. For
two arms, confirmation therefore has nominal ceilings of $15,000 for
training and $41,451.36 for grading. Reserve trainer API calls, infrastructure
and approved regrades separately. These ceilings are neither expected
spend nor authorization. The verifier's inference price per pass is a
scoring input. Reconcile it against grading charges to avoid double counting.

### Freeze, run and score

1. **Register before execution.** Lab and the evaluation owner record the
   primary contrast, stopping rule, arm identities and matched task/repeat
   schedule. Randomize arm order within each block. Start each trial with
   fresh state and record available seeds. Repeats measure training variance.
2. **Isolate the grader.** Only expose task-authorized inputs inside each
   training sandbox. Keep tests, hidden labels, verifier traces and other
   trials inaccessible. Respect the upstream canary and per-task licences.
   Exclude benchmark material and its derivatives from external corpora,
   retrieval, teacher prompts and the local study. Transfer only the abstract
   recipe. Record prior exposure and invalidate contaminated comparisons.
3. **Preserve the upstream score.** The [verifier](https://github.com/thinking-machines-lab/tinkerbench/blob/ecfd46f751729b53bcdff19cbdfd5e91e2526a2a/tasks/chess-play/tests/tb_score.py)
   measures the additional area a checkpoint covers beyond untrained models
   in quality versus inference cost, normalized by remaining area. Average
   reward (0–1) across all three repeats for each task, then equally across
   ten tasks. Multiply by 100 for Pareto lift points. Show raw quality and
   USD per pass by task. Neither quantity substitutes for the reward.
4. **Account for every trial.** Retain explicit upstream failure zeros and
   distinguish them from scored zeros. Missing grades, unpriced completions,
   duplicate identities, inconsistent receipts and infrastructure failures
   block the final comparison. For incomplete grading, reconcile the original job and
   regrade the same checkpoint when authorized. Preserve both receipts and
   charges. Never fill gaps by choosing the best repeat.
5. **Compare like with like.** A single arm yields a descriptive report.
   For each registered pair, report all ten paired differences and the
   mean difference in lift points. For a descriptive 95% interval, resample
   matched tasks with replacement and paired repeats within tasks using
   10,000 draws and a recorded seed. Show sensitivity to removing each task.
   Ten public tasks offer limited evidence about unseen work. A positive
   lower bound with complete costs and no protocol violations merits a
   transfer test. An inconclusive result retains the incumbent.

## Controlled study of training order

This separate experiment informs [discovery B](program.md#two-parallel-scientific-goals).
Keep discovery A's architecture fixed. Use the [MR02 and MR07–14 controls](../../roadmap/2027/model-research.md).
A change to the student menu, task budget or grading protocol belongs in a
separate analysis. Keep local measurements out of the public score.

1. **Screen on development data.** Register the 62 candidate variants by
   family, stage, prerequisites, admissible signals and resource envelope.
   Include the unchanged base, SFT alone and a token-matched control. Record
   exclusions for unsupported methods. Rank eligible variants on development
   task completion without critical failures, then retention and total cost.
   Document which choice came from the trainer comparison and test a branch
   with that choice removed.
2. **Isolate order.** On an approved 4B student, share the exact SFT parent
   within each of three paired seeds. Compare SFT → DPO → GRPO with
   SFT → GRPO → DPO. Include direct GRPO and each two-stage prefix. Fix
   tokenizer, adapter capacity, tool versions, data groups, verification,
   per-stage token exposure and optimizer reset policy. Regenerate on-policy
   trajectories for each branch. Repeat at equal total cost, including
   discarded rollouts, labels and judge calls. Count shared work once in
   the ledger and show independent reproduction costs for each branch.
3. **Freeze before confirmation.** Group by source, template, revision and
   near duplicate before augmentation. Reserve separate calibration,
   development, sealed confirmation and fresh replication families. Target
   4,000 new in-domain cases, 4,000 unseen domain or tool cases and 4,000
   retention cases for confirmation. Estimate power from development
   variance, including clustering. Adjust sample sizes before opening the
   test for 90% power at the registered alternative. Treat insufficient
   power as exploratory.
4. **Measure transfer.** Run the base, frozen finalist and strongest eligible
   control on identical requests with matched tools and limits. Compare
   approved direct baselines from Sonnet 5.6, Opus 5.6, GPT-6.2 Sol and
   GPT-6.3 Astra under recorded versions and effort. Keep their answers out
   of fitting. Repeat with a permitted 35B-class base and both orderings
   before claiming that order transfers. One branch only establishes its
   change relative to that base. This leaves the from-scratch ladder intact.

For success rates on a 0–1 scale, let `B` be the original base, `P` the
adapted student and `F` a direct frontier comparator. Report the raw scores,
`100 × (P − B)` percentage points, relative gain `100 × (P − B) / B` when
`B > 0`, and gap closed `100 × (P − B) / (F − B)` when `F > B`. Leave
undefined ratios empty. Preserve negative values and values above 100%.
Report p95 latency, cost per successful workflow, safety incidents and
retention by family. Claim superiority only when the simultaneous lower
bound on `P − F` exceeds zero for the named comparison.

**Decision.** Freeze one finalist and comparator for independent review.
Use simultaneous one-sided 95% bounds across endpoints, protected groups
and planned contrasts, preserving paired seeds and family clusters. Apply
MR12's equal-budget gates of at least two percentage points higher unseen
success and a reference NLL ratio at most 0.98. Test label efficiency
separately at no more than 75% of new labels, within one success point
and at no greater total cost. Require protected-family losses of at most
one point against both anchors, including follow-on updates, no new
critical failures and independent replication. These are prospective
research criteria. Public lift alone cannot promote a checkpoint.

## Evidence and recovery

Lab owns the study manifest and [evaluation report](../../../reports/eval_report.md).
Research-controller tracks reservations and attempts, compute-runners owns
execution receipts, model-data and model-distillation document permitted
inputs, and model-posttraining owns the local recipes. Open Evals supplies
independent local verdicts. Model-serving checks reload and rollback.
Keep only reviewed summaries and immutable references in Git.

Before spending, resolve gates 0–4. Record source and environment revisions,
hashes for inputs, checkpoint and verdicts, expected and received trial IDs,
cost coverage and reviewer. Stop on unknown charges, cap exhaustion, lost
isolation, disputed rights, failed recovery or a critical regression. Suspend
affected descendants, preserve evidence and restore the last verified parent.
Reconcile outstanding jobs before retry. A changed protocol starts a new
study. Have a second operator reproduce the decision from the retained
evidence. Gate 5 governs any release.

Thinking Machines Lab, 2026. [TinkerBench: Measuring Agent Performance on
Fine-Tuning Tasks](https://thinkingmachines.ai/news/tinkerbench/).
