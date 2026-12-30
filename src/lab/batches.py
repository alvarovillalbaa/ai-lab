"""Verify the complete smoke input stream in memory without constructing a model."""
from pathlib import Path
import sys

from .program import reference


def add_commands(sub):
    cmd = sub.add_parser("batches", help="Prepare and replay the 300M smoke sampler without training")
    cmd.add_argument("--recipe", type=Path, required=True)
    cmd.add_argument("--source", required=True, help="Local Model Data catalogue JSON or - for stdin")
    cmd.add_argument("--source-sha256", required=True, help="Independent source digest")
    cmd.add_argument("--batch-size", type=int, default=1)
    cmd.add_argument("--accumulation-steps", type=int, default=16)
    cmd.add_argument("--sampler-seed", type=int, default=17)


def _replay(data, schedule, config):
    from model_data.catalogue import verify_view
    from model_pretraining.dense_sampler import DenseSampler
    from model_pretraining.dense_step import prepare_batch
    from model_pretraining.replay import digest

    manifest = data.manifest
    vocab = manifest["tokenizer"]
    ids = dict(eos_id=vocab["eos_id"], pad_id=vocab["pad_id"])
    if manifest["sequence_length"] != schedule["sequence_length"]:
        raise ValueError("catalogue width does not match the schedule")
    views = {}
    for split, documents in (("train", data.train), ("validation", data.validation)):
        views[split] = verify_view(documents, split=split, manifest=manifest, expected_sha256=data.sha256)
    options = dict(dataset_sha256=data.sha256, config=config, schedule=schedule, **ids)
    sampler = DenseSampler(data.train, **options)
    report = sampler.report
    if report["available_tokens"] != views["train"]["non_padding_tokens"]:
        raise ValueError("sampler exposure differs from the training view")

    # Reconstruct each training stream from its IDs, independently of the sampler's packing.
    unused = dict(data.train)
    batch_pins = []
    targets = eos = 0
    boundary = schedule["checkpoint_steps"][0]
    state = None
    while not sampler.exhausted:
        batch = sampler.peek()
        if batch.update != len(batch_pins) + 1 or batch.batch_sha256 != digest(batch.rows):
            raise ValueError("changed batch index or digest")
        pairs, count = prepare_batch(batch.rows, schedule, **ids)
        contents = [token for row, _ in pairs for token in row if token != ids["pad_id"]]
        expected = []
        for name in batch.document_ids:
            if name not in unused:
                raise ValueError("unknown or repeated training record")
            expected.extend(unused.pop(name))
        if contents != expected or count != batch.targets:
            raise ValueError("trainer received different inputs or labels")
        targets += count
        eos += sum(labels.count(ids["eos_id"]) for _, labels in pairs)
        batch_pins.append((batch.batch_sha256, digest(batch.document_ids), count))
        # Advance only this disposable sampler. These are input checks, never optimizer receipts.
        sampler.commit(update=batch.update, batch_sha256=batch.batch_sha256)
        if batch.update == boundary:
            state = sampler.checkpoint()
            state_pin = sampler.sampler_sha256
    if (state is None or len(batch_pins) != schedule["updates"] or targets != report["targets"]
            or eos != report["selected_documents"] or targets + eos != schedule["tokens_target"]
            or len(unused) != report["surplus_documents"]
            or sum(map(len, unused.values())) != report["surplus_tokens"]):
        raise ValueError("single-pass accounting failed")

    restored = DenseSampler.restore(data.train, checkpoint=state, expected_sha256=state_pin, **options)
    for index in range(boundary, schedule["updates"]):
        batch = restored.peek()
        observed = (digest(batch.rows), digest(batch.document_ids), batch.targets)
        if batch.update != index + 1 or observed != batch_pins[index]:
            raise ValueError("resumed batch sequence differs from the uninterrupted traversal")
        restored.commit(update=batch.update, batch_sha256=batch.batch_sha256)
    if not restored.exhausted or restored.sampler_sha256 != sampler.sampler_sha256:
        raise ValueError("resumed cursor mismatch")
    return {"catalogue_sha256": data.sha256, "source_sha256": manifest["source_sha256"],
            "tokenizer_sha256": vocab["sha256"], "views": views, "sampler": report,
            "eos_targets": eos, "batches_sha256": digest(batch_pins),
            "restart": {"checkpoint": state, "checkpoint_sha256": state_pin,
                        "matched_batches": schedule["updates"] - boundary,
                        "end_sha256": sampler.sampler_sha256}}


def run(args, read_spec):
    from model_data.catalogue import prepare_catalogue
    from model_data.contracts import MAX_JSON_BYTES
    from model_pretraining.replay import RunConfig
    from model_tokenizers.utf16 import UTF16Tokenizer

    recipe = read_spec(args.recipe)
    schedule = reference(recipe)["schedule"]
    # The catalogue substitutes for the logical v001 manifests only in this in-memory check.
    if (recipe["experiment_id"] != "lab-300m-pretrain-smoke-v001"
            or recipe["data"] != {
                "train_manifest": "data/manifests/baseline_mix_train_v001.jsonl",
                "val_manifest": "data/manifests/baseline_mix_val_v001.jsonl",
                "tokenizer": "data/tokenizer/tokenizer_v001"}):
        raise ValueError("this input check requires the 512-token smoke recipe and v001 data references")
    config = RunConfig(batch_size=args.batch_size, accumulation_steps=args.accumulation_steps,
                       total_updates=schedule["updates"], model_seed=23, sampler_seed=args.sampler_seed)
    if args.source == "-":
        source = sys.stdin.buffer.read(MAX_JSON_BYTES + 1)
    else:
        with Path(args.source).open("rb") as stream:
            source = stream.read(MAX_JSON_BYTES + 1)
    data = prepare_catalogue(source, expected_sha256=args.source_sha256, tokenizer=UTF16Tokenizer())
    return {"schema": "lab.batch-preview/v1", "experiment_id": recipe["experiment_id"],
            "training_launched": False, "evidence": "input_replay_only", "schedule": schedule,
            **_replay(data, schedule, config)}
