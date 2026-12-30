"""T2. Rehearse source denial, paired adapter proposals and withdrawal. No dispatch."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]
RECIPE = ROOT / "recipes/sovereign-v4.json"
LOCK = ROOT / "docs/results/2026/12-30/adapter-inputs.json"


def check(condition, message):
    if not condition:
        raise ValueError(message)


def pinned(path, expected):
    data = path.read_bytes()
    check(sha256(data).hexdigest() == expected, f"changed input: {path.name}")
    return data


def refused(reason, operation, *args, **kwargs):
    try:
        operation(*args, **kwargs)
    except ValueError as exc:
        check(str(exc) == reason, f"expected {reason}, received {exc}")
        return
    raise ValueError(f"missing rejection: {reason}")


def quarantine(corpus, expected, root):
    """Exercise only source admission. No candidate conversion or invented reviews."""
    from data_feedback.training import materialize

    edition = json.loads(pinned(corpus / "manifiesto.json", expected))
    check(edition["status"] == "candidate", "unexpected edition")
    results = {}
    for view in ("sft", "pref", "cpt"):
        name = f"{view}.jsonl"
        descriptor = edition["views"][name]
        rows = [json.loads(line) for line in
                pinned(corpus / name, descriptor["sha256"]).splitlines()]
        uses = rows[0]["allowed_uses"]
        check(len(rows) == descriptor["rows"] and "train" not in uses and
              all(r["view"] == view and r["status"] == "candidate" and
                  r["generator"] == edition["version"] and r["split_group"] == edition["split_group"]
                  and r["allowed_uses"] == uses for r in rows), "candidate policy changed")
        results[view] = {"rows": len(rows), "admitted": 0}
        if view == "cpt":
            results[view]["reason"] = "outside_training_views_v1"
            continue
        source = dict(source_id=edition["split_group"], source_version=edition["version"],
                      source_url="urn:sha256:" + descriptor["sha256"], path=name,
                      sha256=descriptor["sha256"], sensitivity="synthetic_only",
                      acquisition_method="local synthetic generator", acquired_at=None,
                      license_ref=None, retention_policy="local verification",
                      rights=dict(status="unconfirmed", basis="candidate metadata",
                                  allowed_uses=uses, redistribution="unconfirmed"))
        manifest = dict(schema="data-feedback.tasks/v1", sources=[source],
                        near_threshold=0.8, exposures={})
        destination = root / view
        refused("unapproved_source", materialize, manifest, root=corpus,
                directory=destination, seed=42, revision=edition["version"])
        check(not destination.exists(), "denied view was written")
        results[view]["reason"] = "unapproved_source"
    return results


def fixture(directory, root, lock):
    """Separate the arithmetic demonstration from the unaffected preference row."""
    from data_feedback.io import digest, write
    from data_feedback.training import materialize, verify_receipt

    manifest = json.loads(pinned(directory / "manifest.json", lock["fixture_sha256"]))
    source, = manifest["sources"]
    tasks = json.loads(pinned(directory / source["path"], source["sha256"]))["records"]
    manifest["sources"] = []
    for name in ("sum", "other"):
        rows = [row for row in tasks if (row["record_id"] == "sum") == (name == "sum")]
        part = {"records": rows}
        path = f"{name}.json"
        write(root / path, part)
        manifest["sources"].append(dict(source, path=path, sha256=digest(part),
                                        source_id=f"fixture-{name}"))
    release = root / "views"
    receipt = materialize(manifest, root=root, directory=release, seed=42, revision="fixture-v4")
    pin = lock["receipt_sha256"]
    check(verify_receipt(release, expected_sha256=pin) == receipt, "receipt changed")
    return {"receipt": receipt, "receipt_sha256": pin}


def artifact(label):
    return {"uri": f"fixture:{label}", "sha256": sha256(label.encode()).hexdigest()}


def exercise(plan):
    from research_controller import peft

    recipe = plan["recipe"]
    pin = plan["plan_sha256"]
    rows = [dict(plan_sha256=pin, step=i, development_bp=recipe["baseline_bp"] + i,
                 loss=1 / i, checkpoint=artifact(f"{pin}-{i}"), truncated=False,
                 critical=False, cost_microusd=0) for i in range(1, recipe["max_steps"] + 1)]
    clean = peft.review(plan, rows, expected_plan_sha256=pin)
    check(clean["action"] == "review" and clean["best_checkpoint"] == rows[-1]["checkpoint"]
          and clean["rollback"] == recipe["parent"] and clean["executable"] is False,
          "expected review only")
    readback = {k: recipe[k] for k in ("base", "tokenizer", "template", "quantization",
                                      "target_modules", "rank", "precision")}
    readback.update(plan_sha256=pin, checkpoint=rows[-1]["checkpoint"],
                    restored_parent=recipe["parent"])
    pins = dict(expected_plan_sha256=pin, expected_observations_sha256=clean["observations_sha256"])
    digest = peft.verify_reload(plan, rows, readback, **pins)
    refused("reload or rollback mismatch", peft.verify_reload, plan, rows,
            dict(readback, restored_parent=artifact("different-parent")), **pins)

    plateau = [rows[0]] + [dict(row, development_bp=recipe["baseline_bp"]) for row in rows[1:3]]
    for reason, history in (("patience", plateau), ("critical", [dict(rows[0], critical=True)]),
                            ("nonfinite_loss", [dict(rows[0], loss=float("inf"))]),
                            ("truncated", [dict(rows[0], truncated=True)]),
                            ("unknown_cost", [dict(rows[0], cost_microusd=None)])):
        report = peft.review(plan, history, expected_plan_sha256=pin)
        check(report["action"] == "stop" and report["reasons"] == [reason]
              and report["rollback"] == recipe["parent"], f"expected stop for {reason}")
    return digest


def branches(source, recipe):
    from research_controller import peft

    identities = {k: artifact(k) for k in ("base", "tokenizer", "template", "parent", "evaluator")}
    quant = dict(format="nf4", base_sha256=identities["base"]["sha256"],
                 sha256=artifact("nf4")["sha256"])
    results = {}
    for backend in ("tinker", "trl", "fireworks"):
        for adapter in ("lora", "qlora"):
            name = f"{backend}-{adapter}"
            proposal = dict(recipe, **identities, run_id=name, backend=backend, adapter=adapter,
                            source=source, quantization=quant if adapter == "qlora" else None)
            plan = peft.plan(proposal)
            check(plan["executable"] is False and plan["recipe"] == proposal, "unsafe proposal")
            results[name] = dict(plan=plan["plan_sha256"], pair=plan["pair_sha256"],
                                 readback=exercise(plan))
        check(results[f"{backend}-lora"]["pair"] == results[f"{backend}-qlora"]["pair"],
              "mismatched branches")
    check(len({row["plan"] for row in results.values()}) == 6 and
          len({row["pair"] for row in results.values()}) == 3, "unexpected comparison groups")
    return results


def withdraw(root, pin, proposals):
    from data_feedback.training import withdrawal_impact

    registry = [dict(adapter_id=item["plan"], receipt_sha256=pin, view="sft", parents=[])
                for item in proposals.values()]
    direct = [item["adapter_id"] for item in registry]
    registry.extend([dict(adapter_id="child", receipt_sha256=pin, view="pairs", parents=direct[:1]),
                     dict(adapter_id="independent", receipt_sha256=pin, view="pairs", parents=[])])
    views = root / "views"
    args = dict(receipts={pin: views}, adapters=registry)
    impact = withdrawal_impact(["fixture-sum"], **args)
    check(impact["retire_adapters"] == sorted(direct + ["child"]) and
          impact["affected"] == {pin: {"sft": ["sum"]}}, "unexpected withdrawal impact")
    with (views / "sft.jsonl").open("ab") as stream:
        stream.write(b" ")
    refused("digest_mismatch_sft.jsonl", withdrawal_impact, ["fixture-sum"], **args)
    return {"retire": len(impact["retire_adapters"]), "preserve": "independent"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("feedback", "controller", "contracts"):
        parser.add_argument("--" + name, required=True, type=Path)
    scope = parser.add_mutually_exclusive_group(required=True)
    scope.add_argument("--corpus", type=Path)
    scope.add_argument("--fixture-only", action="store_true", help="Skip private corpus checks explicitly")
    args = parser.parse_args()
    lock = json.loads(LOCK.read_bytes())
    pinned(Path(__file__), lock["script_sha256"])
    recipe = json.loads(pinned(RECIPE, lock["recipe_sha256"]))
    with TemporaryDirectory(prefix="lab-adapters-") as directory:
        root = Path(directory)
        # Stage only the exact selected package files. Never import a sibling checkout.
        stage = root / "src"
        for owner, files in lock["sources"].items():
            for name, pin in files.items():
                check(not Path(name).is_absolute() and ".." not in Path(name).parts, "bad source path")
                target = stage / name
                target.parent.mkdir(parents=True, exist_ok=True)
                with target.open("xb") as stream:
                    stream.write(pinned(getattr(args, owner) / "src" / name, pin))
        sys.path.insert(0, str(stage))
        denied = None if args.fixture_only else quarantine(args.corpus, lock["corpus_sha256"], root)
        source = fixture(args.feedback / "fixtures/training", root, lock)
        proposals = branches(source, recipe)
        impact = withdraw(root, source["receipt_sha256"], proposals)
    check(not root.exists(), "staging files remain")
    print(json.dumps(dict(candidates=denied, proposals=proposals, withdrawal=impact,
                          receipt=source["receipt_sha256"]), sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
