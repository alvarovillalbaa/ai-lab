# AI Lab · 2027 delivery plan

**First working outcome.** A second person can start from approved local inputs, execute an experiment, stop and resume it, load the exported model outside the trainer, measure it with an independent client, score it and reproduce the report. The initial integrated target is the 300M dense control. An externally supplied model can qualify the evaluation, serving and adaptation path earlier.

[Baseline and repository decisions](architecture.md) · [Migration and rollback](migration.md) · [Model work packages MR01–14](model-research.md) · [Evidence and operations](operations.md) · [Current pins](../../../src/lab/composition.json)

[Start here for the verified CPU source replay, dependency order and open acceptance checks](delivery.md). The component plans sequence the work inside each repository. The table below describes the first integration attempt in each month. A target moves when one of its input contracts is late.

## Delivery strategy

Use two paths with common evidence. The first path qualifies an existing model against a fixed workload while model training is under development. The second builds the five-size program from random weights. Keep architecture discovery and post-training discovery as independent studies with separate controls. Each quarter ends with a review of artifacts and failures. Dates indicate earliest useful windows. A target that misses its gate stays open.

| Path | Sequence | First independent proof |
| --- | --- | --- |
| External model | Approved artifact → loader → loopback endpoint → external workload → objective checks → frozen evaluation → optional adaptation | An unchanged reference and a deliberately broken candidate produce different, reproducible decisions. A failed reload leaves the reference available. |
| From scratch | Authorized corpus → frozen tokenizer → packed shards → full-size reference → interrupted training → portable export → same evaluation | Compare 128 continuous updates with 64 plus 64 recovered. Reload the export outside the trainer. |
| Discovery | Register hypothesis and strong control → bounded development search → ablations → sealed comparison → independent replication | Retain a negative finding. Only a replicated improvement meeting every registered condition can support a claim. |

## Monthly integration backlog

The integration owner is Lab. Producer owners and component-specific exit tests are linked below. Work with one primary vertical slice at a time. If capacity is limited, complete the left column before pursuing the conditional research work.

