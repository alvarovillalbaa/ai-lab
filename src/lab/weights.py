"""Read a pinned 300M export without importing the trainer or any optimizer state."""
from pathlib import Path

from .initial import TOKENIZER_SHA256, chat_options, chat_response


def add_commands(sub):
    group = sub.add_parser("weights", help="Verify or query a selected local FP32 weight export")
    commands = group.add_subparsers(dest="action", required=True)
    verify = commands.add_parser("verify", help="Check all weight ranges without generating tokens")
    chat = commands.add_parser("chat", help="Generate one answer using the verified export")
    chat_options(chat)
    for action in (verify, chat):
        action.add_argument("--descriptor", type=Path, required=True)
        action.add_argument("--descriptor-sha256", required=True)
        action.add_argument("--checkpoint-sha256", required=True)
        action.add_argument("--payload", type=Path, required=True)


def run(args):
    import torch
    from model_architectures.family import manifest
    from model_architectures.tiled import TiledWeights
    from model_tokenizers.utf16 import UTF16Tokenizer, load_artifact

    tokenizer = load_artifact(UTF16Tokenizer().artifact_bytes(), expected_sha256=TOKENIZER_SHA256)
    with args.descriptor.open("rb") as stream:
        raw = stream.read(1024 * 1024 + 1)
    expected_bytes = 4 * manifest("lab-300m")["parameters"]
    with args.payload.open("rb") as payload:
        if payload.seek(0, 2) != expected_bytes:
            raise ValueError("unexpected FP32 weight payload length")

        def read_at(offset, size):
            payload.seek(offset)
            return payload.read(size)

        model = TiledWeights(torch, raw, read_at, expected_sha256=args.descriptor_sha256,
                             tokenizer_sha256=TOKENIZER_SHA256, checkpoint_sha256=args.checkpoint_sha256)
        model.verify()
        extra = chat_response(model, tokenizer, args) if args.action == "chat" else {}
        if payload.seek(0, 2) != expected_bytes:
            raise ValueError("payload length changed during readback")
    return {"schema": "lab.weights/v1", "model": "lab-300m", "device": "cpu", "precision": "float32",
            "runtime": str(torch.__version__), "action": args.action, "payload_bytes": expected_bytes,
            "tokenizer_sha256": TOKENIZER_SHA256, "checkpoint_sha256": args.checkpoint_sha256,
            "descriptor_sha256": args.descriptor_sha256, "training_launched": False, **extra}
