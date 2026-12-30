"""Replay a structured FP32 software fixture through the graph and export consumer.

The logical shapes are the complete 300M inventory. Repeated columns keep
the fixture small in RAM. There are no learned parameters or disk artifacts.
"""
from contextlib import nullcontext, redirect_stdout
from hashlib import sha256
import io
import json
from pathlib import Path
import resource
from unittest.mock import patch
import zlib

import torch

from lab.cli import main as cli
from model_architectures.family import manifest
from model_architectures.generation import generate
from model_architectures.tiled import TiledWeights
from model_architectures.torch_dense import build_dense
from model_architectures.weight_tiles import export_weights
from model_tokenizers.utf16 import UTF16Tokenizer

LIMIT = 300459008 * 4
TOLERANCE = 2e-5
TOKENIZER = UTF16Tokenizer().inspect()["artifact_sha256"]
SOURCE = sha256(b"structured-repeated-column-fixture-v1").hexdigest()


class FixtureStorage:
    def __init__(self):
        self.data = {}
        self.length = self.compressed = 0

    def write(self, block):
        encoded = zlib.compress(block, level=1)
        self.compressed += len(encoded)
        if self.compressed > 32 * 1024**2:
            raise ValueError("fixture storage budget exceeded")
        self.data[self.length] = encoded
        self.length += len(block)
        return len(block)

    def read_at(self, offset, size):
        block = zlib.decompress(self.data[offset])
        if len(block) != size:
            raise ValueError("inconsistent read size")
        return block

    def seek(self, offset, whence=0):
        if whence not in (0, 2):
            raise ValueError("unexpected seek")
        self.cursor = (self.length if whence else 0) + offset
        return self.cursor

    def read(self, size):
        block = self.read_at(self.cursor, size)
        self.cursor += size
        return block


def consumer(storage, descriptor, pin):
    # Substitute only the two input streams. Exercise the normal parser, verifier and chat.
    original = Path.open

    def open_input(path, mode="r", *args, **kwargs):
        if mode == "rb" and path == Path("fixture.json"):
            return io.BytesIO(descriptor)
        if mode == "rb" and path == Path("fixture.f32"):
            return nullcontext(storage)
        return original(path, mode, *args, **kwargs)

    for action, extra in (("verify", []), ("chat", ["--user", "A", "--max-new-tokens", "1"])):
        output = io.StringIO()
        with patch.object(Path, "open", open_input), redirect_stdout(output):
            status = cli(["weights", action, "--descriptor", "fixture.json", "--payload", "fixture.f32",
                          "--descriptor-sha256", pin, "--checkpoint-sha256", SOURCE, *extra])
        if status:
            raise ValueError("weight consumer rejected the fixture")
        result = json.loads(output.getvalue())
        if (result["action"] != action or result["payload_bytes"] != LIMIT or result["training_launched"]
                or result["descriptor_sha256"] != pin or result["checkpoint_sha256"] != SOURCE
                or ("generation" in result) != (action == "chat")):
            raise ValueError("incorrect consumer receipt")
    answer = result["generation"]["token_ids"]
    if len(answer) != 1 or UTF16Tokenizer().encode(result["text"]) != tuple(i for i in answer if i != 3):
        raise ValueError("answer did not round-trip")
    return answer


def parameters():
    for index, (name, shape) in enumerate(sorted(manifest("lab-300m")["tensors"].items())):
        rows = shape[0]
        if len(shape) == 1:
            yield name, torch.linspace(0.7, 1.1 + (index % 7) / 10, rows)
        else:
            values = torch.linspace(-0.02, 0.04, rows) if name == "embedding" else (
                torch.linspace(-1., 1.5, rows) * ((index % 7) + 1) * 0.15 / shape[1])
            yield name, values[:, None].expand(*shape)


def rejected(action):
    try:
        action()
    except ValueError:
        return
    raise ValueError("expected altered input to fail")


