# Sovereign AI v4 · Adapter rehearsal

30 December 2026 · [Recipe](../../../../recipes/sovereign-v4.json) · [Check](../../../../experiments/reference_program/check_adapters.py) · [Input hashes](adapter-inputs.json) · [Results](adapter-results.json)

**Keep the incumbent.** No row of Tarifas ES entered training. No provider
received a job. This rehearsal checks software decisions using synthetic
inputs. It provides no evidence of model quality or provider capability.

## What passed

| Input | Observed outcome |
|---|---|
| Tarifas ES v4.0 | Lab checked the edition, bytes and use restrictions. Data Feedback refused both source declarations with `unapproved_source` before row conversion. It wrote no training views for the 288 supervised examples or 288 pairs. The 24 CPT texts fall outside the training views v1 interface. |
| Six independent AI-03 example tasks | Lab separated the arithmetic demonstration from the other five rows in temporary source files with the original permissions. Data Feedback issued a verified receipt with one demonstration, one pair and one verifiable task. The controller received only the receipt and its pin. |
| Tinker, Hugging Face TRL and Fireworks | For each backend, Research Controller matched two proposals on the same base, tokenizer, template, parent, evaluator, modules, rank, precision and input. Only the QLoRA proposal requested a separate NF4 base. All six proposals had zero budget and disabled execution. |
| Development observations | Each proposal accepted ten improving fixture observations for review. Each stopped on two consecutive checks without a new best, a critical incident, nonfinite loss, truncation or unknown cost. All 30 stop scenarios named the parent for rollback. All six changed parent references failed readback. |
| Simulated withdrawal | Withdrawing the arithmetic source affected only the supervised row. Data Feedback marked all six direct adapters and a child using the pair for retirement. An independent adapter using the same pair survived. Altering the supervised view by one byte then blocked impact analysis. |

The adapter registry uses plan digests as stand-ins. Readback checks
authored references. No adapter weights, real checkpoints, final evaluation
or deployment registry were created. Review and redistribution rights,
an independent development split and a demonstrated need for adaptation
remain prerequisites for a real trial. Test export, reload and rollback
with actual weights before trusting any provider combination.

## Replay

From Lab, select Python 3.11 with the FND-01 dependencies available.
This run used Python 3.11.8, jsonschema 4.24.0 and referencing 0.30.2.
The corpus argument points to the private generator output. Use
`--fixture-only` instead of `--corpus PATH` for the controller, receipt
and withdrawal checks alone. In that case omit the final pipe to `cmp`.
The result has `candidates: null` because source denial was not checked.
The other
three arguments select owner roots. The check stages only hash-verified
modules and schemas in a private temporary directory and checks removal.

```sh
set -o pipefail
"${PYTHON311:-python3.11}" -B -I experiments/reference_program/check_adapters.py \
  --feedback ../data-feedback --controller ../research-controller \
  --contracts ../../COMPUTING/research-contracts \
  --corpus ../.research-ledgers/corpus-v4 \
  | cmp - docs/results/2026/12-30/adapter-results.json
```

Two independent processes reproduced identical JSON. The input file binds
working bytes, including uncommitted sources, with module paths relative
to each owner's `src/`. The fixture pin covers `fixtures/training/manifest.json`
and its task digest. The corpus pin covers `manifiesto.json` and its file
digests. The recipe supplies shared fields. The check supplies the backend,
branch and synthetic references. The installation composition remains
unchanged. Independent package installation and release review remain open.

Storage Guard measured 4.3 GiB free against 31 GiB required for a 1 GiB
operation. The LAB exception does not cover this relocated workspace.
Only small source files and fixtures were used. No installs, builds,
downloads, databases or new worktrees were needed.
