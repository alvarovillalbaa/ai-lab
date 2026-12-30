# Integration, evaluation and operations

[2027 roadmap](README.md) · [Model experiments](model-research.md) · [Installation procedure](../../runbooks/installed-package-acceptance.md)

These are implementation requirements. The existing [CPU fixture](../../../src/lab/workflow.py) is the baseline. Run recipes and reports belong in Lab. General engines belong to the component maintainers. Every proposed API below needs a versioned schema, a valid example, a failed example and a documented capability boundary.

## I01 · January · Changes and compatibility

Use a short branch for each interface change. Record the producer revision, package directory, consumer contract, migration path and rollback pin. Test changes to both sides of any shared repository without making either installation require the other. Keep independent extras. Add the supported Python floor and one newer interpreter to CI. Separate network-free tests from explicit integration jobs. Never run live providers on a pull request.

Start with formatting and whitespace, unit tests, JSON checks and a clean source run. Build wheels and validate all selectors under the repository storage rules. Then run the same CLI from outside every checkout with missing extras and confirm useful errors. Preserve logs, hashes and failed attempts. Update the compatibility catalog only after package provenance matches the tested artifacts. Treat an unexpected dependency, undeclared network request or mutable version as a release failure.

## I02 · January–March · Study identity and evidence

A study binds one question and comparison protocol. A run binds its inputs and software. Attempts distinguish interruptions, retries and repeats. Use opaque IDs for those three levels. Calculate the immutable execution identity over a canonical schema, model, input, recipe, evaluator and environment digest. Keep observed timestamps out of that identity.

| Record | Required fields | Failure test |
| --- | --- | --- |
| Study | Question, control, intervention, slices, primary metric, uncertainty method, holdout owner, stopping rules and approvals | Missing control or a post-hoc changed threshold creates a new study. |
| Dataset reference | Source, rights scope, parent digests, split and family ID, tokenizer and transform, retention status | Revocation prevents reuse of cached derivatives. |
| Model reference | Format, config, weight and adapter digests, vocabulary, base, quantization, runtime and license scope | Reject adapter/base or tokenizer mismatch before inference. |
| Attempt | Plan digest, attempt ID, seed streams, selected adapter, limits, lifecycle, timestamps, failure class and checkpoint | Interrupt after submit but before acknowledgement. Preserve uncertainty without a second dispatch. |
| Observation | Request and candidate IDs, evaluator revision, expected/observed coverage, outcome, tokens, duration, provenance and units | Duplicate IDs, missing slices and mixed units prevent promotion. |
| Decision | Matched baseline, per-slice deltas, intervals, costs, exceptions, approving role, prior candidate and rollback receipt | An absent result or inconclusive interval keeps the incumbent. |

Map only common fields to experiment-kit. Preserve the full study and any upstream records independently. When bridging to other research formats, version the transform, retain unknown fields in the original and report lossy translations. Require a machine-readable run summary and a concise human report with the same denominators.

## I03 · March–June · Controller and local execution

