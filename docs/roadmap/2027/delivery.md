# What to build first

[Monthly targets and owner PRs](README.md) · [Inventory](architecture.md) · [Migration receipts and recovery](migration.md) · [Research protocols](model-research.md) · [Operations](operations.md)

**Minimum useful release.** One person selects a permitted local model and an authored task set. A second person repeats the run in a clean environment and recovers the same decision, including which examples failed, what was missing, and why the baseline was kept or replaced. Build this before committing to a training calendar. An installed SDK, a successful HTTP response, or a passing example alone cannot satisfy that outcome.

## CPU source replay

**30 December 2026.** The five [package moves](migration.md), [provenance update](https://github.com/alvarovillalbaa/ai-lab/pull/4) and [Lab integration](https://github.com/alvarovillalbaa/ai-lab/pull/5) have merged. The [baseline inventory](architecture.md) describes the earlier state. All 17 Python components have source in 11 repositories, including six under `packages/`. [Quantopsy](../../references/quantopsy.md), [Open Evals](../../references/open-evals-integration.md) and [Lab](../../../README.md) complete the 14 active repositories.

The [source replay](../../../scripts/replay-cpu.py) uses Git and Python 3.11+ with only the standard library. In a trusted Lab checkout, supply a JSON object with every key from the [source manifest](source-replay.json) mapped to the path of a local repository containing the specified commit. The repositories can live anywhere. The script stages Python sources from those commits temporarily and uses this checkout's Lab code. It does not install dependencies or read uncommitted component code.

```sh
python3 -B -I -S scripts/replay-cpu.py "$OWNER_PATHS_JSON"
```

Python 3.12 passed 27 Lab tests and three decimal verification tests. The synthetic input schedule covered 128 batches, with all 64 remaining batches identical after restart. These checks cover selected handoffs. They do not execute every staged package, train weights, or establish model quality. [Adapter withdrawal and early stops](../../results/2026/12-30/adapters.md) have a separate fixture with explicit inputs.

**Next acceptance.** Run the [isolated installation matrix](../../runbooks/installed-package-acceptance.md) against the declared profiles before changing installation pins. Then establish authorized data, memory fit, physical checkpoint recovery, export, independent reload and measured cost for the 300M control. Keep the externally supplied model path open for serving and evaluation while those gates remain unmet.

## First twelve weeks

Each row ends in a reviewable change. Start with one execution thread. When capacity is tight, finish the acceptance test in the current row before starting a new backend. These are scheduling assumptions, not committed delivery dates.

| Week | Owner and change | Proof required before the next dependent change |
| --- | --- | --- |
| 1 | Lab and package owners · Finish the migration checks and record an installation receipt per selector. | One negative for the archived origin, another for a swapped subdirectory. A clean environment imports only its declared packages. |
| 2 | Lab and experiment-kit · Freeze a study and an immutable input list. Include a baseline, a degraded candidate, one interrupted attempt and one missing observation. | Deterministic identity ignores clock differences. Changing any input, label contract or comparison creates a new run. |
| 3 | model-data and verification-runtime · Author a tiny split with duplicates, conflicting permissions, a mismatched reference and explicit abstention. | Exclusions are counted. The held-out family is inaccessible to fitting. Identical IDs with changed bytes are rejected. |
| 4 | model-serving · Agree the request IDs, model generation, clock, time limit and failure classes with the benchmark package. | Reproduce the [five-row example](https://github.com/alvarovillalbaa/model-serving/blob/b9be72bc76aadef746ea9e924608353b3c5a4304/tests/fixtures/scheduled-chat-v1.json) by hand. Rejection, timeout and missing observations stay distinguishable. |
| 5 | experiment-kit · Resolve a permitted local input with the optional artifact reader. | A corrupted byte, insufficient quota, stale cache or unapproved path produces no usable input. Preserve the valid previous artifact. |
| 6 | model-serving · Run the client and a fake streaming server independently. | Match the frozen schedule and expected counts. Show a timeout, malformed output and restart. Keep a second endpoint implementation usable. |
| 7 | Lab and Open Evals · Join expected IDs, observations and independent verdicts. Use an offline transport double. | A 202 with a missing verdict fails completeness. An intentionally wrong answer changes the decision. The model never sees the expected answers. |
| 8 | compute-runners and research-controller · Hand off a fully priced recommendation and an unpriced alternative to a dry-run planner. | A zero ceiling denies a positive estimate. Unknown cost stays unknown. No plan, even a valid one, launches work. |
| 9 | model-data and model-serving · Inspect a frozen external tokenizer and obtain a compatible approved local export. | Check normalization, special IDs, context limit and vocabulary. One altered vocabulary entry blocks load. Absent model access leaves the transport test intact. |
| 10 | compute-runners · Execute a bounded trusted local fixture with cancel, logs and receipts. | Interrupted progress is visible and a retry is a separate attempt. Until durable recovery exists, require explicit reconciliation before resubmitting. |
| 11 | model-serving and Lab · Measure the approved model on loopback or retain a clearly labeled fake-only comparison. | Server, model and tokenizer IDs remain fixed. Separate warm-up, client queue, generation and evaluation. Record exact expected and observed counts. |
| 12 | Lab · Give an independent reviewer the replay bundle. | Regenerate the decision and deliberately corrupt a receipt. Reconstruct the failure without a GPU, network call or access to the original operator's checkout. |

## Second through fourth quarter

| Decision | Required predecessors | Evidence and capacity choice |
| --- | --- | --- |
| Start the 300M smoke | D01–04 in model-data, P01–04 in model-pretraining, F01–05, verified inputs and measured memory fit | Compare the scalar loss fixture and shifted labels before the first full run. Use the same model size for the interrupted control. A fit failure calls for profiling or a shorter sequence under a new recipe. |
| Admit the pilot | P05, C04–06, a working independent loader, approved access and budget | Prove 64+64 equals 128 continuous steps under the registered rule. Reject partial checkpoints. Exercise a crash with a reserved cost. The 2,048-step pilot is a separate decision. |
| Choose the first adaptation | PT01–05, an approved base, independent held-out score and a reproducible residual error | Prefer the smallest intervention that resolves that failure. Fix a prompt or data defect first. Open PT06 only after the distillation owner proves pair eligibility and withdrawal. Open PT07 only after the environment replay passes. |
| Compare quantization | S07–08 or a compatible external model, a supported GGUF triplet, known loader support | Freeze the intervention before the held-out comparison. If the runtime cannot read all three artifacts under matched settings, publish the incompatibility internally and stop the comparison. |
| Fund one research question | Qualified parent, independent control, protected test families, RC06 and time for replication | Choose architecture or update efficiency according to the observed bottleneck. Use an identical control and a single intervention. Defer the second study if running both would eliminate replication. |
| Increase size or close the year | MR13 predecessor gates, workload measurements, restart, export and independent replay | One decision per tier, including a reason to defer. Preserve the highest reproducible model even if no larger tier qualifies. Prioritize a December clean reproduction over a new scale attempt. |

## Shared evidence for the two independent products

**Open Evals.** Keep transport, scoring and promotion in separate records. The existing [SDK connection](../../references/open-evals-integration.md) sends authored evidence. For the first integrated comparison, freeze a batch with four scheduled IDs. Return two successes, one timeout and one pre-dispatch rejection. Supply one correct and one incorrect judgment for the successes. The expected task success is 1/4, the valid-response rate is 2/4, and accuracy on valid responses is 1/2. Keep the two failure records even if no traces reached the service. Removing a judgment makes the decision incomplete. Duplicating one ID cannot repair another. Recompute the same results from exported receipts with delivery disabled. Test an edited prompt against development inputs only.

**Quantopsy.** Start from the [existing behavior boundary](../../references/quantopsy.md). Preserve the earlier [failed recovery study](https://github.com/alvarovillalbaa/quantopsy/blob/123c5afba059366ed67b11adbb1904f672b00432/docs/results/2026/11-08/behavioral-inference-attempt-2.md) as a negative control. Verify source format, explicit tensor selection, unchanged nonselected payloads, loader compatibility and identical prompts before comparing behavior. Measure the unquantized reference, quantized control and restored candidate on the same inputs. Report losses recovered and newly introduced regressions separately, alongside size, peak resident memory and client p95. A smaller numerical error with a failed behavioral criterion retains the control. Model execution and release remain independent decisions.

## Effort and spend

Plan in units of one engineer-week of focused work. The twelve rows above are a first estimate for a single builder, before waiting for access or review. Re-estimate after weeks 2 and 6 using completed acceptance checks. If only half that capacity is available, extend the first milestone to roughly 24 calendar weeks and defer scale and discovery before cutting tests. Reserve a separate reviewer for private labels and independent replication. If none is available, mark results as development-only.

The [smoke](../../../configs/experiments/lab_300m_pretrain_smoke.json) and [pilot](../../../configs/experiments/lab_300m_pretrain_pilot.json) have zero spend ceilings. For planning, one pilot covers 134,217,728 tokens. Screening three mixtures and one additional schedule on the winner consumes at least 536,870,912 tokens if every trial finishes and the original winner can be reused. This excludes seed repeats, failed attempts, evaluation, checkpoint work, storage and transfer. Obtain measured tokens per second on the intended hardware before quoting wall time. Reserve each trial separately. A restored attempt retains earlier charges.

Each review should name the tested revision, environment, task manifest, expected and actual IDs, primary metric, failure count, observed costs and gaps, reviewer, decision, rollback artifact and first unresolved dependency. Record a scoped negative result when a run fails. Do not silently drop it from the next comparison.
