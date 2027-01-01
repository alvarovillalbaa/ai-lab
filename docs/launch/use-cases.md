# Five decisions before a training run

The [checkpoint explorer](index.html) runs entirely in a browser. The commands below use the repository checkout and its installed CLI. Stay on CPU fixtures or read-only planning commands until the [human gates](../HUMAN_GATES.md) are met.

## 1. Check the cost of a failed worker

Open the explorer with the [300M smoke schedule](../../configs/experiments/lab_300m_pretrain_smoke.json). Set the number of completed updates to 95. With a saved state every 64 updates, the last scheduled save was update 64. You would repeat 31 updates, or **253,952 tokens**. Move to 96 and see the gap grow. A scheduled save only counts in a real recovery if the artifact was successfully written and validated.

## 2. Compare recovery windows before increasing the batch

Switch to the [pilot](../../configs/experiments/lab_300m_pretrain_pilot.json). At update 1,300 the latest scheduled save is 1,280, leaving **1,310,720 tokens** of repeated work. The pilot loses more tokens in 20 updates than the smoke run loses in 31. Use this estimate to decide whether to test a shorter save interval. Checkpoint I/O and restore time require a separate measurement.

## 3. Validate a change to an experiment record

After editing a local copy of the CPU fixture, compare its validation output with the unchanged record.

```sh
llm-lab validate configs/experiments/cpu_smoke.json --profile record
```

Record the reported field and fix malformed configuration before comparing runs. Keep executable training configuration and record validation distinct. For the smoke training configuration, run `llm-lab validate configs/experiments/lab_300m_pretrain_smoke.json`.

## 4. Review the budget before booking compute

```sh
llm-lab estimate-cost configs/experiments/lab_300m_pretrain_pilot.json
```

Check the assumed runtime and price against the intended provider. Keep the estimate and config revision together. The checked-in spend limit is zero. A favorable estimate still requires a separate funding decision and the applicable human approvals.

## 5. Check the local evidence path before changing an adapter

```sh
llm-lab route pretrain_smoke
llm-lab smoke --code-ref "lab@$(git rev-parse HEAD)"
```

Use the route to identify the owning component. Inspect the smoke artifacts for the code reference and fixture provenance, and compare with the [adapter notes](../results/2026/12-30/adapters.md). Keep fixture assumptions labeled and report actual training measurements separately.
