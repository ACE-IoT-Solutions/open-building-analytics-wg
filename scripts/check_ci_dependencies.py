"""Reject failed jobs and unexpected skips before producing conformance reports."""

import json
import os
from collections.abc import Mapping

LANGUAGE_JOBS = ("python", "rust", "sql", "r", "axon", "cdl")
REQUIRED_JOBS = ("changes", "cards", "tooling", *LANGUAGE_JOBS)


def failures(needs: Mapping[str, object], event: str) -> list[str]:
    """Only an explicit unchanged decision may excuse a skipped check, on any event."""
    changes = needs.get("changes")
    outputs = changes.get("outputs") if isinstance(changes, dict) else None
    errors: list[str] = []
    for name in REQUIRED_JOBS:
        job = needs.get(name)
        result = job.get("result") if isinstance(job, dict) else None
        unchanged = isinstance(outputs, dict) and outputs.get(name) == "false"
        allowed_skip = name != "changes" and unchanged
        if result != "success" and not (result == "skipped" and allowed_skip):
            errors.append(f"{name}: expected success, got {result!r}")
    return errors


def main() -> int:
    try:
        needs = json.loads(os.environ["OBA_CI_NEEDS"])
        if not isinstance(needs, dict):
            raise ValueError("OBA_CI_NEEDS must be an object")
        errors = failures(needs, os.environ["GITHUB_EVENT_NAME"])
    except (KeyError, ValueError) as exc:
        print(f"Invalid CI dependency context: {exc}")
        return 1
    for error in errors:
        print(error)
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