| Month | Integration change and required dependencies | Exit evidence and fallback |
| --- | --- | --- |
| **Jan** | Land or revise the five owner PRs. Verify independent packages, exact pins, storage preflight and historical recovery. Freeze a study manifest, rights inventory and authored failure fixtures. | Fresh install matrix after preflight, compatibility report and rejection of an unknown component or unauthorized input. Until installation is tested, retain candidate status. |
| **Feb** | Join the local resolver, data split manifest, authored tokenizer fixture, benchmark client and fake endpoint. Replace the fixture with the D03 inspector in March. Run each as a separate consumer. | Reject a corrupt shard, cross-split duplicate, mismatched vocabulary and timed-out response. Emit counts for all attempted requests. Keep the fixture path if no model is approved. |
| **Mar** | Integrate a bounded local runner and first controller plan. Connect an approved external model if available, otherwise test transports only. Freeze the first objective scorer and a held-out family owner. | Cold start, cancel, restart and reproduce an evaluation. Demonstrate loader failure without promoting the candidate. Verify dense parameter totals independently. |
| **Apr** | Exercise the 300M smoke after fit and rights checks. Connect supervised masking, optimizer state and byte receipts. Prepare the interruption fixture for May. Replay the external path with the same scoring contract. | Capture the uninterrupted control and register replay tolerances. Include rejected inputs, resource observations, gaps and recovery time. Block the pilot on any silent label loss or state reset. |
| **May** | Compare uninterrupted and 64+64 runs. Transfer an external or provisional model-only export to independent inference. Bind verified demonstrations to teacher and source rights. Test a dry-run adaptation against an external base. | Match reference tokenization and logits, trace an accepted and a denied pair to their parents, and verify endpoint cleanup. Fix contract errors before tuning. |
| **Jun** | Gate the 2,048-update pilot on replay and resource approval, verify its P06 export with an independent loader, issue a first integrated report and demonstrate stop/restart under an explicit budget. Review standalone component utility. | Record measured throughput, memory, sample order and full costs or gaps. Keep separate results for software validation, diagnostic quality and scientific inference. If blocked, ship the replayable offline package only. |
| **Jul** | Load the verified P06 export through S07. Compare prompting, retrieval or format fixes with the simplest supervised adapter where applicable. Open the 1B feasibility review after the 300M control. | Same test inputs and scorer, cost per accepted result, retention slices, artifact lineage and ablation. Keep the incumbent on ambiguous gains. |
| **Aug** | Qualify the 1B dense comparison if funded. Run at most one preference or verifiable-reward experiment per identified residual problem. Test controller cancellation and recovery. | Matched exposure and compute accounting, independent verifier tests, rollback to the base and a rejected run with a preserved receipt. |
| **Sep** | Run depth-routing feasibility at the last qualified scale before the 3B review. Compare unmodified and quantized exports under identical load. | Actual avoided work, throughput, memory, cold/warm timing and slice quality. Defer scaling when apparent savings shift cost elsewhere. |
| **Oct** | Gate expert routing and the 7B review on predecessor evidence. Rehearse multi-worker loss, checkpoint resharding, deployment rollback and cost reconciliation. | Router balance, transfer volumes, dropped tokens and p95 under matched load. Without infrastructure, deliver a feasibility record with explicit unknowns. |
| **Nov** | Review combined 32B resource requirements only after isolated routing studies and the predecessor ladder. Freeze independent replication candidates for tracks A and B. | Signed-off resource and data envelope, restart proof and independent confirmation plan. If a method fails, publish its limitations internally and preserve the baseline. |
| **Dec** | Rebuild the last qualified release from clean inputs. Replicate viable results, inspect failed attempts and transfer ownership. | Compatibility matrix, reproducibility bundle, limitations, model and data cards, cost ledger and release or deferral decision for each tier. No automatic publication. |

## Implementation owners

