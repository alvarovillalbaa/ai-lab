# December reference program

[Five-model program](../research/training-factory/program.md) · [Component ownership](component-ownership.md) · [Adapter rehearsal](../results/2026/12-30/adapters.md)

The current integration works with local component candidates. The selected
[installation pins](../../src/lab/composition.json) predate these capabilities.
Use Python 3.11+ with the relevant component packages already available.
For a source check use `python3 -B -m lab.cli` in place of `llm-lab` with
Lab's `src` and the selected package sources on the interpreter search path.
Each component uses its public package name. There is no checkout discovery,
provider selection or automatic installation.

Use the component owners from the [2027 migration](../roadmap/2027/migration.md).
The selected Lab profiles support the existing CPU smoke workflow. For
these additional source commands, supply the relevant newer packages in
an isolated source environment. Data Feedback and Research Contracts are
separate inputs for the verified training views. Verification Runtime's
numeric checker is required for `verify --checker decimal_tolerance/v1`.

## Inspect a reference

```sh
llm-lab reference
llm-lab reference configs/experiments/lab_300m_pretrain_smoke.json
llm-lab reference configs/experiments/lab_300m_pretrain_pilot.json
llm-lab reference configs/experiments/lab_300m_pretrain_smoke.json --data-dir "$PACKED" --manifest-sha256 "$MANIFEST"
```

The inventory reads unique parameter counts and active proxies from Model
Architectures. Proxies assume the named routing policy. They carry no
throughput prediction. The two recipe commands also require Experiment Kit
and Model Pretraining. They verify the tied 300M tensor inventory, random
initialization and exact schedules. The smoke needs 128 updates of 8,192
non-padding tokens. The pilot needs 2,048 updates of 65,536 tokens. Both
have a zero hard spending cap.

The fourth invocation requires Model Data and Model Tokenizers. Supply a
Model Data v1 pack and the SHA-256 returned independently by `write_reference`.
The reader reopens the fixed vocabulary and shards, applies the trainer's
label and document-boundary rules and reports non-padding exposure, scored
targets, EOS count and any single-pass token shortfall. No data are repeated
automatically. The example uses a deterministic escaped UTF-16 tokenizer
as an interface control. It has no evidence of optimal compression.
Ready schedules and sound packing do not authorize a training run.

## Replay a complete input schedule

Run this command only in the environment authorized to read the complete
catalogue. The input includes calibration and test records for cross-split
checks. The command exposes only aggregate counts and hashes. The sampler
receives the training view alone.

```sh
llm-lab batches --recipe configs/experiments/lab_300m_pretrain_smoke.json --source "$CATALOGUE" --source-sha256 "$SOURCE_PIN"
python3 -B experiments/reference_program/check_batches.py
```

The first command requires an independently pinned Model Data
`model-data.catalogue/v1` source. See `docs/specs/catalogue-v1.md` in
that component. The second runs a complete authored example entirely in
memory. It uses the same CLI with `--source -` and exercises rejection of
an altered pin, the long-context pilot, overlapping families and a short
inventory. These checks use Model Data, Model Tokenizers, Model Architectures,
Model Pretraining and Experiment Kit. They require no tensor runtime.

The catalogue supplies a temporary in-memory view for the smoke recipe.
Its digest and the source digest identify this particular substitution.
No baseline manifest is written or replaced. Keep the synthetic input
out of training. The default `--batch-size 1 --accumulation-steps 16`
requires sixteen complete rows per update. Each row has 512 positions.
The sampler seed defaults to 17 and the model seed in the identity is 23.
The sampler never cycles or crops a record. Its deterministic packing
rule can reject an inventory even if a different packing would fit.

The preview validates each input against the original document IDs,
the next-token mask and the 8,192-token budget. It compares all remaining
batches after a sampler restart at 64. No optimizer runs. For actual
checkpoint storage see the Model Pretraining guides
`docs/references/dense-sampler.md` and `docs/references/dense-checkpoint.md`.
The authored replay matched all 64 subsequent batches after restoring
the cursor at update 64. This establishes sampler continuity only.

## Verify an export

The Model Architectures guide `docs/references/weight-tiles.md` covers the
export of a stable FP32 state and the caller's staging responsibilities.
Keep the descriptor and checkpoint SHA-256 digests separately from the
selected files. Use the fixed escaped UTF-16 tokenizer. Verification
requires PyTorch, Model Architectures and Model Tokenizers. Chat also
requires Model Posttraining for the prompt template.

```sh
llm-lab weights verify --descriptor "$DESCRIPTOR" --descriptor-sha256 "$PIN" --checkpoint-sha256 "$CHECKPOINT" --payload "$WEIGHTS"
llm-lab weights chat --descriptor "$DESCRIPTOR" --descriptor-sha256 "$PIN" --checkpoint-sha256 "$CHECKPOINT" --payload "$WEIGHTS" --user "A" --max-new-tokens 1
python3 -B experiments/reference_program/check_export.py
```

Both CLI actions check the exact file length and all 1,057 weight tiles.
The consumer reads no optimizer state. Every access verifies the tile again.
Chat uses the same sampling controls as the initial model. It reads a full
model's worth of data for each decoding step. Use short synthetic prompts
and bound output length explicitly. The checkpoint digest binds a declared
source. Establish the checkpoint's provenance and the relationship between
the source tensors and export independently.

