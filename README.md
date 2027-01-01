# AI Lab

Last updated: 2026-12-30

An AI research laboratory that assembles independently usable tools into
reproducible experiments. Lab owns integrated configurations, research questions,
compatible combinations and cross-component reports. Reusable product behavior
lives in its component repository.

<!-- project-family:start -->
> **Project family:** [AI Research Lab](https://github.com/alvarovillalbaa#ai-research-lab) · **Area:** Lab overview and integration
<!-- project-family:end -->

**How many tokens would you repeat if a worker stopped now?** Explore the 300M training schedule before you book compute.

[![A checkpoint timeline compares completed updates, saved work and tokens to replay](docs/launch/preview.png)](docs/launch/index.html)

**[Open the offline demo](docs/launch/index.html)** · [Watch the 30-second walkthrough](docs/launch/demo.mp4) · [Five use cases](docs/launch/use-cases.md) · [Contributing](CONTRIBUTING.md) · [MIT](LICENSE)

On GitHub, use **Download raw file** on the demo and open the saved HTML in a browser. No sign-in, API key or server required. Move the interruption point past a checkpoint or switch from smoke to pilot. The calculations use checked-in schedules and assume successful saves. The demo runs no training.

**Install the integration candidate** from the checkout root in a fresh Python 3.11+ virtual environment with Git and network access. The pinned components have a separate installation acceptance process described below.

```sh
python3 -m pip install '.[compute,distillation]'
```

---

This repo is a reproducible LLM training lab blueprint. The goal is not to claim
frontier-scale training on day one. The goal is to build and publish a complete
training factory:

```text
data -> tokenizer -> pretraining -> post-training -> distillation -> evals -> serving -> cost ledger -> public report
```

The [source inventory](SOURCES.md) distinguishes the original plan
from the [component revisions](src/lab/composition.json) in each profile.

## Active research program

[Five from-scratch sizes and two discovery tracks](docs/research/training-factory/program.md) · [Codex goal prompts](https://github.com/alvarovillalbaa/research-controller/blob/main/docs/specs/discovery-goals.md)

The official sequence is **300M → 1B → 3B → 7B → 32B**. The first two
are dense controls. The larger designs test depth routing, expert routing
and their combination. All five start from random initialization. The first
model has 300,459,008 trainable parameters. Architecture and post-training
discovery are independent experiments with held-out replication requirements.

The [source rehearsal](docs/references/program.md) covers the 300M input
schedule, sampler restart and a synthetic post-training decision. The
[adapter check](docs/results/2026/12-30/adapters.md) pairs six offline
LoRA and QLoRA proposals with failure and withdrawal controls. Neither
exercise trains a model or dispatches work.

## Ecosystem

[2027 delivery plan](docs/roadmap/2027/README.md) · [Code inventory and repository decisions](docs/roadmap/2027/architecture.md) · [Migration and rollback](docs/roadmap/2027/migration.md)

Six source repositories were archived on 30 December after both of their
branches were preserved in the destination PRs. This leaves **14 active
repositories**, including Open Evals and Lab. The layout preserves
**18 components in 12 component repositories**. The five package-owner
PRs and [Lab integration](https://github.com/alvarovillalbaa/ai-lab/pull/5)
have merged. The [installation checks](docs/runbooks/installed-package-acceptance.md)
remain open. The [30 December replay](docs/roadmap/2027/delivery.md#cpu-source-replay)
stages 17 Python packages from 11 source repositories. Quantopsy is a
separate CLI. Lab and Open Evals complete the 14-repository set.
These source revisions go beyond the [installation pins](src/lab/composition.json).

| Component | Responsibility | Available source |
| --- | --- | --- |
| [quantopsy](https://github.com/alvarovillalbaa/quantopsy) | GGUF diagnostics, targeted restoration and [frozen behavior comparison](docs/references/quantopsy.md) | Source CLI, pinned independently of the Python extras |
| [experiment-kit](https://github.com/alvarovillalbaa/experiment-kit) | Common experiment records and a separate LLM validation profile | Implemented library and CLI |
| [verification-runtime](https://github.com/alvarovillalbaa/verification-runtime) | Objective verification with candidate/reference identities | Exact match and decimal verification |
| [research-artifacts](https://github.com/alvarovillalbaa/experiment-kit/tree/45dbd18039ded2b0c3b2489858218d70c00c9195/packages/research-artifacts) | Artifact resolution, transfer, cache and byte integrity using existing backends | Artifact resolution and verified bundles |
| [compute-economics](https://github.com/alvarovillalbaa/compute-runners/tree/2b59352579a906416f818234155f0542d4a435a7/packages/compute-economics) | Caller-assumption compute/cost estimates and cost-ledger conventions | Implemented library and CLI |
| [compute-planner](https://github.com/alvarovillalbaa/compute-runners/tree/2b59352579a906416f818234155f0542d4a435a7/packages/compute-planner) | Provider recommendations and job ordering from explicit values | Implemented library and CLI |
| [compute-runners](https://github.com/alvarovillalbaa/compute-runners) | Explicit job execution, lifecycle, cancellation and receipts | Local jobs and attempt receipts |
| [model-data](https://github.com/alvarovillalbaa/model-data) | Dataset curation, splits, manifests, encoding and packing | Group separation and catalog preparation |
| [model-tokenizers](https://github.com/alvarovillalbaa/model-data/tree/7bea491b3c633af7388913fb29f4bfa31640077d/packages/model-tokenizers) | Tokenizer training, inspection, comparisons and artifact policy | UTF-16 reference and vocabulary checks |
| [model-architectures](https://github.com/alvarovillalbaa/model-pretraining/tree/cf815920976dbafc5f169cda880cb984b58badc8/packages/model-architectures) | Model definitions, forward/generation/cache and weight compatibility | Reference model shapes and tiled weights |
| [model-pretraining](https://github.com/alvarovillalbaa/model-pretraining) | Base/continued pretraining, checkpoint resume and portable export | Sampler restart and schedule validation |
| [model-posttraining](https://github.com/alvarovillalbaa/model-posttraining) | SFT, preference and reward-based adaptation of an existing model | Supervised and preference fixtures |
| [model-distillation](https://github.com/alvarovillalbaa/model-distillation) | Teacher eligibility, verification-result binding and preference-data construction | Implemented library and CLI |
| [model-serving](https://github.com/alvarovillalbaa/model-serving) | Model loading and endpoint launch/status/request/stop | Local endpoint and decision controls |
| [inference-benchmarks](https://github.com/alvarovillalbaa/model-serving/tree/cd683119aa5a5bed200480ddd574dd7d0c11ba9f/packages/inference-benchmarks) | Endpoint-independent workloads and performance measurement | Request accounting and timing checks |
| [research-controller](https://github.com/alvarovillalbaa/research-controller) | Bounded model-research sequencing, candidate state and promotion policy | Journal recovery and adapter review |
| [ml-foundations](https://github.com/alvarovillalbaa/ml-foundations) | ML implementations from scratch and reference comparisons | Gradient and regression controls |
| [rl-environments](https://github.com/alvarovillalbaa/rl-environments) | Reusable dynamics, tasks, observations, actions and rewards | Seeded environments and replay checks |

[open-evals](https://github.com/alvarovillalbaa/open-evals) remains the evaluation and system-prompt improvement
platform. Its Python SDK supplies the optional application-evidence connection.

The former model-training repository is now model-pretraining, and the former
model-inference repository is now model-serving. Their repository identities and
Git histories are preserved. Post-training remains separate. Inference measurement shares the serving
repository and retains its own client contract.

## Install a chosen combination

Lab 0.4 keeps the base installation small and exposes independent optional
profiles:

| Installation selector | Adds to experiment-kit in the base install |
| --- | --- |
| `.` | Experiment validation only |
| `.[economics]` | compute-economics |
| `.[planning]` | compute-planner |
| `.[compute]` | compute-economics and compute-planner |
| `.[verification]` | verification-runtime |
| `.[distillation]` | model-distillation and its verification-runtime dependency |
| `.[evals]` | Open Evals Python SDK |

Selectors compose. For the CPU fixture workflow, use compute plus distillation:

```sh
python3 -m pip install '.[compute,distillation]'
llm-lab validate configs/experiments/lab_300m_pretrain_smoke.json
llm-lab validate configs/experiments/cpu_smoke.json --profile record
llm-lab estimate-cost configs/experiments/lab_300m_pretrain_pilot.json
llm-lab route pretrain_smoke
llm-lab verify configs/experiments/verification.json
llm-lab smoke --code-ref "lab@$(git rev-parse HEAD)"
```

The earlier 20M and 124M configuration files are historical validation
fixtures. The from-scratch program starts at 300M.

The program executes on CPU using authored teacher-response fixtures. It
calculates a **hypothetical token-based GPU training estimate** from authored
parameter, token, hardware and price assumptions, then passes that estimate to
a planning job. The result labels the estimate as authored assumptions and
`observed_billing: false`. No GPU training or billed provider execution occurs.

`estimate-cost` delegates to compute-economics; `route` delegates to
compute-planner. The planner has no mandatory economics dependency. Optional
SDK evidence delivery uses the `evals` profile and the
[Open Evals integration guide](docs/references/open-evals-integration.md).

## Versions, review and proof

The [composition manifest](src/lab/composition.json) records exact source
revisions, declared combinations and review state for installation.
Use the [source manifest](docs/roadmap/2027/source-replay.json) for the
offline CPU rehearsal. Successful source checks leave package installation
and model acceptance open.

Historical product-split verification is recorded in the
[expanded installed-package result](docs/results/2026/11-10/product-installed-package.md)
and its [machine-readable receipt](docs/results/2026/11-10/product-installed-package.json).
Read those outcomes and limits for the exact revisions checked. The
[first-stage result](docs/results/2026/11-10/installed-package.md) remains
historical evidence for the earlier packages and combinations.

## Work across repositories

[Architecture](docs/ARCHITECTURE.md) ·
[Canonical ownership](docs/references/component-ownership.md) ·
[Interfaces and handoffs](docs/references/interfaces.md) ·
[Integration backlog](docs/IMPLEMENTATION_BACKLOG.md) ·
[Recovery procedure](docs/runbooks/recovered-laptop.md) ·
[Original inventory](docs/provenance/repository-split-map.json) ·
[Current recovery map](docs/provenance/repository-split-v3-map.json) ·
[Rename/expansion aliases](docs/provenance/expanded-repository-aliases.json)

Components declare their own dependencies and run without Lab or sibling-path
imports. Lab connects pinned packages and explicit artifacts; it does not share
one mutable environment across every product.

Existing [nanochat](https://github.com/alvarovillalbaa/nanochat) and [autoresearch](https://github.com/alvarovillalbaa/autoresearch) retain their fork
identities and can be selected as optional implementations.
[Open Evals](https://github.com/alvarovillalbaa/open-evals/pull/2) is taking
over portable personal task suites from the [archived source](https://github.com/alvarovillalbaa/my-evals). The separate
evaluation-lab research project retains its own contracts and licensing.

The damaged laptop is outside this source baseline.
[Human gates](docs/HUMAN_GATES.md) and
[experiment decisions](docs/decisions/experiment-decisions.md) retain ownership
of budget, data/teacher rights, provider access and scientific release claims.

MIT covers authored Lab code/documentation; third-party inputs retain their
terms. Large datasets and model artifacts stay outside Git with exact references
and content hashes.

The [research sequence](docs/STEP_BY_STEP.md) covers the 300M reference,
resumable pretraining, post-training, verification, serving and release gates.
