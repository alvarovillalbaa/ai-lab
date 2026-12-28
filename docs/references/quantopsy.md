# Quantization studies with Quantopsy

AI Lab selects the component revision and owns the experiment question and report.
[Quantopsy](https://github.com/alvarovillalbaa/quantopsy/tree/13e467658ac98dc4c6e69404e0c8f1461a37cf68) owns the GGUF reader, restoration policy and comparator.
It runs from source with Python 3.11+. The Lab base, CPU smoke and full extras do not install it or load weights.

## Compare a frozen triplet

Read `components.quantopsy.revision` from the [manifest](../../src/lab/composition.json).
Use a separate, clean checkout at that exact commit. From that checkout, set
`STUDY` to an absolute directory holding the [frozen inputs](https://github.com/alvarovillalbaa/quantopsy/blob/13e467658ac98dc4c6e69404e0c8f1461a37cf68/docs/behavior.md) and a fresh output location.
Use the same tasks, thresholds and engine settings for every member. Keep weights, probes and raw records outside Git.

```sh
python3 -m quantopsy compare-behavior \
  --suite "$STUDY/suite.json" --config "$STUDY/config.json" \
  --models "$STUDY/models.json" --reference-run "$STUDY/reference.json" \
  --quantized-run "$STUDY/quantized.json" --candidate-run "$STUDY/candidate.json" \
  --repair-manifest "$STUDY/repair.json" --output "$STUDY/comparison.json"
```

Record the component and Lab commits, input identities, frozen thresholds, recovered losses and every newly regressed task in the Lab report. Preserve the comparator verdict.
This command compares supplied measurements. It does not run inference or discover a model.

The [first inference study](https://github.com/alvarovillalbaa/quantopsy/blob/13e467658ac98dc4c6e69404e0c8f1461a37cf68/docs/results/2026/11-08/behavioral-inference-attempt-2.md) recovered 10 of 11 qualifying losses but breached four regression limits. Keep that failure visible. No new run or recovery result follows from adding the component.
