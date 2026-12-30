"""Numerical checks and single-turn chat with the random 300M CPU reference."""
from hashlib import sha256
import json
import math
from pathlib import Path

TOKENIZER_SHA256 = "dc9fbd3ab49ca83dd28d3d1ae1adf57239c58c61d840e64a77e4f989c3338bb6"


def chat_options(chat):
    chat.add_argument("--user", required=True)
    chat.add_argument("--system")
    chat.add_argument("--max-new-tokens", type=int, default=1)
    chat.add_argument("--temperature", type=float, default=0.0)
    chat.add_argument("--top-k", type=int)
    chat.add_argument("--top-p", type=float, default=1.0)
    chat.add_argument("--sampling-seed", type=int, default=42)


def add_commands(sub):
    group = sub.add_parser("initial", help="Exercise random initial weights on CPU, without training")
    commands = group.add_subparsers(dest="action", required=True)
    chat = commands.add_parser("chat", help="Generate one answer from the fixed assistant prefix")
    chat_options(chat)
    loss = commands.add_parser("loss", help="Score every edge of the verified validation split")
    loss.add_argument("--data-dir", type=Path, required=True)
    loss.add_argument("--manifest-sha256", required=True)
    sft = commands.add_parser("sft", help="Score the approved synthetic SFT view at initialization")
    sft.add_argument("--data-dir", type=Path, required=True)
    sft.add_argument("--receipt-sha256", required=True)
    sft.add_argument("--block-size", type=int, default=128)
    for action in (chat, loss, sft):
        action.add_argument("--model-seed", type=int, default=23)


def chat_response(model, tokenizer, args):
    from model_architectures.generation import generate
    from model_posttraining.chat import TEMPLATE, format_prompt
    from model_tokenizers.continuation import allowed_answer_ids

    limit = args.max_new_tokens
    if not 1 <= limit < 2048:
        raise ValueError("answer must leave space for the prompt")
    prefix = format_prompt(args.user, system=args.system, tokenizer=tokenizer,
                           tokenizer_sha256=TOKENIZER_SHA256, max_tokens=2048-limit)
    stop = tokenizer.inspect()["special_ids"]["end"]

    def policy(full):
        new = full[len(prefix):]
        return allowed_answer_ids(new, remaining=limit-len(new))

    output = generate(model, prefix, max_new_tokens=limit, temperature=args.temperature,
                      top_k=args.top_k, top_p=args.top_p, seed=args.sampling_seed,
                      stop_ids=(stop,), token_policy=policy)
    ids = output["token_ids"]
    text = tokenizer.decode(ids[:-1] if ids[-1] == stop else ids)
    return {"template": TEMPLATE, "generation": output, "text": text,
            "prompt_sha256": sha256(json.dumps(prefix, separators=(",", ":")).encode()).hexdigest()}


def _validation(tokenizer, args):
    from model_data.reference import load_reference
    from model_pretraining.reference import packed_targets

    data = load_reference(args.data_dir, expected_sha256=args.manifest_sha256, tokenizer=tokenizer)
    info = data.manifest["splits"]["validation"]
    vocab = tokenizer.inspect()["special_ids"]
    blocks = []
    for line in data.files[info["manifest"]].splitlines():
        content = json.loads(data.files[json.loads(line)["path"]])
        tokens = content["tokens"]
        labels = packed_targets(tokens, eos_id=vocab["end"], pad_id=vocab["pad"])
        n = labels["non_padding_tokens"]
        blocks.append((tokens[:n], labels["labels"][:n]))
    return {"manifest_sha256": args.manifest_sha256, "split": "validation",
            "documents": info["records"]}, blocks


def _sft(torch, tokenizer, args):
    from data_feedback.training import verify_receipt
    from model_architectures.torch_dense import packed_layout
    import model_data
    from model_posttraining.chat import iter_sft_batches

    receipt = verify_receipt(args.data_dir, expected_sha256=args.receipt_sha256)
    view = receipt["views"]["sft"]
    with (args.data_dir / "sft.jsonl").open("rb") as stream:
        raw = stream.read(16 * 1024 * 1024 + 1)
    batches = iter_sft_batches(raw, expected_sha256=view["sha256"], expected_count=view["count"],
                               tokenizer=tokenizer, tokenizer_sha256=TOKENIZER_SHA256,
                               packing=model_data, block_size=args.block_size, examples_per_batch=8)
    reports, blocks = [], []
    special = tokenizer.inspect()["special_ids"]
    for batch in batches:
        reports.append(batch.report)
        for block in batch.layout.blocks:
            inputs = torch.tensor([block.token_ids], device="cpu", dtype=torch.long)
            positions, allowed, valid = packed_layout(torch, inputs, eos_id=special["end"],
                                                     pad_id=special["pad"], chat_bos_id=special["bos"])
            if (tuple(positions[0].tolist()) != block.position_ids
                    or tuple(map(tuple, allowed[0, 0].tolist())) != block.attention_mask):
                raise ValueError("chat visibility or positions differ from the audited packing layout")
            n = int(valid.sum().item())
            labels = [None if i == model_data.IGNORE_TARGET else i for i in block.targets[:n]]
            blocks.append((block.token_ids[:n], labels))
    return {"receipt_sha256": args.receipt_sha256, "split": "train", "view": "sft",
            "batches": reports}, blocks


def run(args):
    import torch
    from model_architectures.tiled import TiledReference
    from model_tokenizers.utf16 import UTF16Tokenizer, load_artifact

    tokenizer = load_artifact(UTF16Tokenizer().artifact_bytes(), expected_sha256=TOKENIZER_SHA256)
    model = TiledReference(torch, seed=args.model_seed, tokenizer_sha256=TOKENIZER_SHA256)
    identity = {"schema": "lab.initial/v1", "model": "lab-300m", "model_seed": args.model_seed,
                "initialization_sha256": sha256(model.initialization()).hexdigest(),
                "tokenizer_sha256": TOKENIZER_SHA256, "runtime": str(torch.__version__),
                "device": "cpu", "precision": "float64", "weights": "random_initialization",
                "optimizer_updates": 0, "action": args.action}
    if args.action == "chat":
        return {**identity, **chat_response(model, tokenizer, args)}

    from model_pretraining.tiled_loss import tiled_loss

    is_chat = args.action == "sft"
    meta, blocks = _sft(torch, tokenizer, args) if is_chat else _validation(tokenizer, args)
    special = tokenizer.inspect()["special_ids"]
    results = []
    for tokens, labels in blocks:
        tiles = model.logit_tiles(tokens, eos_id=special["end"], pad_id=special["pad"],
                                  chat_bos_id=special["bos"] if is_chat else None)
        results.append(tiled_loss(torch, tiles, labels))
    total = math.fsum(item["loss_sum"] for item in results)
    count = sum(item["count"] for item in results)
    if not count:
        raise ValueError("no supervised targets")
    return {**identity, **meta, "blocks": len(blocks), "targets": count, "nats": total,
            "nats_per_target": total / count, "tokens": sum(len(ids) for ids, _ in blocks)}
