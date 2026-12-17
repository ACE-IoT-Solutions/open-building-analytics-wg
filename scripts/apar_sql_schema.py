"""Add/invert only the exact proposed APAR SQL schema after the R12 proposal."""

from copy import deepcopy
import gzip
import hashlib
import json
from pathlib import Path

from scripts.apar_sql_custody import IDS, NOTES, query_path

EVIDENCE = Path("docs/evidence/apar-sql-production-source-20261217/_generated/schema")
BEFORE = "034a650ea32d868d38a9a79c31d38b2f71a1ad58c665ad7a08c1b6b2821c9c23"
AFTER = "dd413d1c5a2167ea5fb458d6da7720ee9340e7474468164ec1afe4f102a0fe75"


def canonical(document):
    return hashlib.sha256(
        json.dumps(document, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()
    ).hexdigest()


def proposed_schema(document):
    result = deepcopy(document)
    branch = result["allOf"][0]["else"]["else"]["else"]["else"]["allOf"][1]["then"]["allOf"][0][
        "then"
    ]
    properties = branch["properties"]["implementations"]["properties"]
    if "sql" in properties:
        raise ValueError("APAR SQL schema alternative already exists")
    paths = [query_path(n) for n in range(1, 29)]
    properties["sql"] = {
        "oneOf": [
            {
                "properties": {"status": {"const": "not_implemented"}, "path": {"type": "null"}},
                "required": ["status", "path"],
            },
            {
                "properties": {
                    "status": {"enum": ["implemented", "verified"]},
                    "path": {"enum": paths},
                    "expressible": {"const": True},
                    "reason": {"type": "null"},
                    "notes": {"const": NOTES},
                },
                "required": ["status", "path", "expressible", "reason", "notes"],
            },
        ]
    }
    result["allOf"].append(
        {
            "if": {
                "properties": {
                    "implementations": {
                        "properties": {
                            "sql": {"properties": {"path": {"enum": paths}}, "required": ["path"]}
                        },
                        "required": ["sql"],
                    }
                },
                "required": ["implementations"],
            },
            "then": {
                "properties": {
                    "id": {"enum": sorted(IDS)},
                    "family": {"const": "apar"},
                    "pipeline": {"required": ["apar"]},
                },
                "required": ["id", "family", "pipeline"],
                "allOf": [
                    {
                        "if": {
                            "properties": {"id": {"const": f"apar.r{n:02}"}},
                            "required": ["id"],
                        },
                        "then": {
                            "properties": {
                                "implementations": {
                                    "properties": {
                                        "sql": {"properties": {"path": {"const": query_path(n)}}}
                                    }
                                }
                            }
                        },
                    }
                    for n in range(1, 29)
                ],
            },
        }
    )
    return result


def before_apar_sql_schema(document):
    if canonical(document) != AFTER:
        return deepcopy(document)
    root = Path(__file__).resolve().parents[1]
    before = json.loads(gzip.decompress((root / EVIDENCE / "before.json.gz").read_bytes()))
    after = json.loads(gzip.decompress((root / EVIDENCE / "proposed.json.gz").read_bytes()))
    if (
        canonical(before) != BEFORE
        or canonical(after) != AFTER
        or proposed_schema(before) != document
        or after != document
    ):
        raise ValueError("APAR SQL whole-schema custody differs")
    return before
