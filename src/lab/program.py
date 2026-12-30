"""Compose research components through their public interfaces. No provider dispatch."""
import json
from pathlib import Path


def add_commands(sub):
    reference = sub.add_parser("reference", help="Inspect random-init shapes and training schedules")
    reference.add_argument("recipe", nargs="?", type=Path, help="Omit to inventory the family")
    reference.add_argument("--data-dir", type=Path, help="Pinned Model Data reference bundle")
    reference.add_argument("--manifest-sha256")

    pt = sub.add_parser("pt", help="Plan post-training and exercise the offline controller")
    actions = pt.add_subparsers(dest="action", required=True)
    plan = actions.add_parser("plan")
    plan.add_argument("--recipe", type=Path, required=True, help="Strict JSON, including JSON-form YAML")
    plan.add_argument("--out", type=Path, help="Also write frozen plan to a new file")
    plan.add_argument("--backend", choices=("fixture", "tinker", "trl"))
    plan.add_argument("--method", choices=("sft",))
    plan.add_argument("--adapter", choices=("lora",))
    plan.add_argument("--run-id")
    for option in ("samples", "seed", "max-usd"):
        plan.add_argument(f"--{option}", type=int)
    plan.add_argument("--data-dir", type=Path, help="Verified Data Feedback release")
    plan.add_argument("--receipt-sha256", help="Independent SHA-256 pin for receipt.json")
    run = actions.add_parser("run")
    run.add_argument("--plan", type=Path, required=True)
    run.add_argument("--until", choices=("prepare", "verify", "train", "evaluation"),
                     default="evaluation")
    resume = actions.add_parser("resume")
    resume.add_argument("--run-id", required=True)
    compare = actions.add_parser("compare")
    compare.add_argument("--baseline", required=True)
    compare.add_argument("--candidate", required=True)
    compare.add_argument("--split", choices=("development",), required=True)
    for action in (run, resume, compare):
        action.add_argument("--workspace", type=Path, default=Path("outputs/pt"))
        action.add_argument("--plan-sha256", help="Require a separately retained plan digest")


def check_data(recipe, directory, pin):
    from model_data.reference import load_reference
    from model_tokenizers.utf16 import UTF16Tokenizer
    from model_pretraining.reference import packed_targets

    bundle = load_reference(directory, expected_sha256=pin, tokenizer=UTF16Tokenizer())
    manifest = bundle.manifest
    vocab = manifest["tokenizer"]
    length = recipe["training"]["sequence_length"]
    if (recipe["model"]["vocab_size"] != vocab["vocab_size"] or
            length != manifest["sequence_length"] or
            recipe["data"]["tokenizer"] != "data/tokenizer/tokenizer_v001"):
        raise ValueError("Reference data and model configuration differ")
    stats = {}
    for split, key in (("train", "train_manifest"), ("validation", "val_manifest")):
        info = manifest["splits"][split]
        if recipe["data"][key] != info["manifest"]:
            raise ValueError("Different split manifest")
        observed = eos = labels = 0
        rows = bundle.files[info["manifest"]].splitlines()
        for index, line in enumerate(rows):
            row = json.loads(line)
            tokens = json.loads(bundle.files[row["path"]])["tokens"]
            if len(tokens) != length or row["index"] != index:
                raise ValueError("Invalid packed shape or order")
            layout = packed_targets(tokens, eos_id=vocab["eos_id"], pad_id=vocab["pad_id"])
            observed += layout["non_padding_tokens"]
            eos += layout["eos_targets"]
            labels += sum(token is not None for token in layout["labels"])
        if (not labels or len(rows) != info["shards"] or eos != info["records"]
                or observed != info["non_padding_tokens"]):
            raise ValueError("Packed targets disagree with the release inventory")
        stats[split] = {"non_padding_tokens": observed, "targets": labels, "eos_targets": eos}
    return {"manifest_sha256": pin, "tokenizer_sha256": vocab["sha256"], "splits": stats,
            "single_pass_shortfall": max(0, recipe["training"]["tokens_target"] -
                                          stats["train"]["non_padding_tokens"])}


def reference(recipe, directory=None, pin=None):
    from model_architectures.family import manifest, validate_model

    if (directory is None) != (pin is None) or (directory is not None and recipe is None):
        raise ValueError("Checking data requires a recipe, --data-dir and --manifest-sha256")
    if recipe is None:
        models = {}
        for name in ("lab-300m", "lab-1b", "lab-3b", "lab-7b", "lab-32b"):
            spec = manifest(name)
            models[name] = {key: spec[key] for key in ("parameters", "active_proxy")}
        return {"models": models, "evidence": "shape_arithmetic"}
    from model_pretraining.reference import validate_recipe
    from experiment_kit import validate_spec

    issues = validate_spec(recipe)
    if issues:
        raise ValueError(", ".join(issues))
    shape = validate_model(recipe["model"])
    result = {"experiment_id": recipe["experiment_id"], "evidence": "schedule_only",
              "schedule": validate_recipe(recipe, shape), "training_launched": False}
    if directory is not None:
        result.update(evidence="packed_input_check", data=check_data(recipe, directory, pin))
    return result


def dispatch(args, read):
    if args.command == "reference":
        return reference(read(args.recipe) if args.recipe else None, args.data_dir, args.manifest_sha256)
    from research_controller import pt
    from research_controller.recovery import JournalBusy

    if args.action == "plan":
        recipe = read(args.recipe)
        if (args.data_dir is None) != (args.receipt_sha256 is None):
            raise ValueError("--data-dir and --receipt-sha256 must be supplied together")
        if args.data_dir is not None:
            from data_feedback.training import verify_receipt
            receipt = verify_receipt(args.data_dir, expected_sha256=args.receipt_sha256)
            recipe["source"] = {"receipt": receipt, "receipt_sha256": args.receipt_sha256}
        elif isinstance(recipe.get("source"), dict) and "receipt" in recipe["source"]:
            raise ValueError("Materialized sources require independent --data-dir and --receipt-sha256")
        fields = ("run_id", "backend", "method", "adapter", "samples", "seed", "max_usd")
        frozen = pt.plan(recipe, **{k: vars(args)[k] for k in fields if vars(args)[k] is not None})
        if args.out:
            body = json.dumps(frozen, sort_keys=True, indent=2, allow_nan=False)
            with args.out.open("x", encoding="utf-8") as file:
                file.write(body + "\n")
        return frozen
    try:
        if args.action == "run":
            plan = read(args.plan)
            return pt.run(plan, args.workspace, until=args.until, expected_plan_sha256=args.plan_sha256)
        if args.action == "resume":
            return pt.resume(args.run_id, args.workspace, expected_plan_sha256=args.plan_sha256)
        return pt.compare(args.baseline, args.candidate, args.split, args.workspace,
                          expected_plan_sha256=args.plan_sha256)
    except JournalBusy as exc:
        raise ValueError("Run is busy. Inspect the active writer before resuming.") from exc
