"""Fixed six-card SQL metadata projection; original science/schema remain pinned."""

from copy import deepcopy
import hashlib
import json
from pathlib import Path

PREIMAGES = Path("docs/evidence/native-sql-firstsix-admission-20261216/_generated/preimages")
SCHEMA_BEFORE = "13611945f5b0df0da701a771d82a5df5f2b7b85afd1764fb790091ddb06bade4"
SCHEMA_SQL = "96f4220d9c35a1f2f3d193a2995542d3f42db552b6cd2538dcd331947a640192"
NOTES = "Native PostgreSQL source-reference screening for this fixed six-rule profile; DuckDB is unsupported. Educational screening, not commissioned controls."
CARD_PINS = {
    "rules/openfdd/ahu-ducthi/card.yaml": "004f25f594ec4cb161c24f849612847b1206291657e8eff669dbd0645b490a3c",
    "rules/openfdd/ahu-satdev/card.yaml": "437f6f22e67202267924aa26d452f9f56baedb5c3ba4fa8d03e764849cf66536",
    "rules/openfdd/ahu-simul/card.yaml": "8d22fe7a174306aaf55b24c0c84ef8e386a0b5822d31a9665ee20c6839734bba",
    "rules/openfdd/cmd-1/card.yaml": "3f8a7652d36330317bc3f1aaec2eaca12f19e7a53ed37b8d48bb4070283d6243",
    "rules/openfdd/dmp-1/card.yaml": "839a241899640dba10af1be93096ffc7583e617ec39f602c0988e69f47ec33dd",
    "rules/openfdd/vlv-1/card.yaml": "07b09626a04cbc62f2149eaf25995d5c25eaa52d6acf0c0653075a2dd410a49b",
}
SQL_PATHS = {
    "openfdd.ahu-ducthi": "packages/sql/source_screening/upstream/sql/fdd/postgres/rules/ahu_ducthi.sql",
    "openfdd.ahu-satdev": "packages/sql/source_screening/upstream/sql/fdd/postgres/rules/ahu_satdev.sql",
    "openfdd.ahu-simul": "packages/sql/source_screening/upstream/sql/fdd/postgres/rules/ahu_simul.sql",
    "openfdd.cmd-1": "packages/sql/source_screening/upstream/sql/fdd/postgres/rules/cmd1_fan_mismatch.sql",
    "openfdd.dmp-1": "packages/sql/source_screening/upstream/sql/fdd/postgres/rules/dmp1_oa_damper_leak.sql",
    "openfdd.vlv-1": "packages/sql/source_screening/upstream/sql/fdd/postgres/rules/vlv1_clg_valve_leak.sql",
}


def render(document):
    return (json.dumps(document, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode()


def sql_capability(rule_id):
    return dict(
        path=SQL_PATHS[rule_id], status="implemented", expressible=True, reason=None, notes=NOTES
    )


def promoted(document):
    """Construct only the reviewed revision/SQL metadata delta from a fixed original."""
    result = deepcopy(document)
    result["revision"] += 1
    result["implementations"]["sql"] = sql_capability(result["id"])
    return result


def preserves_card(root: Path, relative: str, original_sha: str) -> bool:
    if relative not in CARD_PINS or original_sha != CARD_PINS[relative]:
        return False
    original, current = root / PREIMAGES / relative, root / relative
    schema = root / "spec/rule-card.schema.json"
    if not all(p.is_file() for p in (original, current, schema)):
        return False
    body = original.read_bytes()
    if hashlib.sha256(body).hexdigest() != original_sha:
        return False
    from scripts.minimum_oa.custody import before_minimum_oa

    if canonical_sha(before_minimum_oa(json.loads(schema.read_bytes()))) != SCHEMA_SQL:
        return False
    before = json.loads(body)
    if before["revision"] != 2 or before["implementations"]["sql"]["status"] != "not_implemented":
        return False
    from scripts.r_screening_admission import before_card as before_r_screening_card

    try:
        current_body = before_r_screening_card(root, relative, current.read_bytes())
    except (OSError, ValueError):
        return False
    return current_body == render(promoted(before))


def canonical_sha(document):
    return hashlib.sha256(
        json.dumps(document, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()
    ).hexdigest()


def before_sql(document):
    """Peel only the whole reviewed schema postimage; all other guards remain strict."""
    from scripts.minimum_oa.custody import before_minimum_oa

    result = before_minimum_oa(document)
    if canonical_sha(result) != SCHEMA_SQL:
        return result
    branch = result["allOf"][0]["else"]["allOf"][4]["then"]
    branch["properties"]["implementations"]["properties"]["sql"] = {
        "properties": {"status": {"const": "not_implemented"}, "path": {"type": "null"}}
    }
    del branch["allOf"]
    assert canonical_sha(result) == SCHEMA_BEFORE, "SQL admission changed older schema branches"
    return result
