"""Check the random CPU model on public, authored component fixtures. No updates."""
import argparse
from hashlib import sha256
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory

from check import check, cli
from data_feedback.io import read
from data_feedback.training import materialize
from model_architectures.tiled import TiledReference
from model_data.reference import prepare_reference, write_reference
from model_posttraining.chat import format_prompt
from model_tokenizers.utf16 import UTF16Tokenizer
import torch

SOURCE = "b8ff93ad6de7e3ef335170fd26586af7426b17f1334155a564d7af1b4ea5d875"
TRAIN = "d9d8b161fdc91234610dce79818201bb4267fc10fc1ef8e86dfa048e531be021"


def check_initial(directory, source, training_manifest):
    tokenizer = UTF16Tokenizer()
    data = prepare_reference(source.read_bytes(), expected_sha256=SOURCE, tokenizer=tokenizer)
    packed = directory / "packed"
    pin = write_reference(data, packed)
    views = directory / "views"
    materialize(read(training_manifest), root=training_manifest.parent, directory=views,
                seed=42, revision="fixture-v1")
    check(sha256((views / "receipt.json").read_bytes()).hexdigest() == TRAIN, "unexpected SFT fixture")
    cli("initial", "sft", "--data-dir", views, "--receipt-sha256", "0"*64, error="digest_mismatch")
    cli("initial", "loss", "--data-dir", packed, "--manifest-sha256", "0"*64, error="SHA-256")
    cli("initial", "chat", "--user", "a", "--max-new-tokens", 2047, error="context")
    cli("initial", "chat", "--user", "a", "--temperature", "nan", error="finite")
    loss = cli("initial", "loss", "--data-dir", packed, "--manifest-sha256", pin)
    check((loss["tokens"], loss["targets"], loss["documents"]) == (121, 120, 1),
          "unexpected validation coverage")
    sft = cli("initial", "sft", "--data-dir", views, "--receipt-sha256", TRAIN)
    check((sft["tokens"], sft["targets"], sft["batches"][0]["padding"]) == (69, 1, 59),
          "assistant target coverage")
    chat = cli("initial", "chat", "--user", "A", "--max-new-tokens", 2)
    check(chat["template"] == sft["batches"][0]["template"], "different templates")
    ids = chat["generation"]["token_ids"]
    check(tokenizer.encode(chat["text"]) == tuple(ids[:-1] if ids[-1] == 3 else ids),
          "generation did not round trip")
    check(len({result["initialization_sha256"] for result in (loss, sft, chat)}) == 1, "model changed")
    check(all(result["optimizer_updates"] == 0 for result in (loss, sft, chat)), "unexpected training")

    # Independent loss calculation using only the open prefix, without the answer or padding.
    user, answer = json.loads((views / "sft.jsonl").read_bytes())["messages"]
    binding = {"tokenizer_sha256": sft["tokenizer_sha256"]}
    prefix = format_prompt(user["content"], tokenizer=tokenizer, **binding)
    target, = tokenizer.encode(answer["content"])
    decoder = TiledReference(torch, seed=sft["model_seed"], **binding).decoder()
    decoder.extend(prefix[:3])
    logits = decoder.extend(prefix[3:])
    high = max(logits)
    expected = high - logits[target] + math.log(math.fsum(math.exp(x-high) for x in logits))
    check(math.isclose(sft["nats"], expected, rel_tol=0, abs_tol=1e-10), "prefix loss disagrees")
    return {"loss": loss, "sft": sft, "chat": chat, "prefix_absolute_error": abs(expected-sft["nats"])}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--training-manifest", type=Path, required=True)
    args = parser.parse_args()
    torch.set_num_threads(1)
    with TemporaryDirectory(prefix="lab-initial-") as work:
        result = check_initial(Path(work), args.source, args.training_manifest)
    check(not Path(work).exists(), "temporary resource teardown")
    print(json.dumps(result, indent=2))
