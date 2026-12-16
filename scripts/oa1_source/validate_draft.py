"""Validate isolated OA-1 draft schemas and structural corpus, never an evaluator."""

from copy import deepcopy
import hashlib
import json
from pathlib import Path
from typing import Any, cast

from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource

ROOT = Path(__file__).resolve().parents[2]
DRAFT = ROOT / "docs/evidence/oa1-canonical-contract-draft-20261216"


def main():
    registry = Registry()
    schemas = {}
    for path in (DRAFT / "schemas").glob("*.schema.json"):
        schema = json.loads(path.read_bytes())
        Draft202012Validator.check_schema(schema)
        schema["$id"] = path.as_uri()
        schemas[path.name] = schema
        registry = registry.with_resource(path.as_uri(), Resource.from_contents(schema))
    # jsonschema exposes its runtime validator factory through a Protocol stub.
    validator_factory = cast(Any, Draft202012Validator)
    validators = {
        name: validator_factory(schema, registry=registry, format_checker=FormatChecker())
        for name, schema in schemas.items()
    }
    records = []
    for path in sorted((DRAFT / "_generated/initial-seven").glob("*/*.json")):
        if path.name not in ("request.json", "expected.json"):
            continue
        name = "request.schema.json" if path.name == "request.json" else "response.schema.json"
        errors = list(validators[name].iter_errors(json.loads(path.read_bytes())))
        records.append({"id": path.relative_to(DRAFT).as_posix(), "pass": not errors})
    original = json.loads((DRAFT / "_generated/initial-seven/healthy/request.json").read_bytes())
    request_validator = validators["request.schema.json"]

    def probe(name, change, accepted=False):
        request = deepcopy(original)
        change(request)
        valid = request_validator.is_valid(request)
        records.append(
            {
                "id": name,
                "schemaAccepts": valid,
                "expectedAcceptance": accepted,
                "pass": valid == accepted,
            }
        )

    for label, value in [
        ("Boolean", True),
        ("string", "20"),
        ("object", {}),
        ("array", []),
        ("infinity", float("inf")),
    ]:
        probe(
            "numeric-cell-refuses-" + label,
            lambda r, v=value: r["columns"]["mixed_air_temperature"].__setitem__(0, v),
        )
    probe(
        "NULL-cell-accepted",
        lambda r: r["columns"]["mixed_air_temperature"].__setitem__(0, None),
        True,
    )
    probe("required-column-missing", lambda r: r["columns"].pop("mixed_air_temperature"))
    probe("bound-optional-column-missing", lambda r: r["columns"].pop("supply_fan_command"))
    probe(
        "unbound-with-present-column",
        lambda r: r["binding"]["roles"]["supply_fan_command"].update(column=None),
    )

    def explicit_unbound(request):
        request["binding"]["roles"]["supply_fan_command"]["column"] = None
        request["columns"].pop("supply_fan_command")

    probe("explicit-unbound-accepted", explicit_unbound, True)
    probe(
        "wrong-source-unit",
        lambda r: r["binding"]["roles"]["mixed_air_temperature"].update(sourceUnit="DEG_F"),
    )
    probe("unknown-profile", lambda r: r.update(profileId="fixed-six"))
    probe("unknown-role", lambda r: r["columns"].update(supply_air_temperature=[]))
    probe(
        "legacy-invalid-discarded",
        lambda r: r["parameterization"].update(
            overrides={"require_operational_gate": None, "require_run_proof": 1}
        ),
        True,
    )
    probe(
        "legacy-invalid-survives",
        lambda r: r["parameterization"].update(overrides={"require_operational_gate": None}),
    )
    probe(
        "unknown-tuner", lambda r: r["parameterization"].update(overrides={"confirm_seconds": 900})
    )
    probe("mixed-adapters", lambda r: r["parameterization"].update(values={}))
    probe("naive-clock", lambda r: r["timestampUtc"].__setitem__(0, "2020-01-01T00:00:00"))
    probe(
        "submicrosecond-spelling",
        lambda r: r["timestampUtc"].__setitem__(0, "2020-01-01T00:00:00.0000001Z"),
    )
    oracles = list((DRAFT / "_generated/source-decimal-oracles").glob("*/original.csv"))
    aggregate_count = 0
    empty_count = 0
    for path in oracles:
        expected = json.loads((path.parent / "decimal-expected.json").read_bytes())
        aggregate_count += len(expected["rows"])
        empty_count += not expected["rows"]
    receipt = {
        "scope": "DRAFT structural schema/copy validation only, not scientific conformance",
        "records": records,
        "sourceCases": len(oracles),
        "sourceAggregates": aggregate_count,
        "emptySourceCases": empty_count,
        "originalArchiveSha256": hashlib.sha256(
            (
                ROOT / "docs/evidence/oa1-postgresql-oracle-20261216/_generated/first-probe.tar.gz"
            ).read_bytes()
        ).hexdigest(),
        "unimplementedSemanticChecks": [
            "equal lengths",
            "exact UTC clock normalization/order/uniqueness/domain",
            "equipment identity equality",
            "strict raw JSON/key/UTF8 admission",
            "source diagnostic priority",
            "physical evidence truth",
            "decimal numerical equivalence",
        ],
        "candidateExecuted": False,
    }
    (DRAFT / "_generated/structural-validation.json").write_text(
        json.dumps(receipt, indent=2) + "\n"
    )
    assert len(oracles) == 74 and all(r["pass"] for r in records)
    print(len(records), "checks;", aggregate_count, "aggregates;", empty_count, "empty case")


if __name__ == "__main__":
    main()