Implement a dry-run plan in [research-controller](https://github.com/alvarovillalbaa/research-controller) and expose a thin client in Lab. Proposed commands `llm-lab pt plan`, `run`, `resume` and `report` are future work. Planning resolves compatibility and estimates without allocation. Dispatch takes an explicit approval bound to the exact plan, resources, maximum attempts, cancellation conditions and expiration.

Persist transitions from planned through validated, authorized, submitted, running and terminal. A completed process still needs artifact verification, evaluation and a separate promotion proposal. Include cancelled, failed, blocked and unknown states. Reconcile unknown external outcomes by attempt ID. Deduplicate acknowledgements. Never retry a chargeable or uncertain submission blindly. Simulate a crash before and after each durable transition, a missing output, a cancelled job completing late and a second process trying to resume the same attempt. Each should produce at most one authorized execution and an auditable terminal or unresolved state.

Reserve worst-case cost, transfer, storage and teardown before dispatch. Include failed work and idle time. Reconcile the reservation against measured receipts and invoices separately. Enforce the most restrictive study, job and account limit. Stop before a checkpoint if the next safe recovery point exceeds the allowance. Unknown pricing or spend coverage blocks further paid work.

## I04 · March–July · Quality and judge calibration

First wire deterministic exact-match, schema, numerical tolerance and explicit environment checks in [verification-runtime](https://github.com/alvarovillalbaa/verification-runtime). Bind the exact candidate and reference IDs, verifier version, input hash and failure reason. Test stale references, repeated keys, malformed outputs, missing evidence and correct answers with contradictory support. Use a separate rights check in distillation. A verifier pass cannot admit a prohibited example.

Use [Open Evals](../../references/open-evals-integration.md) for frozen scoring and gates. Preserve trace transport and evaluator execution as separate receipts. Add a loopback test in which transport succeeds but evaluation fails. Require one joined result per expected request, including missing, invalid, abstained, timed-out and rejected responses. Keep denominator and coverage visible. Calibrate optional judges on independently labeled pairs, randomize answer order and measure position effects, disagreements by slice and critical false accepts. Reject unstable or unparseable judges for automated selection. Keep the independent human comparison separate from training rewards.

Compare candidates on identical requests and report absolute paired differences, family-clustered intervals and per-slice counts. Choose minimum detectable effect, replication budget and stopping policy before looking. Freeze a separate final set. A changed assessment after viewing it requires fresh confirmation data. Never optimize a prompt on the test set. Use the existing Improve path on development data before training when failure analysis implicates instructions.

## I05 · May–September · Load and quantization

Use the serving team's client on a second process. Match model version, template, tokenizer, concurrency, warm-up, sampling and output limits. Capture queue time, time to first token, completion latency, throughput, memory, error and cancellation rates. Retain cold starts and load shedding. Report per-request cost, cost per correct result and total run cost. If the denominator is zero or an observation is unsupported, report that explicitly.

With [Quantopsy](../../references/quantopsy.md), freeze a reference, quantized control and one restoration candidate. Check vocabulary alignment, tensor shape, source coverage, file identity, artifact size and runtime compatibility. Compare identical tasks and decoding, include a known unaffected task and a deliberately damaged fixture. Use the recorded recovery threshold and neutral controls. A lower weight error alone is insufficient. Preserve a negative outcome and keep the previous artifact on behavior, memory or latency regression.

## I06 · July–October · Bounded research and failure analysis

Give each automation cycle read access to development metrics and writable access only to its candidate changes and attempt record. Propose at most three single-factor changes per cycle. Freeze scorer, families, data rights, controls, budget and stop conditions. Record the anticipated effect and falsifier before dispatch. Rank viable candidates on quality, latency and complete cost, with separate hard gates for leakage, critical failures and reproducibility. Stop on exhausted resources, drift, contamination, repeated invalid outputs or an unresolved external state.

Classify failures as source, preprocessing, retrieval, model behavior, interface, verification, infrastructure or measurement. Diagnose with one known-good substitution. Preserve a minimal fixture, root cause, negative test, owner and rerun ID. Move recurring failures into public fixtures only when distribution and privacy permit. Do not silently add final evaluation examples to the next optimization cycle.

## I07 · September–November · Qualification and rollback

Rebuild the candidate in an isolated environment, verify immutable inputs, cold start and canary on an approved synthetic workload. Keep incumbent and candidate outputs separate. Stage shadow and limited traffic only with a deployment owner and explicit authorization. Stop on unauthorized access, lost evidence, corrupted outputs, threshold breaches or unreconciled costs. Switch the endpoint to the last compatible version, invalidate affected caches, retain revocations and verify a known request plus a denied request. Test an incompatible schema and failed rollback. If no safe version remains, disable the path and require manual review.

## I08 · December · Independent replay

Hand a second operator the manifest, dependency lock, access requirements, command sequence, expected invariants, resource envelope and failure examples. Reconstruct in an empty workspace. Compare deterministic artifacts by digest and stochastic outcomes by preregistered tolerances. Reconcile each stage to one receipt. Include failed, blocked and inconclusive runs in the report. Release only reviewed, licensed material. Keep weights, credentials, private records, unreleased datasets and blind answer keys out of Git.

Every review closes with one of four explicit decisions. Advance when all conditions pass, retain the incumbent on a failed or ambiguous comparison, defer when a prerequisite is missing, or invalidate the run when evidence is compromised. Record the next executable check and the last usable revision for each.
