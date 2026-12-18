"""Exact whole-schema AIRCx SQL proposal and authenticated inverse; no live application."""

from copy import deepcopy
import gzip
import hashlib
import json
from pathlib import Path

from scripts.aircx_sql_custody import IDS, NAMES, NOTES, PLAN, query_path

EVIDENCE = PLAN / "schema"
BEFORE = "aa966d1f252f928b8c4243ee23ec6ca50e187ce0e7e4bcb40b817ce92bcd8e26"
AFTER = "2fb1e38212ea69d99fdfe5e312a523f64f680b97f80378c30b8efefb36f457b3"


def canonical(document):
    return hashlib.sha256(
        json.dumps(document, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()
    ).hexdigest()


def proposed_schema(document):
    if canonical(document) != BEFORE:
        raise ValueError("AIRCx SQL requires the exact reviewed whole pre-schema")
    result = deepcopy(document)
    branch = result["allOf"][0]["else"]["else"]["else"]["then"]
    target = branch["properties"]["implementations"]["properties"]
    if target["sql"] != {
        "properties": {"status": {"const": "not_implemented"}, "path": {"type": "null"}}
    }:
        raise ValueError("AIRCx original SQL alternative differs")
    target["sql"] = {
        "oneOf": [
            {
                "properties": {"status": {"const": "not_implemented"}, "path": {"type": "null"}},
                "required": ["status", "path"],
            },
            {
                "properties": {
                    "status": {"const": "implemented"},
                    "path": {"enum": [query_path(name) for name in NAMES]},
                    "expressible": {"const": True},
                    "reason": {"type": "null"},
                    "notes": {"const": NOTES},
                },
                "required": ["status", "path", "expressible", "reason", "notes"],
            },
        ]
    }
    pairs = [
        {
            "if": {"properties": {"id": {"const": "aircx." + name}}, "required": ["id"]},
            "then": {
                "properties": {
                    "implementations": {
                        "properties": {
                            "sql": {"properties": {"path": {"enum": [None, query_path(name)]}}}
                        }
                    }
                }
            },
        }
        for name in NAMES
    ]
    branch["allOf"] = deepcopy(pairs)
    result["allOf"].append(
        {
            "if": {
                "properties": {
                    "implementations": {
                        "properties": {
                            "sql": {
                                "properties": {
                                    "path": {"type": "string", "pattern": "^packages/sql/aircx/"}
                                },
                                "required": ["path"],
                            }
                        },
                        "required": ["sql"],
                    }
                },
                "required": ["implementations"],
            },
            "then": {
                "properties": {
                    "id": {"enum": sorted(IDS)},
                    "family": {"const": "aircx"},
                    "pipeline": {"required": ["aircx"]},
                    "implementations": {"properties": {"sql": target["sql"]}},
                },
                "required": ["id", "family", "pipeline"],
                "allOf": pairs,
            },
        }
    )
    return result


def before_aircx_sql_schema(document):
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
        raise ValueError("AIRCx SQL whole-schema custody differs")
    return before