@torch.no_grad()
def main():
    torch.set_num_threads(1)
    weights = dict(parameters())
    storage = FixtureStorage()
    descriptor = export_weights(torch, weights, storage, tokenizer_sha256=TOKENIZER,
                                checkpoint_sha256=SOURCE, max_bytes=LIMIT)
    if storage.length != LIMIT:
        raise ValueError("export length mismatch")
    pins = dict(tokenizer_sha256=TOKENIZER, checkpoint_sha256=SOURCE,
                expected_sha256=sha256(descriptor).hexdigest())
    for key in pins:
        rejected(lambda: TiledWeights(torch, descriptor, storage.read_at, **{**pins, key: "0" * 64}))
    model = TiledWeights(torch, descriptor, storage.read_at, **pins)
    if not model.verify():
        raise ValueError("failed inventory check")
    graph = build_dense(torch, seed=23, tokenizer_sha256=TOKENIZER, device="meta")
    graph.load_state_dict(weights, assign=True, strict=True)
    if graph.readout is not graph.embedding or graph.embedding.stride(1) != 0:
        raise ValueError("expected a tied expanded embedding")
    prefix = [66, 50000, 39123]
    reference = graph(torch.tensor([prefix]))[0, -1].double()
    logits = torch.tensor(model.forward(prefix), dtype=torch.float64)
    error = (reference - logits).abs().max().item()
    decoder = model.decoder()
    decoder.extend(prefix[:-1])
    cached = torch.tensor(decoder.extend(prefix[-1:]), dtype=torch.float64)
    cache_error = (reference - cached).abs().max().item()
    full = torch.cat([tile[-1] for _, tile in model.logit_tiles(prefix, eos_id=3, pad_id=4)]).double()
    full_error = (reference - full).abs().max().item()
    # Convert the backing columns before expansion to avoid materializing full tensors.
    promoted = {name: (t.double() if t.ndim == 1 else t[:, :1].double().expand(*t.shape))
                for name, t in weights.items()}
    graph.load_state_dict(promoted, assign=True, strict=True)
    control = graph(torch.tensor([prefix]))[0, -1]
    double_model = TiledWeights(torch, descriptor, storage.read_at, dtype=torch.float64, **pins)
    double_logits = torch.tensor(double_model.forward(prefix), dtype=torch.float64)
    same_precision = (control - double_logits).abs().max().item()
    precision_gap = (control - reference).abs().max().item()
    if not same_precision <= 1e-10 or reference.count_nonzero().item() == 0:
        raise ValueError(f"FP64 graph versus tiled logit error {same_precision}")
    generated = generate(model, prefix, max_new_tokens=1)
    if generated["token_ids"] != [reference.argmax().item()]:
        raise ValueError("greedy token mismatch")
    chat = consumer(storage, descriptor, pins["expected_sha256"])
    # A prior successful verify must not mask a later payload substitution.
    storage.data[0] = zlib.compress(bytes(len(zlib.decompress(storage.data[0]))), level=1)
    rejected(lambda: model.forward(prefix))
    print(json.dumps({"scope": "expanded_column_fixture_only", "training_launched": False,
                      "runtime": str(torch.__version__), "device": "cpu",
                      "fp32_max_abs": error, "fp32_tolerance": TOLERANCE,
                      "fp32_full_max_abs": full_error, "fp64_max_abs": same_precision,
                      "fp32_cached_max_abs": cache_error,
                      "fp32_passed": max(error, full_error, cache_error) <= TOLERANCE,
                      "graph_precision_gap": precision_gap, "greedy_id": generated["token_ids"][0],
                      "consumer_chat_ids": chat, "consumer_inputs": "substituted_memory_streams",
                      "logical_bytes": storage.length, "compressed_bytes": storage.compressed,
                      "descriptor_bytes": len(descriptor), "descriptor_sha256": pins["expected_sha256"],
                      "tiles": len(storage.data), "logits": reference.numel(),
                      "peak_rss_native": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}, indent=2))
    if not all(e <= TOLERANCE for e in (error, full_error, cache_error)):
        raise ValueError(f"FP32 versus tiled errors {error}, {full_error}, {cache_error}")


if __name__ == "__main__":
    main()
