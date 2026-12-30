"""Check full graph dimensions and local loss derivatives. No optimizer step or model run."""
import json
import math
from pathlib import Path

import torch

from model_architectures.family import manifest
from model_architectures.torch_dense import build_dense, packed_layout
from model_pretraining.dense_step import DenseSteps, loss_sum, validate_graph
from model_pretraining.reference import packed_targets
from model_pretraining import RunConfig
from model_tokenizers.utf16 import UTF16Tokenizer


def main():
    recipe = json.loads((Path(__file__).resolve().parents[2] /
                        "configs/experiments/lab_300m_pretrain_smoke.json").read_bytes())
    graph = manifest("lab-300m")
    pin = UTF16Tokenizer().inspect()["artifact_sha256"]
    model = build_dense(torch, seed=23, tokenizer_sha256=pin, device="meta")
    count = validate_graph(torch, model, graph, seed=23, tokenizer_sha256=pin)
    if count != 300459008:
        raise ValueError("unexpected tied parameter count")
    ids = torch.empty((1, 512), device="meta", dtype=torch.long)
    objective = loss_sum(torch, model(ids), ids)
    objective.backward()
    if any(p.grad is None or p.grad.shape != p.shape for p in model.parameters()):
        raise ValueError("missing derivative path")

    options = dict(recipe=recipe, manifest=graph, config=RunConfig(batch_size=1, accumulation_steps=16,
                   model_seed=23, total_updates=128), tokenizer_sha256=pin, dataset_sha256="b"*64,
                   eos_id=3, pad_id=4)
    for available, reason in [(0, "insufficient memory"), (10**12, "shape graph only")]:
        try:
            DenseSteps(torch, model, **options, memory=dict(available_bytes=available,
                       activation_bytes=1, temporary_bytes=1, checkpoint_buffer_bytes=1))
        except ValueError as exc:
            if reason not in str(exc):
                raise
        else:
            raise ValueError("unexpected update capability")

    # CPU tensors here are logits for a single authored row, with no weight allocation.
    tokens = [6, 65, 3, 6, 66, 3, 4]
    labels = packed_targets(tokens, eos_id=3, pad_id=4)
    positions, mask, valid = packed_layout(torch, torch.tensor([tokens]), eos_id=3, pad_id=4)
    for i, start in enumerate(labels["attention_starts"]):
        expected = [start is not None and start <= j <= i for j in range(len(tokens))]
        if (mask[0, 0, i].tolist() != expected or valid[0, i].item() != (start is not None)
                or positions[0, i].item() != (labels["positions"][i] or 0)):
            raise ValueError("trainer labels and visibility differ")
    logits = torch.zeros((1, len(tokens), 65536), requires_grad=True, dtype=torch.float64)
    targets = torch.tensor([[-100 if v is None else v for v in labels["labels"]]])
    loss = loss_sum(torch, logits, targets)
    loss.backward()
    if not math.isclose(loss.item(), 4 * math.log(65536)):
        raise ValueError("wrong denominator")
    for i, target in enumerate(labels["labels"]):
        gradient = logits.grad[0, i]
        if target is None:
            if torch.count_nonzero(gradient):
                raise ValueError("gradient across document boundary")
        elif not math.isclose(gradient[target].item(), 1/65536 - 1):
            raise ValueError("incorrect label shift")
    print(json.dumps({"runtime": str(torch.__version__), "meta_parameters": count,
                      "cpu_supervised_edges": 4, "optimizer_updates": 0}))


if __name__ == "__main__":
    main()
