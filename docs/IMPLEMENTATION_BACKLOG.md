# Integration backlog

Last updated: 2026-12-29

Lab owns ecosystem integration, experiments and shared reports. Product engines
and their bounded implementation backlogs belong to the
[canonical component owners](references/component-ownership.md).

## 2027 execution order

Follow the [monthly plan](roadmap/2027/README.md), [engineering work packages](roadmap/2027/model-research.md)
and [cutover checklist](roadmap/2027/migration.md). Complete the producer reviews
and isolated consumer checks before treating any candidate as a release.

## Current boundary expansion

The [manifest](../src/lab/composition.json) covers eighteen components and Open
Evals. AI Lab coordinates them. Five components ship installable libraries,
one ships a source CLI and twelve remain planned at the selected revisions.

- [Quantopsy](references/quantopsy.md) compares frozen GGUF runs. Keep its CLI
  separate from install profiles and retain failed verdicts in study reports.
- Economics owns workload estimates; planning owns routing/job order; runners own execution.
- Objective verification is owned by verification-runtime; distillation keeps eligibility and pair policy.
- Reusable model definitions belong to model-architectures; optimization stays with trainers.
- Generic artifact materialization/integrity belongs to research-artifacts, using existing backends.
- Dataset preparation consumes explicit tokenizer artifacts from model-tokenizers.
- Model-pretraining and model-posttraining exchange portable model artifacts.
- Model-serving and inference-benchmarks exchange endpoint/measurement bindings.
- Research-controller owns reusable bounded model-research orchestration.

The expanded package/profile check outcomes are recorded separately in
[product-installed-package.json](results/2026/11-10/product-installed-package.json).
The first-stage wheel/install checks remain historical evidence; they do not
prove changed economics/planner APIs or Lab 0.4.

## Next integration work

The [research roadmap](RESEARCH_BACKLOG.md) retains the detailed program tasks.
See [component ownership](references/component-ownership.md) for the repositories
that implement them.

- [ ] Review and integrate the existing-repository scope changes and SDK packaging; retain the manifest's candidate state until those owner reviews complete.
- [ ] Update compatibility pins deliberately when a component's public interface changes.
- [ ] Materialize approved dataset/tokenizer/model artifacts before any real training or serving run.
- [ ] Connect a working compute runner to a planner consumer after the runner exists.
- [ ] Add tokenizer/data and pretraining/post-training artifact round trips when their engines exist.
- [ ] Measure an independently supplied serving endpoint with a working benchmark harness.
- [ ] Integrate a bounded research-controller implementation using explicit external training/evaluation adapters.
- [ ] Preserve, inspect and distribute recovered laptop work through the two-stage relocation maps.
- [ ] Resolve per-study budget, data/teacher rights, provider access and scientific release gates.

The CPU integration fixture is an implementation check over authored responses
and hypothetical compute assumptions. It does not establish GPU allocation,
observed billing, trained model capability, inference performance or promotion.
