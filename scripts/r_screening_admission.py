"""Construct six qualified R capability additions without changing rule science."""

from copy import deepcopy
import hashlib
import json
from pathlib import Path

PROFILE = "openfdd-ahu-screening-postgres-16b34032-v1"
IMPLEMENTATION = "packages/r/R/screening-engine.R"
EVIDENCE = Path("docs/evidence/r-screening-admission-20261217/_generated")
PROPOSAL_SHA = "a79a425dcb618929f2713b1d9ecc13bedbd27aa1266d686bdfb8406fdf8bac14"
SCHEMA_AFTER = "cda4d1c3340da3400c65fb95c989201e0c0fbe9726db65eb29538fec4c6e45f9"
CARD_AFTER = {
    "rules/openfdd/ahu-ducthi/card.yaml": "37cd74235f482cc9d62bf4ec9cb08e93e496f6f0b0ff048d6c344d55815ccef5",
    "rules/openfdd/ahu-satdev/card.yaml": "f6e4c19795510cc5acd7c2876616cd504508650b91ddab5d996b19b5a4fcf3a6",
    "rules/openfdd/ahu-simul/card.yaml": "71b69c54ae3c8f680b52c4140fd688161ad92aa4ca11c127fdd11ea254946c25",
    "rules/openfdd/cmd-1/card.yaml": "3242e91cf3f1959792c2e8ae3b96ae440b82d3e0130f1dc2ec62bd524f196fc2",
    "rules/openfdd/dmp-1/card.yaml": "bfca5df1755289ac9bac0308134308292527f849fa02e2fae079c84a6b44a5c5",
    "rules/openfdd/vlv-1/card.yaml": "3ff06311910088d1000ebbfe5d9c46bdc39585b1b90dd9278af5d23085a5f16f",
}
NOTES_ORIGINAL = {
    "rules/openfdd/ahu-ducthi/notes.md": "1d482fd08fc83490e56a28f099584afcea8c356fa2cf7e38ddb0368b79659627",
    "rules/openfdd/ahu-satdev/notes.md": "ef66318330bc773166b1e6a668bd503edc47cc602482127b4ceafa783ca72e41",
    "rules/openfdd/ahu-simul/notes.md": "2e226b30e86df60ca8f052d317a92f6b10b922aa76681857d39bcdabfbfb40ca",
    "rules/openfdd/cmd-1/notes.md": "6360e70a1ab0b7caa5979fcc424c514aa7da0701849c901c9d7ea90dcade6e69",
    "rules/openfdd/dmp-1/notes.md": "8a3565021af056674333c9c1e8d29215e59ef079665ec22b0021eeaef1076bdd",
    "rules/openfdd/vlv-1/notes.md": "f9101a4ebab6b7751c9d9d05c7b7aec7cbbd158135c457a0a1753284edc4cac9",
}
RULES = {
    "openfdd.ahu-ducthi": "AHU-DUCTHI",
    "openfdd.ahu-satdev": "AHU-SATDEV",
    "openfdd.ahu-simul": "AHU-SIMUL",
    "openfdd.cmd-1": "CMD-1",
    "openfdd.dmp-1": "DMP-1",
    "openfdd.vlv-1": "VLV-1",
}
NOTES_BEFORE = """Python, Rust (including the compiled browser worker) and native PostgreSQL SQL
implement this fixed screening profile with an explicit qualified binding. DuckDB
is unsupported. R, Axon and CDL remain unavailable for this profile. The historical
paragraph above records the earlier checkpoint; current per-target availability
appears in the implementation table."""
NOTES_LEGACY = """Python and Rust, including the compiled browser worker, now implement this fixed
screening profile with an explicit qualified binding. SQL, R, Axon and CDL remain
unavailable for this profile. The historical paragraph above records the earlier
checkpoint; current per-target availability appears in the implementation table."""
NOTES_AFTER = """Python, Rust (including the compiled browser worker), native PostgreSQL SQL and
native R implement this fixed screening profile with explicit qualified bindings.
DuckDB, Axon and CDL remain unavailable for this profile. The historical paragraph
above records the earlier checkpoint; current per-target availability appears in
the implementation table."""


def promoted_notes(text):
    if text.count(NOTES_BEFORE) != 1:
        raise ValueError("Unexpected current screening availability paragraph")
    return text.replace(NOTES_BEFORE, NOTES_AFTER)


def _before_witness(root, relative):
    ledger = (Path(root) / EVIDENCE / "proposal.json").read_bytes()
    if hashlib.sha256(ledger).hexdigest() != PROPOSAL_SHA:
        raise ValueError("R screening admission proposal witness differs")
    rows = json.loads(ledger)["postimages"]
    matches = [row for row in rows if row["path"] == relative]
    if len(matches) != 1:
        raise ValueError("R screening preimage identity differs")
    body = (Path(root) / EVIDENCE / "before" / relative).read_bytes()
    if hashlib.sha256(body).hexdigest() != matches[0]["beforeSha256"]:
        raise ValueError("R screening admission preimage differs")
    return body


