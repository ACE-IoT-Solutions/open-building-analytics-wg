"""Public routing through a physical scoped metadata-only positive catalog."""

from copy import deepcopy
from typing import Any, cast
import hashlib
import json
import pandas as pd
import pytest
from open_building_analytics import cards, run
from open_building_analytics.source_screening import ScreeningError, evaluate_exact
from .test_candidate import ROOT, compare, corpus, fixture, load

IDS = [
    "openfdd." + slug
    for slug in ("ahu-ducthi", "ahu-satdev", "ahu-simul", "cmd-1", "dmp-1", "vlv-1")
]


@pytest.fixture
def positive_catalog(tmp_path, monkeypatch):
    original = cards.card_paths()
    selected = []
    ledger = []
    for path in original:
        card = json.loads(path.read_text())
        if card["id"] not in IDS:
            selected.append(path)
            continue
        revised = deepcopy(card)
        revised["implementations"]["python"]["status"] = "implemented"
        revised["implementations"]["python"]["path"] = (
            "packages/python/src/open_building_analytics/source_screening/public.py"
        )
        unchanged = deepcopy(revised)
        unchanged["implementations"]["python"] = card["implementations"]["python"]
        assert unchanged == card
        target = tmp_path / card["id"] / "card.yaml"
        target.parent.mkdir(parents=True)
        target.write_text(json.dumps(revised))
        selected.append(target)
        ledger.append(
            {
                "id": card["id"],
                "originalSha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                "temporarySha256": hashlib.sha256(target.read_bytes()).hexdigest(),
                "onlyChanges": ["implementations.python.status", "implementations.python.path"],
            }
        )
    assert len(ledger) == 6
    (tmp_path / "overlay-authority.json").write_text(
        json.dumps(
            {
                "scope": "Root-authorized six temporary metadata-only entries; no expected writes or real capability edits",
                "entries": ledger,
            },
            indent=2,
        )
    )
    monkeypatch.setattr(cards, "card_paths", lambda: selected)
    yield {json.loads(p.read_text())["id"]: p for p in selected}
    for entry in ledger:
        real = next(p for p in original if json.loads(p.read_text())["id"] == entry["id"])
        assert hashlib.sha256(real.read_bytes()).hexdigest() == entry["originalSha256"]


@pytest.mark.parametrize("path", corpus(), ids=lambda p: p.parent.name + "/" + p.name)
def test_normal_public_all_frozen_fields(positive_catalog, path):
    case, params, frame = load(path)
    expected = json.loads((path / "expected.json").read_text())
    if "error" in expected:
        with pytest.raises(ScreeningError) as error:
            run(case["ruleId"], frame, params, screening_binding=case["binding"])
        assert error.value.code == "source_execution_error" and error.value.sqlstate == "22003"
    else:
        result = run(case["ruleId"], frame, params, screening_binding=case["binding"]).as_dict()
        compare({key: result[key] for key in expected}, expected)
        assert result["diagnostics"] == {} and "sourceExecution" not in result
        assert len(result["timeline"]["timestamps"]) == len(frame)
        assert result["timeline"]["raw"] == expected["raw"]
        assert result["timeline"]["confirmed"] == expected["confirmed"]
        compare(
            evaluate_exact(case["ruleId"], frame, params, screening_binding=case["binding"]),
            expected,
        )


@pytest.mark.parametrize("rule_id", IDS)
def test_unavailable_before_every_caller_argument(rule_id, tmp_path, monkeypatch):
    # Explicit physical negative catalog after real registration; Rust remains admitted.
    original = cards.card_paths()
    selected = []
    for path in original:
        card = json.loads(path.read_text())
        if card["id"] == rule_id:
            card["implementations"]["python"].update(status="not_implemented", path=None)
            target = tmp_path / "card.yaml"
            target.write_text(json.dumps(card))
            selected.append(target)
        else:
            selected.append(path)
    monkeypatch.setattr(cards, "card_paths", lambda: selected)
    cyclic = {}
    cyclic["self"] = cyclic
    with pytest.raises(NotImplementedError, match="not_implemented"):
        run(rule_id, cast(Any, None), cyclic, apar_binding=cyclic, screening_binding=cyclic)
    with pytest.raises(NotImplementedError, match="not_implemented"):
        evaluate_exact(rule_id, cast(Any, None), cyclic, screening_binding=cyclic)


