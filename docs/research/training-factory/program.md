# AI Lab research program

[Lab home](../../../README.md) · [Master steps](../../STEP_BY_STEP.md) · [Decisions](../../decisions/experiment-decisions.md) · [Backlog](../../IMPLEMENTATION_BACKLOG.md) · [Two Codex /goal prompts](https://github.com/alvarovillalbaa/research-controller/blob/main/docs/specs/discovery-goals.md)

**26 December 2026 · Planning and offline checks.** Five from-scratch sizes, two independent discovery goals, one evidence standard. No training result, breakthrough, provider run or model release has been established. Component repositories own their implementations. This repository owns the integrated roadmap and example recipes.

## The five models

Random initialization is required at every scale. The smallest model has **300,459,008** parameters. Count distinct trainable weights, with tied weights counted once. Shorten runs instead of shrinking the model. The design variants and token budgets are proposals for testing. The nominal tiers and the 300M floor are fixed. Preserved source notes in `docs/specs/` and inherited component blueprints are historical inputs.

| Model | Primary architecture | Approximate active proxy per token | First decision | Illustrative exposure |
|---|---|---:|---|---:|
| lab-300m | Dense | 300M | Does the baseline resume, export and learn from a licensed mix? | 6B tokens |
| lab-1b | Dense with grouped-query attention | 1.00B | Which schedule and attention pattern preserves long-range quality? | 20B |
| lab-3b | Mixture of Depths | 1.79B | Can causal block skipping reduce real work at equal quality? | 60B |
| lab-7b | Mixture of Experts | 2.43B | Can eight experts per layer beat optimized dense controls? | 140B |
| lab-32b | MoE + MoD | 6.40B | Do routing gains survive distribution, communication and serving? | 640B |

[Shape math and controls](https://github.com/alvarovillalbaa/model-pretraining/blob/509f81aab5b99fca03b67abcbb81b1ca76e71962/packages/model-architectures/docs/specs/family.md) · [Training stages and cost policy](https://github.com/alvarovillalbaa/model-pretraining/blob/main/docs/specs/from-scratch.md) · [Weight and KV memory](https://github.com/alvarovillalbaa/model-serving/blob/main/docs/specs/decision-runtime.md)

The proxy assumes top-1 expert routing and 50% token participation on selected depth-routed layers. All weights must reside somewhere. In particular 32B implies about 64 GB of BF16 weights before cache and overhead. Real throughput depends on routing, batching, memory and kernels. The current `estimate-cost` command uses a dense approximation. Use it for the dense pilot only. Never quote a sparse speedup or a budget from these ratios.

## Two parallel scientific goals

| Track | Owner and first question | Proposed success criteria |
|---|---|---|
| A · Discover a model | [model-architectures](https://github.com/alvarovillalbaa/model-pretraining/blob/509f81aab5b99fca03b67abcbb81b1ca76e71962/packages/model-architectures/docs/specs/decision-model.md) asks whether a learned, evidence-selective second read improves multiple typed decisions per input | Simultaneously gain ≥2 points unseen accuracy, reduce p95 by ≥20% and amortized cost per correct decision by ≥20% against the frozen strong control. Require calibration, coverage, full-workflow and safety checks |
| B · Discover a post-training rule | [model-posttraining](https://github.com/alvarovillalbaa/model-posttraining/blob/main/docs/specs/method-discovery.md) tests risk-aware updates and label selection after earlier adaptations | At equal budget, ≥2 points external success and ≥2% lower held-out reference NLL. Separately match reference success within 1 point with ≥25% fewer new labels, no higher total cost and bounded inherited and follow-on regressions |

Both require uncertainty bounds, protected families, explicit comparisons with prior art, mechanism ablations and independent replication. Thresholds are prospective research proposals. A failed hypothesis changes the next experiment. An improvement on one metric or a successful software test does not qualify as discovery.

**Separate causes first.** A changes the model with the established training recipe fixed. B changes the update with the same model, tokenizer and signals. Both can start with the 300M reference. Once independently confirmed, run a 2×2 comparison of baseline model / new model against baseline method / new method, using compatible targets. Estimate the interaction as `Q11 − Q10 − Q01 + Q00` for each common metric and remeasure deployment cost. If the tasks are incompatible, report that rather than pooling unlike outcomes.

The [TinkerBench experiment](tinkerbench.md) informs track B by comparing
trainer agents on a fixed public suite. Test promising recipes separately
on permitted data with the architecture held constant. The [operator
runbook](../../runbooks/tinkerbench.md) starts with a CPU rehearsal.

## Delivery sequence

| Gate | Owner | Evidence needed |
|---|---|---|
| 0 · Ready to implement | Lab and [research-controller](https://github.com/alvarovillalbaa/research-controller/blob/main/docs/specs/discovery-goals.md) | Two independent goals, protocol versions, literature matrix, explicit limits and an attempt record. No training spend implied |
| 1 · Build the reference | [model-architectures](https://github.com/alvarovillalbaa/model-pretraining/tree/509f81aab5b99fca03b67abcbb81b1ca76e71962/packages/model-architectures), [model-tokenizers](https://github.com/alvarovillalbaa/model-data/tree/72d2a94223367156701cfce930c4e94c980938f6/packages/model-tokenizers), [model-data](https://github.com/alvarovillalbaa/model-data) | Shape count, fixed tokenizer, permitted data manifest, causal tests and disjoint family identities |
| 2 · Train the reference | [model-pretraining](https://github.com/alvarovillalbaa/model-pretraining/blob/main/docs/specs/from-scratch.md) | 300M smoke, interruption test, pilot, held-out curves, portable weights and observed cost. Repeat for 1B before cross-scale claims |
| 3 · Establish measurement | [model-serving](https://github.com/alvarovillalbaa/model-serving/blob/main/docs/specs/decision-runtime.md), [inference-benchmarks](https://github.com/alvarovillalbaa/model-serving/blob/b9be72bc76aadef746ea9e924608353b3c5a4304/packages/inference-benchmarks/docs/specs/decision-workload.md) and [open-evals](https://github.com/alvarovillalbaa/open-evals) | Reloaded model, identical requests, independent quality scores, timing and complete cost accounting. Include strong baselines |
| 4 · Iterate on A and B | Component owners above, with [verification-runtime](https://github.com/alvarovillalbaa/verification-runtime) and [model-distillation](https://github.com/alvarovillalbaa/model-distillation) where eligible | One mechanism change per controlled attempt, negative results, comparisons, rollback and restart evidence |
| 5 · Confirm and scale | Independent evaluation owner and Lab | Freeze selected versions before confirmation. Fresh replication, reproducible artifact hashes, full receipts and limitations. Advance 3B → 7B → 32B only with measured resources and predecessor gates |

The five-size training track can advance independently of a successful discovery. Do not make a breakthrough a prerequisite for a baseline, or call a scaled-up baseline a breakthrough. Earlier distillation or adaptation of existing weights remains a separate line of evidence.

## How to start

Run `sh scripts/validate-lab.sh` at repository root for offline configuration, dense cost arithmetic and unit checks. The [smoke config](../../../configs/experiments/lab_300m_pretrain_smoke.json) covers 128 updates. The [pilot](../../../configs/experiments/lab_300m_pretrain_pilot.json) covers 2,048. Manifest paths and GPU rates are illustrative inputs. The example cost estimate is a projection even though the hard spend cap is zero. Neither configuration launches a job. Resolve [human gates](../../HUMAN_GATES.md) before paid execution.

Use the requested **Astra Ultra** profile in two Codex threads with [goal A and goal B](https://github.com/alvarovillalbaa/research-controller/blob/main/docs/specs/discovery-goals.md). Record the actual selected profile and pinned revisions. Codex owns hypothesis search, implementation, falsification and redesign within authorized resources. Persist the [attempt record](https://github.com/alvarovillalbaa/research-controller/blob/fce63225bcd4dcba0c439399035071113c5d32fd/reports/templates/discovery-attempt.md) so subsequent sessions can continue. A blocked goal stays unresolved. Release decisions remain separate.
