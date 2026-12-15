"""Golden vectors are independent evidence, not evaluator-generated snapshots."""

import json

import pandas as pd
import pytest

from open_building_analytics import run
from open_building_analytics.cards import repository_root
from open_building_analytics.conformance import compare

ROOT = repository_root()
CASES = sorted(
    path
    for path in (ROOT / "rules").glob("**/vectors/*/case.json")
    if json.loads((path.parents[2] / "card.yaml").read_text())["implementations"]["python"][
        "status"
    ]
    != "not_implemented"
)


@pytest.mark.parametrize("path", CASES, ids=lambda path: str(path.relative_to(ROOT / "rules")))
def test_golden_vector(path):
    card = json.loads((path.parents[2] / "card.yaml").read_text())
    case = json.loads(path.read_text())
    if "resetTrim" in card["pipeline"]:
        from conformance.reset_trim import compare as compare_reset_trim
        from conformance.reset_trim import decode_case, request_json
        from open_building_analytics import ResetTrimError, evaluate_reset_trim
        from open_building_analytics.reset_trim.transport import loads

        literal = decode_case(path, card["id"], root=ROOT)
        request = loads(request_json(path, card["id"], root=ROOT))
        try:
            actual = evaluate_reset_trim(request)
        except ResetTrimError as error:
            actual = error.envelope()
        assert not compare_reset_trim(actual, literal["expected"])
        return
    expected = json.loads((path.parent / "expected.json").read_text())
    if "vpacc" in card["pipeline"]:
        from conformance.vpacc import compare as compare_vpacc, decode_case, rich_expected
        from open_building_analytics.vpacc import evaluate_request

        actual = evaluate_request(decode_case(path))
        assert not compare_vpacc(actual, rich_expected(ROOT, path))
        return
    if "aircx" in card["pipeline"]:
        from conformance.aircx import compare as compare_completed
        from conformance.aircx import decode_case, decode_expected
        from open_building_analytics import evaluate_aircx

        table = decode_case(case)
        actual = evaluate_aircx(
            card["id"], table, parameters=case["parameters"], aircx_binding=case["binding"]
        )
        assert not compare_completed(actual, decode_expected(expected, table))
        return
    if "economizerScreening" in card["pipeline"]:
        from conformance.economizer import compare as compare_economizer
        from conformance.economizer import decode_case, pandas_frame
        from open_building_analytics import evaluate_economizer, EconomizerError

        request = decode_case(path, card["id"])
        try:
            actual = evaluate_economizer(
                card["id"],
                pandas_frame(request["frame"]),
                request["params"],
                economizer_binding=request["economizerBinding"],
                weather=pandas_frame(request["weather"]) if "weather" in request else None,
            )
        except EconomizerError as error:
            actual = {"error": {"code": error.code, "path": error.path}}
            if error.sqlstate is not None:
                actual["error"]["sqlstate"] = error.sqlstate
        assert not compare_economizer(actual, expected)
        return
    if "sourceScreening" in card["pipeline"]:
        from open_building_analytics.source_profile import read_source_csv

        frame = read_source_csv(path.parent / "input.csv")
    elif "apar" in card["pipeline"]:
        from open_building_analytics.apar.csv_ingress import read_apar_csv

        frame = read_apar_csv(path.parent / "input.csv")
    else:
        frame = pd.read_csv(path.parent / "input.csv", float_precision="round_trip")
        clock = frame.pop("timestamp_utc")
        frame.index = (
            clock
            if "profile" in card["pipeline"]
            else pd.DatetimeIndex(pd.to_datetime(clock, utc=True))
        )
    parameters = dict(case.get("params", {}))
    if ("profile" in card["pipeline"] or "sourceScreening" in card["pipeline"]) and case.get(
        "pollSeconds"
    ) is not None:
        parameters["pollSeconds"] = case["pollSeconds"]
    kwargs = {"apar_binding": case["aparBinding"]} if "apar" in card["pipeline"] else {}
    if "sourceScreening" in card["pipeline"]:
        kwargs["screening_binding"] = case["screeningBinding"]
    actual = run(card["id"], frame, parameters, **kwargs).as_dict()
    if "sourceScreening" in card["pipeline"]:
        from open_building_analytics.source_screening.comparison import compare_five_fields

        assert not compare_five_fields({key: actual[key] for key in expected}, expected)
    else:
        assert not compare(actual, expected, 0, strict="apar" in card["pipeline"])


@pytest.mark.parametrize(
    "params", [{"pressureError": True}, {"pressureError": "25"}, {"oops": 1}, {"pressureError": -1}]
)
def test_invalid_parameter_types_and_bounds(params):
    with pytest.raises(ValueError):
        run("g36.mzvav.fc01", pd.DataFrame(index=pd.DatetimeIndex([], tz="UTC")), params)
