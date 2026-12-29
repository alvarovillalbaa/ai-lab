# Sources

Last updated: 2026-12-26

[Current research program](docs/research/training-factory/program.md) supersedes the earlier size
and milestone choices. Retain the two original inputs below verbatim for provenance.
The component plans link their primary literature and describe proposed tests.

The lab blueprint and provider register are authored project intent. No raw
originals or provider documents are ingested by this layout migration. The
external references captured in [the original steps](docs/specs/steps.md) and
[follow-up input](docs/specs/steps-follow-ups.md) remain leads until their
contents, versions and license terms are inspected. The
[provider register](docs/LIBRARIES_AND_PROVIDERS.md) summarizes project choices;
it does not supply external citations.

## Migration records

The [November 18 correction](https://github.com/alvarovillalbaa/ai-lab/commit/46e3d81e69e41ef7fe3c0b04cf185b8409468124)
restored the original decision filename in the [verbatim input](docs/specs/steps-follow-ups.md).
The [earlier copy](docs/provenance/pre-split/docs/specs/steps-follow-ups.md) belongs to the
frozen split inventory and keeps its original digest. Use the
[living decision record](docs/decisions/experiment-decisions.md) for new work.

## Split and recovery

- [Original frozen source inventory](docs/provenance/repository-split-map.json): first-stage Lab path/hash lineage.
- [Current recovery map](docs/provenance/repository-split-v3-map.json): third-stage verification, architecture and artifact ownership over the unchanged V1/V2 lineage.
- [Expansion aliases](docs/provenance/expanded-repository-aliases.json): renamed repository identities, scope branches and split routing.
- [Boundary reassessment](docs/audits/2026/11-10/repository-boundaries.md): reasoning for finer independent products.
- [Canonical ownership](docs/references/component-ownership.md): active component responsibilities.
- [Composition manifest](src/lab/composition.json): exact declared source revisions, combinations and review state.
- [Expanded installed proof](docs/results/2026/11-10/product-installed-package.json): current outcomes and proof limits, separate from first-stage receipts.

Historical provider facts and prices have not been refreshed by the repository
split. Fixture prices and compute assumptions are labelled authored inputs.

## Verification

[repository-split-map.json](docs/provenance/repository-split-map.json) inventories every file at
Lab revision ba67e510bab2703b1042993744ce099490221c1f, with original SHA-256 and
canonical destinations. The original July main and both October documentation
commits remain in Git history.

[repository-split-v2-map.json](docs/provenance/repository-split-v2-map.json) inherits that frozen
inventory and routes it through the expanded product boundaries. It records
renamed identities, complete intermediate inventories, section-level owners,
exact extraction snapshots and later adapted code separately. The old map's
destination names remain historical.

With the component checkouts available, run the read-only local checker from Lab:

```sh
python3 -B scripts/check-expanded-provenance.py --workspace ..
```

The explicit workspace is recovery tooling input, not a runtime sibling import.
Missing Git objects fail without lazy fetching. This check establishes local
structural provenance; it does not prove installed behavior or laptop recovery.

[The pre-split archive](docs/provenance/pre-split/) contains exact original documents moved with git mv. Their relative
links, old layouts, TODOs, and historical completion/provider statements are
frozen source material; current instructions are in the root README,
architecture, and component repositories. Some historical relative links target
paths that moved to another repository. They are not current navigation.

Source, test, and template copies in component extraction commits preserve the
original bytes. Later packaging commits adapt imports, add public interfaces,
normalize whitespace, and record current scope. No damaged-laptop work or
uninspected external provider documentation was ingested.

[repository-split-v3-map.json](docs/provenance/repository-split-v3-map.json) adds the verifier,
model-architecture and artifact product boundaries. V1 and V2 stay unchanged.
Run the complete chain from Lab with:

```sh
python3 -B scripts/check-product-provenance.py --workspace ..
```
