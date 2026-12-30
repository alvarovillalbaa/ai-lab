# 2027 model engineering and research plan

The first deliverable is a reproducible 300M base that survives interruption, exports to a second process and supports a measured adaptation. **Keep the reference usable even if every research hypothesis fails.** The five sizes and both research questions come from the [research program](../../research/training-factory/README.md). Months below are proposed engineering and decision windows. A window can close with a recorded blocker or negative result.

As of 29 December 2026 the two 300M JSON recipes specify example inputs and zero hard spend. The [experiment decisions](../../decisions/experiment-decisions.md) still need actual data, budgets, evaluation choices and release scope. The CPU integration fixture exercises authored records. It provides no trained checkpoint. Apply [human gates](../../HUMAN_GATES.md) before the corresponding action. Model downloads, paid execution, external data processing and publication require separate permission. All new thresholds below are proposals to register before measuring.

## Delivery order

| Window | Work ready to start | Evidence that unlocks the next stage |
| --- | --- | --- |
| January–March | MR01–04. Build the data, numerical and model interfaces. Begin MR07 registry and MR10 controller fixtures in parallel. | Reconstruct the same training batch and weights manifest from a clean environment. Reject contaminated data and incorrect masks. |
| April–June | MR05–06. Prove 300M replay, qualify the base and test portable inference. MR08 can use an independent permitted base. | A second consumer loads the exact export, and the same evaluator can compare base and adapter. |
| July–September | MR09–12. Test controlled adaptation and discovery. Open MR13's 1B review and smaller routing experiments. | Preserve matched controls, candidate identities and actual costs. Qualify 1B independently before cross-scale conclusions. |
| October–December | MR13–14. Review each higher tier, replicate viable claims and prepare a reproducibility package. | Either evidence for the next tier or a documented stop with the last passing revision, unmet condition and cheapest next check. |

Submit each work item as a producer PR with behavior and failure tests, followed by a Lab PR for a pinned, independently consumed example. Record the repository, immutable revision, package path, environment, seed streams, input hashes, test command and outcome. Keep large payloads in approved storage. Store only safe summaries, manifests and immutable references in Git. The proposed colocations below preserve separate imports and install options. Until each move lands, the linked source revisions document the baseline.

## Foundation and first trained base

### MR01 · January · Experiment contracts and numerical reference

