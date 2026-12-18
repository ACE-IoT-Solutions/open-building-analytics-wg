"""Current-source correspondence for the closed source-SQL manufacturer projection."""

import hashlib
from pathlib import Path

ROOTS = (
    "schedule_runtime",
    "economizer",
    "reset_trim",
    "source_batch",
    "source_clock",
    "source_numeric",
    "source_transport",
)
CONTROLS = (
    "spec/rule-card.schema.json",
    "scripts/source_sql_custody.py",
    "scripts/source_sql_schema.py",
    "docs/plans/source-sql-admission-20261218/_generated/schema-before.json.gz",
    "docs/plans/source-sql-admission-20261218/_generated/schema-proposed.json.gz",
    "LICENSE",
    "packages/sql/source_layout.py",
    "packages/sql/source_artifact.py",
    "packages/sql/source_init.py",
    "packages/sql/source-pyproject.toml",
    "packages/sql/tools/produce_source_artifact.py",
    "packages/sql/tools/source_projection.py",
    *(
        "packages/sql/harness/" + name + ".py"
        for name in (
            "source_artifact",
            "source_native",
            "source_cases",
            "source_installed",
            "source_inputs",
            "source_producer",
            "catalog",
            "catalog_constants",
            "run",
        )
    ),
)
WITNESSES = "docs/plans/source-sql-admission-20261218/_generated"
SLUGS = (
    "sched-1",
    "sched-247",
    "sched-motor-offhrs",
    "short-cycle",
    "reset-1",
    "trim-1",
    *("econ-" + str(i) for i in range(1, 7)),
)
PARAMETERS = "docs/evidence/openfdd-schedule-runtime-source-contract-20261215/parameters"
POLICY = (
    "packages/python/src/open_building_analytics/schedule_runtime/protocol/message-policy-v2.json"
)


def required_paths(root):
    """Closed source projection, including exact documentation relocation choice."""
    root = Path(root)
    result = set(CONTROLS)
    result.add(WITNESSES + "/proposal.json")
    for name in ROOTS:
        for path in (root / "packages/sql" / name).rglob("*"):
            if path.is_symlink():
                raise ValueError("Source SQL source contains symlink")
            if path.is_file() and "__pycache__" not in path.parts:
                result.add(path.relative_to(root).as_posix())
    for slug in SLUGS:
        card = "rules/openfdd/" + slug + "/card.yaml"
        result.add(card)
        result.update(WITNESSES + "/" + lane + "/" + card for lane in ("before", "after"))
    result.update(PARAMETERS + "/" + slug + ".json" for slug in SLUGS[:4])
    result.add(POLICY)
    result.add("conformance/schedule_runtime_authority.json")
    result.update(
        "packages/sql/unitary_fcu/primitives/" + name
        for name in (
            "duckdb.sql",
            "postgres-parts.sql",
            "postgres-underflow.sql",
            "postgres-overflow.sql",
            "postgres-operations.sql",
            "README.md",
        )
    )
    return result


def verify(root, projection):
    root = Path(root)
    if set(projection["sourceFiles"]) != required_paths(root):
        raise ValueError("Current source SQL projection membership differs")
    for relative, expected in projection["sourceFiles"].items():
        path = root / relative
        if path.is_symlink() or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError("Current source SQL projection bytes differ: " + relative)
    # Whole original authority validation is a separate pre-execution gate, not a
    # candidate-derived expected or an input/output digest cycle.
    from packages.sql.harness.source_cases import validate_authorities

    validate_authorities(root)
