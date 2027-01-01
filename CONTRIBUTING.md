# Contributing to AI Lab

Pick a question that can be answered from a small, inspectable experiment. Start with the [architecture](docs/ARCHITECTURE.md), [ownership map](docs/references/component-ownership.md) and [pinned revisions](src/lab/composition.json). Follow [AGENTS.md](AGENTS.md).

1. **Find the owner.** Submit reusable implementations in the relevant component repository. Keep integrated configurations, cross-component reports and reproducible research questions here. Separate the component review from the integration update.
2. **Make the comparison reproducible.** Document the baseline, independent variable, seed, data provenance, budget, outcome metric and a failure criterion. Label estimates, simulations and measured results separately. Preserve prior reports and migration evidence.
3. **Check the smallest affected path.** For a change to the 300M smoke schedule, use the installed CLI to run `llm-lab validate configs/experiments/lab_300m_pretrain_smoke.json`. For the offline explorer, check recovery on both sides of a save boundary and compare the token counts with the config. Run `git diff --check`. Run Storage Guard before fresh installations or builds.
4. **Describe the evidence in your pull request.** Include the exact command, code and config revisions, observed result, limitations and any checks left open. Link to the owning component change where applicable.

Keep credentials, datasets, caches, model weights, checkpoints and large generated artifacts outside Git. Follow the [human gates](docs/HUMAN_GATES.md) for provider jobs, downloads, deployments and publication of scientific claims. Contributions use the existing [MIT license](LICENSE).