Preserve the [common record v1](https://github.com/alvarovillalbaa/experiment-kit/blob/c3b4119d1671e08df7cbcca150879eefb3171b3c/src/experiment_kit/records.py) and [CPU fixture](../../../configs/experiments/cpu_smoke.json). Give Lab a separately versioned study manifest with parent, recipe, component revisions, split identities, code and environment, resource ceilings and evidence owner. Validate the common record with experiment-kit, then verify study-specific requirements in the Lab integration. Bind output references to the generating attempt. Reject an unknown schema, missing rights decision or mutable input before dispatch. Include an intentionally interrupted attempt and a failed attempt with a nonzero cost in the reporting fixture.

Give [ml-foundations](https://github.com/alvarovillalbaa/ml-foundations/blob/53d1eaeb37edc7494da244d0dfd893accbdaee3b/docs/specs/README.md) a concrete consumer. Implement a CPU multinomial logistic regression example with stable log-softmax and an explicit gradient. Compare against a separately implemented reference on the same frozen split, seeds, initialization and optimizer. Require finite values for logits ±1,000, identical argmax under a shared shift and maximum absolute gradient error ≤1e−6 against float64 central differences on moderate logits. Include tied scores and an empty mask. Supply a numerical note, raw comparison and limitations. Reuse its analytic fixtures for classification and loss tests without importing educational code into a trainer.

### MR02 · January–February · Data curation and split protection

[model-data](https://github.com/alvarovillalbaa/model-data/blob/157228bdc6b76a9c62e2096ef44bfba05c8bd689/docs/specs/README.md) consumes MR01 identities. Build local ingestion without tokenizer dependencies. Start with authored English and Spanish prose, a table, code, an exact duplicate, near-duplicate revision, paraphrase, synthetic personal-data marker and unknown-rights record. Track raw and normalized hashes, origin, source revision, permitted uses, language, domain, filtering decisions and reason counts.

1. Normalize under a versioned policy, flag unsafe or sensitive rows, remove boilerplate and exact duplicates. Cluster near duplicates using a documented threshold and record sampled false matches.
2. Form connected groups across source, revision lineage, template and near duplicates **before** splitting or augmentation. Assign groups to training, calibration, development, confirmation and replication. Keep evaluation keys with their custodian. Check overlap against earlier training, retrieval and feedback sets.
3. Build baseline, filtered-quality and reasoning/code mixtures from approved training groups. Emit ordered source manifests, actual sampling fractions, rejection ledger and data card. Rebuilding with shuffled source order must yield identical canonical hashes. Require zero shared groups across splits, all injected leaks detected and every retained row traceable. Quarantine uncertain rights. Invalidate all descendants of a withdrawn or leaked record and resplit under a new ID.

### MR03 · February–March · Tokenizer artifact and packing

Keep [tokenizer operations](https://github.com/alvarovillalbaa/model-tokenizers/blob/7c2de71f03405f63c76e39509038edfebe5b3e28/docs/specs/README.md) independently usable in `model-data/packages/model-tokenizers`. Fit byte-level BPE on MR02 training data only. Compare a second permitted tokenizer on identical prose, Spanish, tables, code, math and long-document slices. Measure bytes per token, unknowns, tail sequence lengths and normalization loss. Persist backend version, vocabulary, merges, reserved IDs, normalization policy and tokenizer card. A tiny serialization fixture can validate the implementation. All five planned shapes require a validated 65,536-entry artifact.

The dataset packer consumes a selected hash. Round-trip canonical text, accented and combining characters, literal control-token strings and whitespace. Reject altered special IDs or a corrupted vocabulary. Use two adjacent documents, one pad and one boundary-straddling assistant response as a hand-scored batch. Verify attention isolation, next-token shift, final EOS, masks, positions and provenance per token. Require zero cross-document targets, no pad loss and **100% of intended supervised targets retained**. Route oversize responses to an explicit rejection or repacking queue. Recreating the shard from its manifest must give identical bytes.

### MR04 · February–March · Dense reference and weight compatibility

Implement the [family contract](https://github.com/alvarovillalbaa/model-architectures/blob/cf29391619576e67ba612c64bc9c93d54021fa1a/docs/specs/family.md) in `model-pretraining/packages/model-architectures`. Start shape tests after MR01. Use MR03 for full construction. Implement seeded initialization, RoPE, RMSNorm, causal grouped-query attention, SwiGLU, tied embeddings, prefill and cached decode. Verify 20 layers, width 1,024, 8 query and 2 KV heads, head width 128, FFN width 2,944 and exactly 300,459,008 distinct trainable parameters.

Exercise suffix substitution, left padding with explicit positions, cache reset, empty inputs and mismatched vocabulary. In deterministic float32 mode compare full-sequence and cached logits with proposed absolute and relative tolerances of 1e−5. Test tied gradients and tensor shape, name and dtype rejection on import. Record the exact precision-specific bounds before any reduced-precision test. Use isolated operators or shape-only checks when memory is limited. Every new base, including a smoke run, must have at least 300,000,000 unique trainable parameters.

### MR05 · April–May · Recovery and portable export

After MR02–04 and a measured memory preflight, implement the [local pretrainer](https://github.com/alvarovillalbaa/model-pretraining/blob/2e9a8f538c35dec8ace74c86b9868066a99dad59/docs/specs/from-scratch.md). Bind an immutable packed sampler to AdamW, clipping, warmup and cosine decay. Write training state atomically with a completion marker. Export portable weights, config and tokenizer references separately. A base export must be loadable without optimizer or trainer dependencies.

Use the [smoke recipe](../../../configs/experiments/lab_300m_pretrain_smoke.json). Run 128 updates × 8,192 non-padding tokens at length 512 for 1,048,576 tokens. Interrupt a paired run after update 64 and restore in a fresh process. Compare sampler cursor and next batch IDs, RNG streams, optimizer moments, accumulation, scaler, schedule, losses, weights and fixed-prompt logits through update 128. Require exact replay for deterministic execution. Document bounds for any nondeterministic backend before use. Corrupt the latest checkpoint and verify fallback to the last complete one. Reject a changed tokenizer, shard order or optimizer contract on resume.

Pass only with finite metrics, mean loss over the final 16 updates below the first 16, successful independent reload and matched greedy outputs on fixed prompts. Save performance, peak memory, checkpoint duration, failures and measured cost coverage. A successful smoke establishes recoverability. Capability still needs MR06.

### MR06 · June onward · Base selection and continuation

Prepare the mixtures and cost comparison in May. Use the [pilot recipe](../../../configs/experiments/lab_300m_pretrain_pilot.json) after MR05. One complete pilot is 2,048 updates × 65,536 tokens at length 2,048, or 134,217,728 tokens. Evaluate every 128 and checkpoint every 256 updates. Screen the three MR02 mixtures at matched exposure. On the winning mixture compare cosine with a warmup-stable-decay schedule. Restrict changes to one factor per comparison. Use the same tokenizer and validation population. Count every branch separately in the resource plan.

Select on development NLL by domain, bits per byte, calibration, long-range evidence recall, safety checks and throughput. Reserve at least three paired seeds for finalists if authorized. Freeze an untouched base, data and model cards, cost ledger and reload report. Require finite decreasing held-out loss against initialization, usable performance above the prespecified trivial control on the tasks chosen for adaptation, no critical regression and a complete receipt before treating a base as qualified. If underpowered, retain the engineering result. For continued pretraining, fork that exact checkpoint with a new mixture, replay fraction and token cap. Compare retention and domain gains with an equal-token continuation on the original mix. Keep the parent available for rollback.

## Adaptation and controlled research

### MR07 · March–May · Verified demonstrations and preference data

The [existing pair builder](https://github.com/alvarovillalbaa/model-distillation/blob/64fbe29c8b9c7f09eaf7f0a0f86057d6b3944be6/src/model_distillation/distillation.py) checks caller eligibility and binds the accepted result to task, candidate and reference. Add a registry and admission step in model-distillation after MR02. Resolve teacher revision, allowed use, review evidence, input lineage, generation settings, cost, verifier version and both response hashes. Keep unapproved derivatives quarantined even when correct.

Use authored responses first. Require zero admitted examples across fixtures with switched references, stale verdicts, a withdrawn teacher, identical options, tied judgments and a second valid answer incorrectly marked rejected. Include a positive eligible pair. Separate the reason for preferring one response from objective correctness. Use verification-runtime for objective checks and independent scoring for quality. Export accepted examples, pairs, rejected reasons and a reversible source-to-descendant index. For authorized generation compare one versus multiple teachers and uniform versus uncertainty sampling under equal budgets. Report valid unique labels per reviewer hour and downstream success.

### MR08 · May–July · SFT, adapter export and preferences

[model-posttraining](https://github.com/alvarovillalbaa/model-posttraining/blob/c28497b3446e6f0d98186a0837c91d31402abda0/docs/specs/README.md) takes a permitted external base or MR06 export plus MR03 masks and admitted signals. Start with a local supervised fine-tuning (SFT) adapter using a fixed chat template. Test tool calls, refusals, empty assistant turns and multi-turn masking. Verify zero loss contribution from system, user and pad targets. Reject all-masked batches. Check frozen base hashes, interrupted replay, reload with the exact base and rejection with another base. Compare no update, SFT and SFT with replay. Evaluate adapter rank and quantized LoRA separately at matched data and capacity. Add a managed adapter only after a round trip preserves tokenizer, format, lineage and required optimizer semantics.

Then use MR07 pairs for direct preference optimization (DPO). Hand-check chosen and rejected log probabilities, reference freeze, pair reversal and initial loss of log(2) when candidate equals reference. Track absolute chosen likelihood alongside margins. Compare SFT-only, SFT plus DPO and a noise-aware control. A reduction in training loss alone cannot promote a candidate. Restore the parent if external task, retention, privacy or safety gates fail.

### MR09 · July–August · Reproducible reward-based training

Give [rl-environments](https://github.com/alvarovillalbaa/rl-environments/blob/82e904665f04f378cae9c0dc51b9419e12c33e3c/docs/specs/README.md) a first consumer in MR08. Define a seeded two-step evidence task. The observation contains a question and visible span IDs. The policy can select one span and return a typed answer or indicate insufficient evidence. Award one only for a valid supported decision, otherwise zero. Log truncation separately from task termination. Keep answer keys outside the observation and version transitions, invalid-action handling and horizon.

Replay 100 authored episodes twice with identical trajectories and scores. Test unsupported spans, duplicate actions, invalid formats, timeouts and unanswerable inputs. Require no reward for fabricated evidence. In model-posttraining implement a local grouped-rollout control with policy version, action masks, old log probabilities, KL diagnostics, reward source and rollout seeds. Test zero-variance groups without division by zero, stale rollouts and restart. Compare SFT plus verifiable RL to MR08 at equal cost. Stop on reward hacking, external score deterioration or a critical incident. Keep external validation inaccessible to the reward function.

### MR10 · March–June · Bounded experiment controller

Use the [controller protocol](https://github.com/alvarovillalbaa/research-controller/blob/d0b038acf6be6eff26b5d0aa273b7e4ac8bf1735/docs/specs/discovery-goals.md) with MR01. Implement a local run index, explicit stage adapters, idempotent attempt keys, reservations for elapsed time, cost, labels, tokens, attempts and GPU-hours, checkpoint recovery and cancellation. Simulate crashes before and after submission. A remote outcome marked unknown must reconcile by the original job ID before any new submission. Prove one dispatch across repeated restarts. A changed scorer, contaminated split, missing cost, exhausted budget or incomplete coverage must block promotion.

Run two independent research threads. Verify the requested Astra Ultra profile in the client and record the actual selection before starting dependent work. Each attempt records closest prior implementation, mathematical difference, cheapest falsifier, prediction, control, result, failed condition and next experiment. Freeze the evaluation owner and reserve independent families before search. Candidate writers see training and development data only. Route promotion proposals to independent review. Never deploy from the controller.

### MR11 · July–November · Discovery A, selective evidence rereading

After MR06, MR10 and a working independent measurement client, freeze the training method. Follow [model discovery](https://github.com/alvarovillalbaa/model-architectures/blob/cf29391619576e67ba612c64bc9c93d54021fa1a/docs/specs/decision-model.md) and its [workload protocol](https://github.com/alvarovillalbaa/inference-benchmarks/blob/41fa1638a5cae18e0169858c43fe678205a134dd/docs/specs/decision-workload.md).

1. Build 50 development states per family across revision comparison, entailment, tool routing and ordinal decisions, with at least two source templates each. Test permutations, distractors, additional questions, conflicting evidence, number and negation changes. Compare rules, constrained generation, calibrated logits, cross-encoder, shared-state baseline and cascade. Select the strongest eligible control on development.
2. Fit a gain predictor from out-of-fold training examples using signed loss improvement from revisiting selected spans. Compare no reread, all, random matched work, uncertainty and learned thresholds. Measure selection overhead and harmful rereads. If even oracle selection offers little benefit, retire this mechanism and test the protocol's paired evidence summaries.
3. Measure identical visible content near 2,048 tokens with eight questions and four options. Use 60% of the control's sustainable arrival rate, at most 16 in flight, 100 warm-ups, ≥1,000 scheduled requests per measured block, ≥3 paired blocks and ≥3 seeds. Preserve failures in the denominator and assign at least the timeout to failed requests. Include preprocessing, retries, fallback, review, search and fixed costs.

Require simultaneous one-sided 95% bounds for ≥2 percentage points of macro success gain and ratios ≤0.80 for both end-to-end p95 and amortized cost per correct decision. Require no new critical failures, no family loss above two points, no loss in workflow success or coverage at fixed error, and Brier score degradation ≤0.005. Compare total costs at a prespecified lifetime volume and report sensitivity at 10k, 1M and 100M requests. Any missing primary measurement blocks a joint claim.

### MR12 · August–November · Discovery B, update and label efficiency

Freeze architecture, tokenizer, template, adapter capacity and signal access. Use MR06–10 and the [method protocol](https://github.com/alvarovillalbaa/model-posttraining/blob/c28497b3446e6f0d98186a0837c91d31402abda0/docs/specs/method-discovery.md). Compare an earlier trusted anchor with immediate parents after SFT, 0/10/20% preference flips, narrow adaptation and a benign verbosity-biased reward. Verify measurable damage before measuring recovery. Withhold a new history for confirmation.

Test per-family loss ceilings against single-anchor, static-penalty, replay and strongest compatible prior methods. Checkpoint multiplier state. Stop persistent infeasibility under a frozen patience rule. Separately test acquisition by reversible simulated updates for both possible labels, charging both simulations and reserving 10% uniform exploration. Verify optimizer, sampler and RNG restoration. Compare random, diversity, uncertainty and expected error reduction. Measure 64, 128, 256, 512 and 1,024 new labels from one pool with separate 75% budget points. Count rejected labels, calibration, review time and compute.

Require simultaneous one-sided 95% bounds for ≥2 percentage points of unseen success gain and held-out reference NLL ratio ≤0.98 at matched budget. With ≤75% of new labels, require success within one point and no higher total cost. On protected groups require lower bounds ≥−1 point against both eligible anchors, including matched follow-on updates. Compare subsequent changes after equal SFT, DPO and RL budgets on independent branches. Require measurable recovery where damaged, no new critical failure and a mechanism that survives equivalence checks. Retain the incumbent when evidence is inconclusive.

## Scaling and closeout

### MR13 · July–December · One decision per model size

Use the [family counts](https://github.com/alvarovillalbaa/model-architectures/blob/cf29391619576e67ba612c64bc9c93d54021fa1a/docs/specs/family.md) and repeat MR05–06 engineering gates for each new tier. Start every tier from fresh random weights. Full exposures below are cost scenarios only. Each row needs its own resource allocation. A blocked predecessor defers every dependent run. Shape calculations, test design and profiling smaller approved variants can continue.

| Earliest review | Tier and unique parameters | Illustrative exposure | Additional decision evidence |
| --- | --- | ---: | --- |
| June | Dense 300M · 300,459,008 | 6B tokens | MR05 replay, MR06 recipe comparison, independent reload and a sustained held-out curve before extension. |
| July–August | Dense 1B · 1,004,619,776 | 20B | At context 4,096 compare full attention and a frozen local/global schedule. Preserve the full-attention reference. Measure long-range recall, domain loss, peak memory and throughput. |
| September | Depth-routed 3B · 2,976,107,520 | 60B | Compare dense, fixed skips and token-local gates on layers 3–26. Require identical routes on shared prefixes under suffix changes, cache parity, valid positions and actual executed work per layer. |
| October–November | Eight-expert 7B · 6,989,189,120 | 140B | Compare dense, top-1 and top-2 at matched tokens and separately matched compute. Record utilization, overflow, padding, communication time, memory and batch-one latency. Require zero silent token drops and successful multi-rank restore. |
| December | Combined 32B · 32,002,418,688 | 640B | First run dense, depth-only, expert-only and combined variants at 300M or 1B. Require benefit beyond either alone, verified sharding and restart, feasible interconnect and serving memory. Depth routing covers layers 11–52. Leave unmeasured comparisons open. |

Use an approved warm trial to estimate aggregate tokens/second, separately timed evaluation and checkpoint overhead, interruptions and peak memory. Count every resident expert, optimizer shard, activation, temporary buffer and cache. Require a fitting memory plan, independently loadable export, observed cost coverage and headroom against the cap before expanding. Stop a routed variant if no measured saving survives the registered quality floor. Keep the dense control and record a revised proposal. Neither discovery is a prerequisite for the baseline ladder.

### MR14 · November–December · Independent confirmation and handoff

For each viable track, use development variance to simulate power before opening sealed data. Target 90% power at a registered alternative beyond the gate. Freeze one finalist, one comparator, at least three paired seeds, thresholds, resampling units and a multiplicity budget across endpoints, protected groups and repeated attempts. Preserve paired families, nested questions and timed blocks. Treat underpowered results as exploratory. An independent evaluator returns aggregate outcomes. Retire spent cohorts. Replicate on fresh families in a clean environment and repeat at 1B before claiming transfer.

If both tracks independently pass and their tasks match, run baseline versus candidate architecture crossed with baseline versus candidate method. Estimate the interaction `Q11 − Q10 − Q01 + Q00` and remeasure deployment cost. Preserve all four outcomes and uncertainty. If only one track passes, report it separately.

Deliver a reproducibility index per completed or blocked tier with exact component revisions, recipe and split hashes, data and model cards, replay and export logs, calibration and safety results, serving measurements, cost reconciliation, negative results, limitations, last valid checkpoint and restart instructions. Verify that a second operator can resolve the permitted artifacts and reconstruct the decision. Publish only items cleared by the release owner. Leave unsupported hypotheses open with their cheapest next falsifier.
