"""Ordinary installed twelve-rule producer; independent data decode and full results."""

import hashlib
import json
import os
from pathlib import Path

from packages.sql.harness import source_cases, source_native


class Installed:
    def __init__(self, *, python, evidence, engine, dsn, output):
        if evidence["phase"] != "production" or evidence["driverImports"]:
            raise ValueError("Ordinary producer requires inspected production artifact")
        if engine not in ("postgres", "duckdb"):
            raise ValueError("Unknown source SQL backend")
        self.python, self.evidence, self.engine, self.dsn = python, evidence, engine, dsn
        self.output = Path(output)
        if self.output.exists():
            raise FileExistsError("Refusing prior source SQL producer output")
        self.output.mkdir(parents=True)

    def run_rule(self, root, card, stream, runtime):
        """Stop first mismatch, returning its actual row; caller stops ordinary campaign."""
        results = []
        for case in source_cases.cases(root, card):
            directory = self.output / card["id"] / case["id"]
            actual = source_native.run_case(
                python=self.python,
                rule=card["id"],
                backend=self.engine,
                request_bytes=case["request"],
                directory=directory,
                dsn=self.dsn,
            )
            raw = (directory / "stdout").read_bytes()
            # Complete raw bytes exist on disk before this sidecar and comparisons.
            stream.write(
                json.dumps(
                    {
                        "ruleId": card["id"],
                        "caseId": case["id"],
                        "actual": actual,
                        "requestSha256": hashlib.sha256(case["request"]).hexdigest(),
                        "stdoutSha256": hashlib.sha256(raw).hexdigest(),
                    },
                    ensure_ascii=True,
                    allow_nan=False,
                )
                + "\n"
            )
            stream.flush()
            os.fsync(stream.fileno())
            errors = source_cases.compare(actual, case["expected"], card["id"])
            results.append(
                {
                    "ruleId": card["id"],
                    "caseId": case["id"],
                    "level": 2,
                    "pass": not errors,
                    "differences": errors,
                    "implementationVersion": self.evidence["distributionVersion"],
                    "runtimeVersion": "DuckDB " + self.evidence["versions"]["duckdb"]
                    if self.engine == "duckdb"
                    else runtime,
                }
            )
            if errors:
                break
        return results
