"""Explicit profile runner; public availability gates remain unchanged."""

import argparse
import json
from pathlib import Path
import platform
import math
import subprocess
from typing import Any

from conformance.profiles import (
    MINIMUM_OA,
    CONDENSER_WATER,
    CHILLED_WATER,
    SZVAV,
    membership,
    capability,
    profile_digest,
)
from conformance.unitary_szvav import native_cases, compare


def run(
    root,
    profile_id,
    language,
    *,
    rust_cli=None,
    evaluator=None,
    sql_socket=None,
    sql_port=5432,
    sql_user=None,
    raw_out=None,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    if profile_id == "openfdd-vav2-pandas-16b34032-v1":
        if evaluator is not None:
            raise ValueError("Terminal setback requires its actual installed public DataFrame API")
        from conformance.terminal_setback import run as run_terminal

        return run_terminal(root, language, raw_out=raw_out)
    if profile_id == "oba-zone-comfort-si-pandas-v1":
        if evaluator is not None:
            raise ValueError("Zone requires the actual installed named DataFrame API")
        from conformance.zone_comfort import run as run_zone

        return run_zone(root, language, raw_out=raw_out)
    if profile_id == "oba-utility-si-pg17.12-v1":
        if evaluator is not None:
            raise ValueError("Utility requires its actual installed PG-backed public API")
        from conformance.utility_si import run as run_utility_si

        return run_utility_si(
            root, language, socket=sql_socket, port=sql_port, user=sql_user, raw_out=raw_out
        )
    if profile_id == CONDENSER_WATER:
        if evaluator is not None:
            raise ValueError("CW primary requires its actual native public API")
        from conformance.condenser_water import run as run_cw

        return run_cw(root, language, rust_cli=rust_cli)
    if profile_id == CHILLED_WATER:
        if evaluator is not None:
            raise ValueError("CHW profile requires its actual native public API")
        from conformance.chilled_water import run as run_chw

        return run_chw(root, language, rust_cli=rust_cli)
    if profile_id == MINIMUM_OA:
        if evaluator is not None:
            raise ValueError("OA profile requires its actual native public API")
        from conformance.minimum_oa import run as run_oa

        return run_oa(root, language, rust_cli=rust_cli)
    if language not in {"python", "rust"} or profile_id != SZVAV:
        raise ValueError("Profile language/adapter is not implemented")
    manifest, reference = membership(root, profile_id)
    ids = sorted({r["ruleId"] for r in manifest["cases"]})
    for rule_id in ids:
        path = root / "rules/g36.szvav" / rule_id.rsplit(".", 1)[1] / "card.yaml"
        capability(json.loads(path.read_bytes()), language, profile_id, reference, root)
    if evaluator is None and language == "python":
        from open_building_analytics.unitary_szvav.public import evaluate_request

        evaluator = evaluate_request
    if evaluator is None and rust_cli is None:
        raise ValueError("Rust profile runner requires an explicit built public CLI")
    if language == "python":
        from open_building_analytics import __version__

        implementation_version, runtime_version = __version__, platform.python_version()
    elif rust_cli is not None:
        metadata = subprocess.run(
            [str(rust_cli), "profile-metadata"], text=True, capture_output=True, check=True
        )
        versions = strict_response(metadata.stdout)
        implementation_version = versions["implementationVersion"]
        runtime_version = versions["runtimeVersion"]
        if any(type(v) is not str or not v for v in (implementation_version, runtime_version)):
            raise ValueError(
                "Built Rust CLI metadata must identify implementation/runtime versions"
            )
    else:
        raise ValueError("Rust runner requires built CLI version metadata")
    results, diagnostics = [], []
    for rule_id in ids:
        for case in native_cases(root, rule_id):
            if evaluator is not None:
                actual = evaluator(rule_id, case["request"])
            else:
                # Compact only insignificant JSON whitespace; do not alter literal numbers.
                raw = compact_json(case["request"])
                proc = subprocess.run(
                    [str(rust_cli), "unitary-szvav", "--rule", rule_id],
                    input=raw + "\n",
                    text=True,
                    capture_output=True,
                )
                if len(proc.stdout.splitlines()) != 1:
                    raise ValueError("Rust public profile route refused: " + proc.stderr)
                actual = strict_response(proc.stdout)
            errors = compare(actual, case["expected"])
            results.append(
                dict(
                    ruleId=rule_id,
                    caseId=case["id"],
                    level=2,
                    **{"pass": not errors},
                    differences=errors,
                    implementationVersion=implementation_version,
                    runtimeVersion=runtime_version,
                )
            )
            diagnostics.append(dict(ruleId=rule_id, caseId=case["id"], response=actual))
    return dict(
        schemaVersion="oba-profile-report-v1",
        evaluationProfile=profile_id,
        membershipManifest=reference,
        language=language,
        corpusDigest=profile_digest(root, language, profile_id),
        results=results,
    ), diagnostics


def strict_response(raw):
    """Strict duplicate/constant admission plus binary64 token decoding, retaining -0."""
    from conformance.unitary_fcu import loads

    loads(raw)  # Reject duplicate keys and non-JSON constants before numeric conversion.
    value = json.loads(raw, parse_int=float, parse_float=float)

    def finite(item):
        if type(item) is float and not math.isfinite(item):
            raise ValueError("Nonfinite public response number")
        if type(item) is dict:
            for child in item.values():
                finite(child)
        elif type(item) is list:
            for child in item:
                finite(child)

    finite(value)
    return value


def compact_json(raw):
    """Preserve token bytes, including negative zero and exponent spellings."""
    quoted, escaped, output = False, False, []
    for char in raw:
        if quoted:
            output.append(char)
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                quoted = False
        elif char == '"':
            quoted = True
            output.append(char)
        elif char not in " \t\r\n":
            output.append(char)
    return "".join(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--profile", required=True)
    parser.add_argument("--language", choices=("python", "rust", "sql"), required=True)
    parser.add_argument("--rust-cli", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--diagnostics-out", type=Path)
    parser.add_argument("--sql-socket", type=Path)
    parser.add_argument("--sql-port", type=int, default=5432)
    parser.add_argument("--sql-user")
    parser.add_argument("--raw-out", type=Path)
    args = parser.parse_args()
    report, diagnostics = run(
        args.root,
        args.profile,
        args.language,
        rust_cli=args.rust_cli,
        sql_socket=args.sql_socket,
        sql_port=args.sql_port,
        sql_user=args.sql_user,
        raw_out=args.raw_out,
    )
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2) + "\n")
    if args.diagnostics_out:
        args.diagnostics_out.parent.mkdir(parents=True, exist_ok=True)
        args.diagnostics_out.write_text(json.dumps(diagnostics, indent=2) + "\n")
    return int(any(not r["pass"] for r in report["results"]))


if __name__ == "__main__":
    raise SystemExit(main())