def before_schema(document):
    """Invert only the exact reviewed full schema; unknown changes remain visible."""
    canonical = json.dumps(document, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    if hashlib.sha256(canonical.encode()).hexdigest() != SCHEMA_AFTER:
        return deepcopy(document)
    root = Path(__file__).resolve().parents[1]
    return json.loads(_before_witness(root, "spec/rule-card.schema.json"))


def before_card(root, relative, body):
    """Recognize the exact R metadata addition, retaining every older SQL/source guard."""
    if relative not in CARD_AFTER or hashlib.sha256(body).hexdigest() != CARD_AFTER[relative]:
        return body
    return _before_witness(root, relative)


def preserves_notes(root, relative, original_sha):
    """Permit only the SQL correction and R availability paragraph, not teaching edits."""
    if relative not in NOTES_ORIGINAL or original_sha != NOTES_ORIGINAL[relative]:
        return False
    try:
        original = (Path(root) / EVIDENCE / "before-sql-notes" / relative).read_bytes()
        if hashlib.sha256(original).hexdigest() != original_sha:
            return False
        text = original.decode("utf8")
        if text.count(NOTES_LEGACY) != 1:
            return False
        sql = text.replace(NOTES_LEGACY, NOTES_BEFORE).encode()
        if sql != _before_witness(root, relative):
            return False
        r = promoted_notes(sql.decode()).encode()
        return (Path(root) / relative).read_bytes() in (original, sql, r)
    except (OSError, ValueError, KeyError, TypeError):
        return False


def capability():
    return {
        "path": IMPLEMENTATION,
        "status": "implemented",
        "expressible": True,
        "reason": None,
        "notes": (
            "Native R retrospective source-reference screening with exact JSON/CSV and "
            "explicit role bindings. Source decimal summaries are preserved. "
            "Educational screening, not commissioned controls."
        ),
    }


def promoted(card):
    """Change only the revision and R capability of an existing fixed six-rule card."""
    result = deepcopy(card)
    if result["id"] not in RULES or result["pipeline"] != {
        "sourceScreening": {
            "id": PROFILE,
            "sourceRuleId": RULES[result["id"]],
            "pollSecondsParameter": "pollSeconds",
        }
    }:
        raise ValueError("R screening admission requires the exact existing source identity")
    if result["implementations"]["r"]["status"] != "not_implemented":
        raise ValueError("Preserve an existing R capability instead of promoting it again")
    result["revision"] += 1
    result["implementations"]["r"] = capability()
    return result


def _screening_branch(document):
    found = []

    def visit(value):
        if isinstance(value, dict):
            condition = value.get("if", {}).get("properties", {}).get("pipeline", {})
            if condition.get("required") == ["sourceScreening"]:
                found.append(value["then"])
            for item in value.values():
                visit(item)
        elif isinstance(value, list):
            for item in value:
                visit(item)

    visit(document)
    if len(found) != 1:
        raise ValueError("Expected one fixed source-screening schema branch")
    return found[0]


def proposed_schema(document):
    """Add native R availability, exact identities, and a reverse-path guard."""
    result = deepcopy(document)
    branch = _screening_branch(result)
    implementations = branch["properties"]["implementations"]["properties"]
    absent = {"properties": {"status": {"const": "not_implemented"}, "path": {"type": "null"}}}
    if implementations["r"] != absent:
        raise ValueError("Unexpected existing R source-screening schema policy")
    implementations["r"] = {
        "oneOf": [
            absent,
            {
                "properties": {
                    "status": {"enum": ["implemented", "verified"]},
                    "path": {"const": IMPLEMENTATION},
                }
            },
        ]
    }
    branch["allOf"].append(
        {
            "if": {
                "properties": {
                    "implementations": {
                        "properties": {
                            "r": {"properties": {"status": {"enum": ["implemented", "verified"]}}}
                        }
                    }
                }
            },
            "then": {
                "oneOf": [
                    {
                        "properties": {
                            "id": {"const": rule_id},
                            "pipeline": {
                                "properties": {
                                    "sourceScreening": {
                                        "properties": {"sourceRuleId": {"const": source_id}}
                                    }
                                }
                            },
                        }
                    }
                    for rule_id, source_id in RULES.items()
                ]
            },
        }
    )
    result["allOf"].append(
        {
            "if": {
                "required": ["implementations"],
                "properties": {
                    "implementations": {
                        "required": ["r"],
                        "properties": {
                            "r": {
                                "required": ["path"],
                                "properties": {"path": {"const": IMPLEMENTATION}},
                            }
                        },
                    }
                },
            },
            "then": {
                "properties": {
                    "id": {"enum": list(RULES)},
                    "family": {"const": "openfdd"},
                    "pipeline": {"required": ["sourceScreening"]},
                }
            },
        }
    )
    return result


def proposal(root: Path):
    """Return canonical postimages in memory; callers decide when to apply them."""
    schema = json.loads((root / "spec/rule-card.schema.json").read_bytes())
    outputs = {"spec/rule-card.schema.json": proposed_schema(schema)}
    for rule_id in RULES:
        name = f"rules/openfdd/{rule_id.removeprefix('openfdd.')}/card.yaml"
        outputs[name] = promoted(json.loads((root / name).read_bytes()))
        name = str(Path(name).with_name("notes.md"))
        outputs[name] = promoted_notes((root / name).read_text())
    return outputs
