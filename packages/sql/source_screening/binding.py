"""Exact six-card availability and immutable metadata before caller payload access."""

import json
from pathlib import Path

PACKAGE = Path(__file__).resolve().parent
PROFILE = "openfdd-ahu-screening-postgres-16b34032-v1"
SLUGS = ("ahu-ducthi", "ahu-satdev", "ahu-simul", "cmd-1", "dmp-1", "vlv-1")
IDS = tuple("openfdd." + slug for slug in SLUGS)
SQL_PREFIX = "packages/sql/source_screening/upstream/"


class ScreeningSQLError(ValueError):
    def __init__(self, code, message, path="", sqlstate=None):
        self.code, self.path, self.sqlstate = code, path, sqlstate
        super().__init__(message)

    def envelope(self):
        result = dict(code=self.code)
        if self.sqlstate is None:
            result["path"] = self.path
        if self.sqlstate is not None:
            result.update(
                sourceSqlState=self.sqlstate,
                classification="source_arithmetic_overflow"
                if self.sqlstate == "22003"
                else "source_execution_failure",
            )
        return result


def definition(rule_id):
    return json.loads((PACKAGE / "bindings" / (rule_id[8:] + ".json")).read_bytes())


def implementation_path(rule_id):
    return SQL_PREFIX + definition(rule_id)["source"]["template"]


def same(actual, expected):
    try:
        return json.dumps(actual, sort_keys=True, allow_nan=False) == json.dumps(
            expected, sort_keys=True, allow_nan=False
        )
    except (ValueError, TypeError):
        return False


def validate_card(card, rule_id):
    if type(rule_id) is not str or rule_id not in IDS:
        raise ScreeningSQLError("unknown_rule", "Unknown fixed SQL screening rule", "/ruleId")
    implementations = card.get("implementations") if type(card) is dict else None
    capability = implementations.get("sql") if type(implementations) is dict else None
    if (
        type(capability) is not dict
        or type(capability.get("status")) is not str
        or capability["status"] not in {"implemented", "verified"}
    ):
        raise ScreeningSQLError("not_implemented", "Native SQL screening is unavailable", "/ruleId")
    rule = definition(rule_id)
    expected = dict(
        id=rule_id,
        family="openfdd",
        specVersion="0.4.0",
        pipeline=dict(
            sourceScreening=dict(
                id=PROFILE, sourceRuleId=rule["sourceRuleId"], pollSecondsParameter="pollSeconds"
            )
        ),
        roles=rule["roles"],
        parameters=rule["parameters"],
    )
    for name, value in expected.items():
        if not same(card.get(name), value):
            raise ScreeningSQLError(
                "invalid_card", "Immutable SQL screening card differs", "/card/" + name
            )
    if (
        capability.get("path") != SQL_PREFIX + rule["source"]["template"]
        or type(card.get("logic")) is not dict
        or card["logic"].get("kind") != "procedural"
        or not same(card["logic"].get("steps"), rule["steps"])
    ):
        raise ScreeningSQLError("invalid_card", "SQL screening path/procedure differs", "/card")
    return rule


def available(rule_id, root=None):
    if type(rule_id) is not str or rule_id not in IDS:
        raise ScreeningSQLError("unknown_rule", "Unknown fixed SQL screening rule", "/ruleId")
    path = (
        (Path(root) / "rules/openfdd" / rule_id[8:] / "card.yaml")
        if root is not None
        else PACKAGE / "catalog" / (rule_id[8:] + ".json")
    )
    return validate_card(json.loads(path.read_bytes()), rule_id)
