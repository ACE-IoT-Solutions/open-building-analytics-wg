"""Public admission, original-index and typed metadata regression boundaries."""

from collections.abc import Mapping
from copy import deepcopy

import numpy as np
import pandas as pd
import pytest

from open_building_analytics import VPACCError, evaluate_vpacc, run
from open_building_analytics import engine
from open_building_analytics.vpacc import evaluate_request, public
from open_building_analytics.vpacc.admission import CHANNELS

from test_source_contract import binding, wire


class Untouched(Mapping):
    def __getitem__(self, key):
        if key == "ruleId":
            return "vpacc.airflow"
        raise AssertionError(f"Unavailable call accessed {key}")

    def __iter__(self):
        raise AssertionError("Unavailable call enumerated input")

    def __len__(self):
        raise AssertionError("Unavailable call inspected input length")


def unavailable_card(rule_id):
    return {"implementations": {"python": {"status": "not_implemented"}}}


def test_unavailable_precedes_all_inputs(monkeypatch):
    monkeypatch.setattr(public, "describe", unavailable_card)
    with pytest.raises(NotImplementedError, match="not_implemented"):
        evaluate_vpacc("vpacc.airflow", Untouched(), Untouched(), vpacc_binding=Untouched())
    with pytest.raises(NotImplementedError, match="not_implemented"):
        evaluate_request(Untouched())


def test_generic_run_is_batch_only_before_frame(monkeypatch):
    card = deepcopy(public.describe("vpacc.airflow"))
    monkeypatch.setattr(engine, "describe", lambda rule_id: card)
    with pytest.raises(ValueError, match="batch_only.*evaluate_vpacc"):
        run("vpacc.airflow", Untouched())
    card["implementations"]["python"]["status"] = "not_implemented"
    with pytest.raises(NotImplementedError, match="not_implemented"):
        run("vpacc.airflow", Untouched())


def test_unknown_id_before_properties():
    with pytest.raises(VPACCError) as failure:
        evaluate_vpacc("other", Untouched(), Untouched(), vpacc_binding=Untouched())
    assert (failure.value.code, failure.value.path) == ("unknown_rule", "/ruleId")


def metadata_fields(channel):
    fields = [("policyId",), ("channel",), ("hardwareId",), ("occupancyEncoding", "kind")]
    for role in CHANNELS[channel]["roles"]:
        fields.extend([("roles", role, "unit"), ("roles", role, "column")])
    for key in ["hardwareId", "channel", "errorDefinition", "quantity", "unit"]:
        fields.append(("calibration", key))
    for key in ["kind", "trainingInterval", "estimator"]:
        fields.append(("calibration", "provenance", key))
    if channel == "vpacc.reheat-differential":
        fields.extend(
            [
                ("temperaturePair", "kind"),
                ("temperaturePair", "description"),
                ("temperaturePair", "servingAhuId"),
            ]
        )
    return fields


TYPE_CASES = [
    (channel, path, bad)
    for channel in CHANNELS
    for path in metadata_fields(channel)
    for bad in ["NA", "many-array", "matching-array"]
]


@pytest.mark.parametrize("channel,path,bad", TYPE_CASES)
def test_metadata_rejects_nonstring_before_comparison(channel, path, bad):
    b = binding(channel)
    owner = b
    for key in path[:-1]:
        owner = owner[key]
    original = owner[path[-1]]
    owner[path[-1]] = (
        pd.NA
        if bad == "NA"
        else np.array(["x", "y"])
        if bad == "many-array"
        else np.array([original])
    )
    if path[0] == "calibration":
        code = "invalid_calibration"
    elif path[0] in {"policyId", "channel", "occupancyEncoding"}:
        code = "invalid_configuration"
    else:
        code = "invalid_binding"
    with pytest.raises(VPACCError) as failure:
        evaluate_vpacc(channel, None, vpacc_binding=b)
    assert (failure.value.code, failure.value.path) == (code, "/vpaccBinding/" + "/".join(path))


def test_exact_request_preserves_overflow_and_underflow():
    import json

    request = {"ruleId": "vpacc.airflow", "frame": wire(n=1), "vpaccBinding": binding()}
    text = json.dumps(request).replace('"mu": 0', '"mu": -1e-999')
    assert evaluate_request(text)["summary"]["reason"] == "no_active_time"
    text = text.replace('"sigma": 1', '"sigma": 1e999')
    assert evaluate_request(text)["error"] == {
        "code": "invalid_calibration",
        "path": "/vpaccBinding/calibration/sigma",
    }
    assert evaluate_request('{"ruleId":"bad","ignored":NaN}')["error"] == {
        "code": "invalid_configuration",
        "path": "",
    }


def test_native_dataframe_and_original_index():
    frame = wire(n=1)
    df = pd.DataFrame(
        {**frame["columns"], "equipment_id": frame["equipment_ids"]}, index=frame["timestamps"]
    )
    assert evaluate_vpacc("vpacc.airflow", df, vpacc_binding=binding())["summary"]["reason"] == (
        "no_active_time"
    )
