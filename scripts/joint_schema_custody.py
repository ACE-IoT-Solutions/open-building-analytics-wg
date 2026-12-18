"""Invert only the exact jointly reviewed R17/APAR schema document."""

from copy import deepcopy
import hashlib
import json
from pathlib import Path

from scripts.chilled_water.schema_migration import canonical
from scripts.r_screening_admission import before_schema as before_r_screening
from scripts.cw_primary.custody import before_primary_cw
from scripts.cw_primary.symbol_custody import before_symbol_isolation
from scripts.r12_schema_admission import before_r12_schema
from scripts.apar_sql_schema import before_apar_sql_schema
from scripts.vpacc_sql_schema import before_vpacc_sql_schema
from scripts.aircx_sql_schema import before_aircx_sql_schema
from scripts.source_sql_schema import before_source_sql_schema

EVIDENCE = Path("docs/evidence/joint-r17-apar-schema-chw-recut-20261217/_generated")
RAW_BEFORE = "defbe0c8a5580782f86aaab792b3b5d1ceca36ecb27de2fbee8e780ea9c3ce0f"
CANON_AFTER = "390e00d3cd2020f606dc0ea8682cfe07c21e2d1bbc958fa263f7eb183e4391dd"
RAW_AFTER = "d419186d959312bcdbd6c86923f5c6adf7cbdd6de46f8c050825265f8f85196d"


def witness(name, expected):
    body = (Path(__file__).resolve().parents[1] / EVIDENCE / "witnesses" / name).read_bytes()
    if hashlib.sha256(body).hexdigest() != expected:
        raise ValueError("Joint schema witness drift")
    return json.loads(body)


def before_joint_schema(document):
    from scripts.utility_si_schema import before_utility_si_schema

    document = before_utility_si_schema(document)
    """Unknown full-document changes stay untouched and fail historical custody."""
    result = before_symbol_isolation(before_aircx_sql_schema(before_source_sql_schema(document)))
    result = before_r_screening(
        before_primary_cw(
            before_r12_schema(before_apar_sql_schema(before_vpacc_sql_schema(result)))
        )
    )
    if canonical(result) != CANON_AFTER:
        return result
    after = witness("rule-card-proposed.json", RAW_AFTER)
    before = witness("rule-card-before.json", RAW_BEFORE)
    reverse = result["allOf"].pop()
    if reverse != after["allOf"][-1]:
        raise ValueError("Joint schema reverse-path guard differs")
    r = result["allOf"][0]["else"]["else"]["then"]["properties"]["implementations"]["properties"]
    old_r = before["allOf"][0]["else"]["else"]["then"]["properties"]["implementations"][
        "properties"
    ]
    r["r"] = deepcopy(old_r["r"])
    apar = result["allOf"][0]["else"]["else"]["else"]["allOf"][1]["then"]["allOf"][0]
    del apar["then"]["properties"]["implementations"]
    if result != before or canonical(result) != canonical(before):
        raise ValueError("Joint schema changed an unrelated historical branch")
    return result
