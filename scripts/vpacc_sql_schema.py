"""Exact proposed SQL3 capability guard/inverse after existing Root0.7 admissions."""

from copy import deepcopy
import gzip
import hashlib
import json
from pathlib import Path

from scripts.vpacc_sql_custody import IDS, NAMES, NOTES, query_path

EVIDENCE = Path("docs/evidence/vpacc-sql-production-source-20261217/_generated/schema")
BEFORE = "dd413d1c5a2167ea5fb458d6da7720ee9340e7474468164ec1afe4f102a0fe75"
AFTER = "b8837b7c5a720301000b1bdab70787e6451a4dadadb8ef5ccd5046b8fa50577a"


def canonical(document):
    return hashlib.sha256(
        json.dumps(document, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()
    ).hexdigest()


def proposed_schema(document):
    if canonical(document) != BEFORE:
        raise ValueError("VPACC SQL requires exact reviewed pre-schema")
    result = deepcopy(document)
    branch = result["allOf"][0]["else"]["else"]["else"]["else"]["allOf"][1]["then"]["allOf"][2][
        "then"
    ]
    target = branch["properties"]["implementations"]["properties"]
    if target["sql"] != {
        "properties": {"status": {"const": "not_implemented"}, "path": {"type": "null"}}
    }:
        raise ValueError("VPACC SQL original alternative differs")
    paths = [query_path(name) for name in NAMES]
    target["sql"] = {
        "oneOf": [
            {
                "properties": {"status": {"const": "not_implemented"}, "path": {"type": "null"}},
                "required": ["status", "path"],
            },
            {
                "properties": {
                    "status": {"const": "implemented"},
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
                    "family": {"const": "vpacc"},
                    "pipeline": {"required": ["vpacc"]},
                },
                "required": ["id", "family", "pipeline"],
                "allOf": [
                    {
                        "if": {
                            "properties": {"id": {"const": "vpacc." + name}},
                            "required": ["id"],
                        },
                        "then": {
                            "properties": {
                                "implementations": {
                                    "properties": {
                                        "sql": {"properties": {"path": {"const": query_path(name)}}}
                                    }
                                }
                            }
                        },
                    }
                    for name in NAMES
                ],
            },
        }
    )
    return result


def before_vpacc_sql_schema(document):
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
        raise ValueError("VPACC SQL whole-schema custody differs")
    return before
