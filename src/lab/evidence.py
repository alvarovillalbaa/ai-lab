"""Optional application instrumentation through the existing Open Evals SDK."""
from __future__ import annotations

from datetime import datetime, timezone

from experiment_kit import validate_record


def _trace_instant(value: object) -> datetime:
    if not isinstance(value, str):
        raise ValueError("execution timestamp must be a string")
    timestamp = datetime.fromisoformat(value)
    if timestamp.tzinfo is None:
        raise ValueError("execution timestamp requires an explicit UTC offset")
    try:
        return timestamp.astimezone(timezone.utc)
    except OverflowError as error:
        raise ValueError("execution timestamp cannot be represented in UTC") from error


def submit_execution_evidence(result: dict, *, endpoint: str, api_key: str) -> int:
    if not endpoint or not api_key:
        raise ValueError("explicit service endpoint and project key are required")
    if (not isinstance(result, dict) or result.get("source") != "authored_fixture"
            or type(result.get("schema_version")) is not int or result["schema_version"] != 1):
        raise ValueError("expected an actual Lab CPU smoke result")
    record = result.get("record")
    issues = validate_record(record)
    if issues:
        raise ValueError("invalid Lab experiment record. " + ". ".join(issues))
    if result.get("execution_id") != record["experiment_id"]:
        raise ValueError("execution ID does not match the experiment record")
    for field in ("input", "output", "declared_composition"):
        if not isinstance(result.get(field), dict):
            raise ValueError(f"execution {field} must be an object")
    start, end = (_trace_instant(result.get(field)) for field in ("started_at", "ended_at"))
    if end < start:
        raise ValueError("execution ends before it starts")
    started, ended = (instant.isoformat().removesuffix("+00:00") + "Z" for instant in (start, end))

    from open_evals_sdk import OpenEvalsPythonClient

    payload = {"traceId": record["experiment_id"], "startedAt": started, "endedAt": ended, "status": "completed",
               "input": result["input"], "output": result["output"],
               "metadata": {"source": result["source"], "code_ref": record["code_ref"],
                            "declared_composition": result["declared_composition"]}}
    return OpenEvalsPythonClient(endpoint=endpoint, api_key=api_key).submit_trace(payload)
