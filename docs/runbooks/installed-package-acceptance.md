# Installed package acceptance

Last updated: 2026-12-30

This procedure checks the expanded package set independently of the historical
[first-stage completion audit](../results/2026/11-10/completion-audit.md).
Installation/building still requires a passing Storage Guard preflight or the
owner's explicit task-specific exception. This procedure grants no exception.

Build seven wheels: verification-runtime, experiment-kit, compute-economics, compute-planner,
model-distillation, open-evals-sdk and Lab, from the exact declared source
revisions. Preserve the wheel hashes, build logs, source revisions, review
state and tool versions in the result.

For each of the six standalone component/SDK wheels, create a separate fresh virtual
environment and install that package with only its declared dependencies.
Model-distillation 0.2 requires verification-runtime; independent use does not
mean dependency-free. Other component/SDK packages have no runtime dependencies. Run the checker below from outside
the source checkouts, using the environment's interpreter:

```sh
python -I /path/to/lab/scripts/check-installed.py --distribution experiment-kit
```

Repeat with verification-runtime, compute-economics, compute-planner, model-distillation and
open-evals-sdk. The checker
requires isolation, rejects editable/source imports and other installed
ecosystem packages, and invokes the installed console commands. The SDK check
mocks HTTP transport and sends no network request.

In nine separate fresh environments, install Lab with base, verification, economics,
planning, compute, distillation, evals, CPU (compute plus distillation), and full
profiles. The economics-only and planning-only profiles verify that neither
requires the other. Check each with:

```sh
python -I /path/to/lab/scripts/check-installed.py --distribution clous-llm-lab --profile base
```

Use --profile verification, economics, planning, compute, distillation, evals, cpu or full as
appropriate.
CPU/full checks additionally require --code-ref with the exact checked Lab
revision. Check the installed packaged composition resource and the actual
installed command entrypoints; source-root imports do not substitute for this.
Lab's declared profiles should also be exercised through their real dependency
declarations, retaining resolved Git revisions in the install receipt.

Record the actual source/dependency transport separately from installation
isolation. Task-local bare mirrors of canonical checkouts can supply exact
commits when network access is restricted; record how each commit's remote
availability was independently checked. Mirror-backed installation is not
unrestricted online dependency-resolution proof or a fresh remote clone.

Costing fixtures must provide an explicit hourly GPU rate. A deliberate zero
rate is an authored caller assumption; a missing rate must not silently become
zero. The CPU/full workflow uses authored GPU-training assumptions with
`observed_billing: false`; installed acceptance does not establish GPU execution
or observed billing.

The checker is Lab's acceptance tooling. Components themselves do not need Lab
installed. A checker syntax/help run or deliberate rejection of a non-isolated
environment is not installed-package acceptance.

Write a new dated receipt and readable summary for this revision. Preserve
[the historical JSON](../results/2026/11-10/product-installed-package.json)
and [its summary](../results/2026/11-10/product-installed-package.md).
The seven-wheel, six-standalone and nine-profile counts above are required
coverage, not a claim that those checks have passed. Preserve the first-stage
receipts unchanged.

Retain failed attempts as evidence. Remove only task-created virtual
environments, build caches, wheels, and temporary clones after preserving the
bounded result. Keep all canonical source checkouts and user work.

## Migration acceptance

Use the checker from the exact Lab checkout being reviewed. Repeat every Lab
profile with its declared Git dependencies and add `--require-git-pins` to the
checker invocation. For example, after installing the compute selector in a
fresh environment, run the following outside the checkout.

```sh
python -I /path/to/ai-lab/scripts/check-installed.py --distribution clous-llm-lab --profile compute --require-git-pins
```

Record the exact Lab commit and wheel hash independently. Lab cannot include its
own final Git commit in its packaged manifest. The checker compares the entire
installed catalog to the checkout and checks each Git dependency's repository,
resolved commit and package directory from direct_url.json. Economics and
planning should share one compute-runners commit and have distinct subdirectories.
Exercise the old repository, a different commit and a swapped package directory
as negatives. No repository URLs supplied by the installer are printed.

A local wheel generally lacks Git metadata. Standalone wheel checks can report
`unverified_non_vcs` and still validate behavior. Preserve their build receipts.
A pass without strict Git evidence does not establish that the dependency
migration works. A transport that rewrites the recorded origin to a local path
needs separate evidence and cannot pass this strict check as a canonical origin.
Installer metadata alone does not establish that the installed bytes are trusted.
