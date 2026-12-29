# Experiment Decisions

This file must be filled before spending GPU money or publishing claims. The
system is designed so implementation can move forward locally while these
decisions remain explicit.

## Public Claim

Future claim template, usable only after verified execution and release review.

> We built an end-to-end LLM training lab: local from-scratch pretraining smoke
> run, post-training path, verifier-gated distillation engine, evals, serving,
> cost ledger, and reproducibility kit.

Final public claim:

```text
TODO
```

## Budget

Hard cap USD:

```text
TODO
```

Soft cap USD:

```text
TODO
```

Stop rules:

- Do not launch paid work with a missing cap. Stop before exceeding the cap, regardless of checkpoint status.
- Stop if checkpoint resume fails.
- Stop if eval contamination is found.
- Stop if license or data-rights status is unclear.

## From-Scratch Model

[Approved sizes and proposed designs](../research/training-factory/program.md). The hard floor is
300,000,000 unique trainable parameters per new base, including smoke runs.

Name:

```text
lab-300m, lab-1b, lab-3b, lab-7b, lab-32b
```

Architecture:

```text
Dense 300M and 1B, proposed MoD 3B, MoE 7B, MoE + MoD 32B. See the research program.
```

Framework:

```text
300M local reference first, then evaluate OLMo-core or TorchTitan for scaling
```

Tokenizer:

```text
65,536 entries for the proposed shapes. Exact tokenizer and rights pending.
```

Training tokens target:

```text
300M smoke 1,048,576 and separate pilot 134,217,728. Full budgets pending.
```

Sequence length:

```text
512 smoke, 2048 pilot, 4096 proposed at 1B+
```

## Providers

Local provider:

```text
local first; local_slurm/local_k8s when hardware exists
```

Raw GPU provider:

```text
TODO RunPod, Lambda, CoreWeave, Baseten Training, or other
```

Post-training provider:

```text
Primary: Tinker if available
Backup: TRL locally or on raw GPU
```

Serving provider:

```text
Primary: Baseten
Backup: local/self-hosted vLLM
```

User-named library/research item:

```text
PorTAL - exact role pending clarification/research
```

## Teacher Models

Allowed teachers:

```text
TODO open-weight teachers with compatible licenses
```

Disallowed until review:

```text
commercial API outputs for model training, any unclear license, any private data
```

## Data Sources

Pretraining:

```text
TODO FineWeb sample, Dolma sample, local corpus, code data with permissive license
```

SFT:

```text
TODO permissive instruction data, human-authored examples, synthetic data with lineage
```

Distillation:

```text
TODO verifier-gated outputs from allowed teachers only
```

## Evals

Smoke evals:

- Training loss decreases.
- No NaNs.
- Checkpoint resume works.
- Generation works.
- Export path works.

Capability evals:

```text
TODO lm-eval tasks, custom heldout tasks, code/math/tool-use evals
```

Safety evals:

```text
TODO refusal, harmfulness, PII leakage, prompt injection, hallucination checks
```

## Release Artifacts

- Code.
- Configs.
- Logs.
- Cost ledger.
- Run cards.
- Model cards.
- Data cards.
- Eval report.
- Serving benchmark.
- Reproducibility script.
