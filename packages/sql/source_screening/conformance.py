"""Exact five-field comparison and literal transport helpers; no expected generation."""

import json
import struct
from pathlib import Path
from .api import evaluate
from .binding import PROFILE, available, ScreeningSQLError
from .transport import read_csv


def compare(actual, expected, path=""):
    if type(expected) is dict:
        if type(actual) is not dict or actual.keys() != expected.keys():
            return [path + ": exact keys differ"]
        return [
            e for key in expected for e in compare(actual[key], expected[key], path + "/" + key)
        ]
    if type(expected) is list:
        if type(actual) is not list or len(actual) != len(expected):
            return [path + ": array shape differs"]
        return [
            e for i, item in enumerate(expected) for e in compare(actual[i], item, f"{path}/{i}")
        ]
    if type(expected) in (int, float):
        if type(actual) not in (int, float) or struct.pack(">d", float(actual)) != struct.pack(
            ">d", float(expected)
        ):
            return [path + ": numeric kind/binary64 differs"]
    elif type(actual) is not type(expected) or actual != expected:
        return [path + ": scalar kind/value differs"]
    return []


def execute_fixture(folder, *, root=None, dsn=None, rule_id=None):
    folder = Path(folder)
    case = json.loads((folder / "case.json").read_bytes())
    rule_id = rule_id if rule_id is not None else case.get("ruleId")
    if rule_id is None:
        source = case["sourceRuleId"]
        rule_id = (
            "openfdd."
            + {
                "AHU-DUCTHI": "ahu-ducthi",
                "AHU-SATDEV": "ahu-satdev",
                "AHU-SIMUL": "ahu-simul",
                "CMD-1": "cmd-1",
                "DMP-1": "dmp-1",
                "VLV-1": "vlv-1",
            }[source]
        )
    available(rule_id, root)
    stamps, columns = read_csv(folder / "input.csv")
    parameters = dict(case.get("params", {}))
    if case.get("pollSeconds") is not None:
        parameters["pollSeconds"] = case["pollSeconds"]
    try:
        return evaluate(
            rule_id,
            stamps,
            columns,
            parameters,
            screening_binding=case.get("screeningBinding", case.get("binding")),
            root=root,
            dsn=dsn,
        )
    except ScreeningSQLError as error:
        if error.sqlstate is None:
            raise
        return dict(profileId=PROFILE, error=error.envelope())