@pytest.mark.parametrize("rule_id", ["g36.mzvav.fc01", "openfdd.fc1", "apar.r01"])
def test_foreign_screening_binding_refused(rule_id):
    with pytest.raises(ScreeningError) as error:
        run(rule_id, cast(Any, None), {}, screening_binding={})
    assert error.value.code == "invalid_binding" and error.value.path == "/screening_binding"


def test_params_before_binding_before_input(positive_catalog):
    cyclic = {}
    cyclic["self"] = cyclic
    with pytest.raises(ScreeningError) as error:
        run(
            "openfdd.cmd-1",
            cast(Any, cyclic),
            {"confirmationSeconds": True},
            screening_binding=cyclic,
        )
    assert (
        error.value.code == "invalid_parameter"
        and error.value.path == "/params/confirmationSeconds"
    )
    with pytest.raises(ScreeningError) as error:
        run("openfdd.cmd-1", cast(Any, cyclic), {}, screening_binding=cyclic)
    assert error.value.code == "invalid_binding"
    with pytest.raises(ScreeningError) as error:
        run("openfdd.cmd-1", cast(Any, cyclic), {"confirmationSeconds": True}, apar_binding=cyclic)
    assert error.value.code == "invalid_parameter"


def test_exact_clock_succeeds_and_plotting_refuses_without_losing_points(positive_catalog):
    hand = json.loads(
        (
            ROOT
            / "docs/evidence/source-screening-native-admission/plotting-clock-hand-control.json"
        ).read_text()
    )
    case, params, frame = load(fixture("ahu-ducthi"))
    frame.index = pd.Index(hand["clock"], dtype=object)
    exact = evaluate_exact(case["ruleId"], frame, params, screening_binding=case["binding"])
    assert exact["raw"] == hand["expectedExact"]["raw"]
    assert exact["confirmed"] == hand["expectedExact"]["confirmed"]
    for name in ("activeSeconds", "coveredSeconds", "faultSeconds"):
        assert exact["summary"][name] == hand["expectedExact"][name]
    with pytest.raises(ScreeningError) as error:
        run(case["ruleId"], frame, params, screening_binding=case["binding"])
    assert {"code": error.value.code, "path": error.value.path} == hand["expectedPlottingError"]
    with pytest.raises(ScreeningError) as error:
        run(case["ruleId"], frame, {"confirmationSeconds": True}, screening_binding=case["binding"])
    assert error.value.code == "invalid_parameter"


@pytest.mark.parametrize("mutation", ["family", "profile", "roles", "parameters", "steps"])
def test_card_coupling_refuses_metadata_drift(positive_catalog, mutation):
    rule_id = "openfdd.ahu-ducthi"
    path = positive_catalog[rule_id]
    card = json.loads(path.read_text())
    if mutation == "family":
        card["family"] = "other"
    elif mutation == "profile":
        card["pipeline"]["sourceScreening"]["sourceRuleId"] = "CMD-1"
    elif mutation == "roles":
        card["roles"]["required"][0]["unit"] = "kPa"
    elif mutation == "parameters":
        card["parameters"][0]["default"] = True
    else:
        card["logic"]["steps"] = []
    path.write_text(json.dumps(card))
    with pytest.raises(ScreeningError) as error:
        run(rule_id, cast(Any, None), {}, screening_binding=None)
    assert error.value.code == "invalid_card"


def test_verified_is_admitted_and_empty_summary_is_explicit_null(positive_catalog):
    path = positive_catalog["openfdd.cmd-1"]
    card = json.loads(path.read_text())
    card["implementations"]["python"]["status"] = "verified"
    path.write_text(json.dumps(card))
    case, params, frame = load(fixture("cmd-1").parent / "empty")
    actual = run("openfdd.cmd-1", frame, params, screening_binding=case["binding"]).as_dict()
    assert "sourceSummary" in actual and actual["sourceSummary"] is None