| Code and plan | Deliverable | Consumer dependency |
| --- | --- | --- |
| [experiment-kit · EK01–07](https://github.com/alvarovillalbaa/experiment-kit/blob/f76837dcff6d320520f5bb91b55a1cc1a8db3a5a/docs/roadmap/2027.md) | Validate records and resolve immutable inputs separately | Data and model consumers must reject damaged bytes. |
| [model-data · D01–08](https://github.com/alvarovillalbaa/model-data/blob/72d2a94223367156701cfce930c4e94c980938f6/docs/roadmap/2027.md) | Build rights-aware split manifests, tokenizer artifacts and safe packed batches | Pretraining and adaptation need complete labels and frozen family assignments. |
| [model-pretraining · P01–10](https://github.com/alvarovillalbaa/model-pretraining/blob/509f81aab5b99fca03b67abcbb81b1ca76e71962/docs/roadmap/2027.md) | Implement model definitions, optimizer, restart and export | Independent loader must accept the exact artifact without training state. |
| [compute-runners · C01–12](https://github.com/alvarovillalbaa/compute-runners/blob/5de0a4ae8c4e9f0fa652dcab14a692eaf5e10fc3/docs/roadmap/2027.md) | Estimate, rank, execute and reconcile attempts | Controller must distinguish a recommendation from an approved dispatch. |
| [model-serving · S01–12](https://github.com/alvarovillalbaa/model-serving/blob/b9be72bc76aadef746ea9e924608353b3c5a4304/docs/roadmap/2027.md) | Load, serve, measure and roll back | A standalone benchmark client must also work on external endpoints. |
| [Training and discovery · MR01–14](model-research.md) | Educational references, distillation, architecture, trainer, post-training, environments, controller and both discovery tracks | Fit each experiment to its own eligible inputs and independent evaluator. |
| [Integration · I01–08](operations.md) | Compatibility, controller, evaluation, monitoring, quantization and release | Every green result must be attributable to immutable, replayable evidence. |

## Additional component plans

The following PRs set acceptance criteria. They do not replace the software versions selected by the [composition manifest](../../../src/lab/composition.json). Integrate a working implementation in a subsequent change only after its contract passes.

| Plan and review | First dependent result | Required negative control |
| --- | --- | --- |
| [ml-foundations · F01–07](https://github.com/alvarovillalbaa/ml-foundations/blob/2eec9c657cd45d378c7a230787450d1c196dd51a/docs/roadmap/2027.md) · [#2](https://github.com/alvarovillalbaa/ml-foundations/pull/2) | MR01 and MR04 use a worked loss and all nine gradient coordinates. | An incorrectly included masked row must invalidate the result. |
| [verification-runtime · V01–12](https://github.com/alvarovillalbaa/verification-runtime/blob/6a2b4da9116d53d2adf3a76cdfa12b41ee744a01/docs/roadmap/2027.md) · [#2](https://github.com/alvarovillalbaa/verification-runtime/pull/2) | I04 and MR07 bind two judgments to the exact task and candidates. | Reject repeated keys and a verdict from another task revision. |
| [model-distillation · D01–12](https://github.com/alvarovillalbaa/model-distillation/blob/d93a3abb8da886a0e1e13df3132171675bcb5947/docs/roadmap/2027.md) · [#3](https://github.com/alvarovillalbaa/model-distillation/pull/3) | MR07 exports admitted, rejected and revoked examples to PT06. | Deny identical options, switched evidence and withdrawn rights. |
| [model-posttraining · PT01–10](https://github.com/alvarovillalbaa/model-posttraining/blob/56e0910b6e6e74826f6caa9bdb3e42c2a834c688/docs/roadmap/2027.md) · [#2](https://github.com/alvarovillalbaa/model-posttraining/pull/2) | MR08–09 adapt an independently supplied model and reload the adapter. | Reject a wrong base, missing labels and an incomplete rollout. |
| [rl-environments · E01–12](https://github.com/alvarovillalbaa/rl-environments/blob/1bd62fe33dc8c63212a69651ce66712397a47eb4/docs/roadmap/2027.md) · [#2](https://github.com/alvarovillalbaa/rl-environments/pull/2) | MR09 consumes a seeded two-step task and a 100-episode replay. | A fabricated citation cannot earn a positive reward. |
| [research-controller · RC01–12](https://github.com/alvarovillalbaa/research-controller/blob/6f52f7fa455cb9e35f27515db3710bca56a5a7f9/docs/roadmap/2027.md) · [#2](https://github.com/alvarovillalbaa/research-controller/pull/2) | MR10–12 preserve a local attempt across uncertain submission and restart. | Simultaneous recovery must not submit or reserve twice. |

Open Evals and Quantopsy retain independent product roadmaps. Their Lab deliverables are the [evaluation and restoration checks](delivery.md) and [operating procedures](operations.md). Keep a failed inference study visible when evaluating a new candidate.

## Decisions that affect capacity

- Start with CPU checks and authored fixtures. Require explicit budget, rights, model access and target hardware before real jobs. The example recipes have a zero spend cap. No token budget, theoretical FLOP figure or planned month authorizes spend.
- Operate one paid comparison at a time until reservation, cancellation and reconciliation are proven. If a second person is unavailable for independent evaluation, report development results only. Keep replication and public claims pending.
- Prioritize correct labels and recoverable execution above model size. Defer specific provider adapters, complex training algorithms and the next size whenever a simpler baseline answers the question. Maintain a written reason, reopen condition and next measurement for each deferral.
- The [human gates](../../HUMAN_GATES.md), [experiment decisions](../../decisions/experiment-decisions.md) and [existing backlog](../../RESEARCH_BACKLOG.md) remain applicable. Change a producer first, prove the contract, then change Lab's pins. Use versioned evidence instead of a moving default branch.