The last command checks a structured software fixture. It substitutes
compressed in-memory streams for the two files, compares logits to the
graph and rejects mismatched pins and a changed tile. It needs no weights
on disk. Structured fixture values do not predict real file compression
or learned model behavior.

## Exercise the initial weights

Use an existing CPU PyTorch environment with the reference component
sources and [initialization check](../../experiments/reference_program/check_initial.py). The following
operations explicitly compute on the complete random 300M initialization.
No provider, optimizer, saved weights or installation is involved.

```sh
llm-lab initial chat --user "A" --max-new-tokens 2
llm-lab initial loss --data-dir "$PACKED" --manifest-sha256 "$MANIFEST"
llm-lab initial sft --data-dir "$VIEWS" --receipt-sha256 "$RECEIPT"
```

Chat formats a single user turn with optional `--system`. Use synthetic
text because command arguments can remain in shell history. Greedy
generation is the default. Sampling accepts `--temperature`, `--top-k`,
`--top-p` and `--sampling-seed`. The output only allows complete Unicode
scalars and the end marker. The full prompt and answer must fit 2,048
tokens. The default `--model-seed` is 23, independent of sampling.
Random outputs are useful for checking the interface only.

Loss verifies the pinned Model Data bundle, scores all validation blocks
and excludes document transitions and padding. SFT verifies the synthetic
Data Feedback receipt and its training view. It checks the causal mask and
position IDs against Model Data before scoring only assistant content.
The name `sft` identifies the input format. The command evaluates the
unmodified initialization. It never fits an adapter. Use a current,
permitted receipt and retain its digest separately. Complete examples
must fit the specified `--block-size` of at most 128 tokens. Each block
requires a full CPU pass. Check workload size before supplying large views.

## Rehearse a post-training cycle

From the Lab root, choose unused paths. The controller handles the journal,
reservation, recovery and decision. The [example](../../recipes/document-review.yaml)
uses JSON syntax, a subset of YAML. General YAML features are unsupported.
This keeps the command independent of a parser installation.

```sh
llm-lab pt plan --recipe recipes/document-review.yaml --out plan.json
llm-lab pt run --plan plan.json --until verify
llm-lab pt resume --run-id run-001
llm-lab pt compare --baseline base-skills --candidate run-001 --split development
```

The first command prints a plan with a `plan_sha256`. Retain that digest
independently. Supply `--plan-sha256 "$PIN"` for execution, resumption and
comparison to enforce selection. The default journal is `outputs/pt`.
Use the same `--workspace` on all three commands to select another directory.
A plan output path must be new. After a partial execution resume the same
identifier. The example simulates absent evaluation metrics and holds the
incumbent. A fixture result describes controller behavior only.

To use admitted data, supply a verified Data Feedback v1 training directory
and a separately retained receipt digest on the plan command. The source in
the recipe is replaced with the verified receipt. Example for the authored
one-row SFT view and seed 42, with FND-01 available to the verifier.

```sh
llm-lab pt plan --recipe recipes/document-review.yaml --run-id admitted-001 --data-dir "$VIEWS" --receipt-sha256 "$RECEIPT" --samples 1 --out admitted.json
```

The verifier checks the envelope, source lineage and view bytes. The
controller consumes only counts and digests. The journal binds the training
view and development split. The synthetic training stage never opens the
final partition or produces weights. An archived receipt cannot establish
ongoing authorization after a withdrawal.

The following command freezes a proposal for a potential later experiment.

```sh
llm-lab pt plan --recipe recipes/document-review.yaml --backend tinker --method sft --adapter lora --samples 250 --seed 42 --max-usd 20
```

Only `fixture` dispatches. Tinker and TRL proposals set `executable=false`.
The sample count and maximum cost are caller inputs. Neither makes a model,
a dataset, credentials, or an allowance available.

## Separate research tracks

The [attempt protocol](https://github.com/alvarovillalbaa/research-controller/blob/d0b038acf6be6eff26b5d0aa273b7e4ac8bf1735/docs/specs/discovery-goals.md)
keeps architecture and method evidence separate. The offline journal is
available through `python3 -B -m research_controller.discovery --help`.
It records supplied evidence and budgets. It does not choose a model,
start a discovery thread or query a job. Keep actual profiles, allowances,
data permissions and independent evaluation under operator control.

Track A has a typed decision adapter, a deterministic duration control and
a paired ledger reader. Track B has protected-probe updates, candidate label
selection operators and a consumer for external method intervals. Neither
set of software checks is evidence of an improved model or training method.

## Reproduce the handoffs

Use [check.py](../../experiments/reference_program/check.py) with the model-data
`examples/reference.json` and data-feedback `fixtures/training/manifest.json`
from the selected local sources. The arguments are explicit to keep the
test independent of filesystem layout. Only supply the synthetic fixtures.
The test mutates its own temporary copies to check rejection and verifies
teardown.

```sh
python3 -B experiments/reference_program/check.py --source "$SOURCE" --source-sha256 b8ff93ad6de7e3ef335170fd26586af7426b17f1334155a564d7af1b4ea5d875 --training-manifest "$TASKS"
python3 -B experiments/reference_program/check_gradients.py
```

The second command requires an existing PyTorch runtime. The full graph
uses metadata-only tensors. The derivative check uses a single CPU logit
fixture, with no optimizer update. Use the first command independently
of this optional check.
