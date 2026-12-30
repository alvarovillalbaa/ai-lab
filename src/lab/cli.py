"""Lab composition commands; reusable behavior lives in component packages."""
import argparse
import json
import math
import sys
from pathlib import Path

from .program import add_commands, dispatch
from . import batches, initial, tinkerbench, weights


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("JSON object keys must be unique")
        result[key] = value
    return result


def _finite_number(token: str) -> float:
    value = float(token)
    if not math.isfinite(value):
        raise ValueError("JSON numbers must be finite")
    if value == 0.0 and any(digit in "123456789" for digit in token.lower().partition("e")[0]):
        raise ValueError("JSON number underflows to zero")
    return value


def _read_spec(path: Path) -> dict:
    spec = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_unique_object,
                      parse_float=_finite_number, parse_constant=_finite_number)
    if not isinstance(spec, dict):
        raise ValueError("spec must be an object")
    return spec


def main(argv=None):
    parser = argparse.ArgumentParser(prog="llm-lab")
    sub = parser.add_subparsers(dest="command", required=True)
    add_commands(sub)
    initial.add_commands(sub)
    batches.add_commands(sub)
    weights.add_commands(sub)
    tinkerbench.add_commands(sub)
    validate = sub.add_parser("validate")
    validate.add_argument("spec", type=Path)
    validate.add_argument("--profile", choices=("llm", "record"), default="llm")
    sub.add_parser("estimate-cost").add_argument("spec", type=Path)
    verify = sub.add_parser("verify")
    verify.add_argument("request", type=Path)
    verify.add_argument("--checker", choices=("exact_match/v1", "decimal_tolerance/v1"), default="exact_match/v1")
    sub.add_parser("route").add_argument("job_type")
    sub.add_parser("smoke").add_argument("--code-ref", required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == "tinkerbench":
            result = tinkerbench.run(args, _read_spec)
            print(json.dumps(result, sort_keys=True, indent=2, allow_nan=False))
            if args.action == "report" and not result["complete"]:
                return 1
        elif args.command == "batches":
            print(json.dumps(batches.run(args, _read_spec), sort_keys=True, indent=2, allow_nan=False))
        elif args.command in ("initial", "weights"):
            command = initial if args.command == "initial" else weights
            print(json.dumps(command.run(args), sort_keys=True, indent=2, allow_nan=False))
        elif args.command in ("pt", "reference"):
            result = dispatch(args, _read_spec)
            print(json.dumps(result, sort_keys=True, indent=2, allow_nan=False))
        elif args.command == "validate":
            from experiment_kit import validate_record, validate_spec
            spec = _read_spec(args.spec)
            issues = (validate_spec if args.profile == "llm" else validate_record)(spec)
            if issues:
                for issue in issues:
                    print(f"ERROR: {issue}", file=sys.stderr)
                return 1
            print(f"OK: {args.spec}")
        elif args.command == "estimate-cost":
            from experiment_kit import validate_spec
            from compute_economics import estimate_from_spec, format_estimate
            spec = _read_spec(args.spec)
            issues = validate_spec(spec)
            if issues:
                for issue in issues:
                    print(f"ERROR: {issue}", file=sys.stderr)
                return 1
            print(format_estimate(estimate_from_spec(spec)))
        elif args.command == "verify":
            if args.checker == "decimal_tolerance/v1":
                try:
                    from verification_runtime.numeric import main as verify_main
                except ModuleNotFoundError as exc:
                    if exc.name not in ("verification_runtime", "verification_runtime.numeric"):
                        raise
                    print("decimal_tolerance/v1 requires a Verification Runtime build that includes the numeric checker.",
                          file=sys.stderr)
                    return 2
            else:
                from verification_runtime.cli import main as verify_main
            return verify_main([str(args.request)])
        elif args.command == "route":
            from compute_planner import providers_for
            print("\n".join(providers_for(args.job_type)))
        else:
            from .workflow import run_smoke
            print(json.dumps(run_smoke(code_ref=args.code_ref), indent=2))
    except ImportError as exc:
        if args.command in ("pt", "reference", "initial", "batches", "weights"):
            print(f"Required component unavailable: {exc}. See docs/references/program.md.",
                  file=sys.stderr)
            return 2
        profiles = {"estimate-cost": "economics or compute", "route": "planning or compute", "verify": "verification or distillation", "smoke": "compute and distillation"}
        print(f"Missing optional component: {exc.name}. Install Lab's {profiles.get(args.command, 'required')} profile.", file=sys.stderr)
        return 2
    except (OSError, ValueError, KeyError, TypeError, RecursionError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
