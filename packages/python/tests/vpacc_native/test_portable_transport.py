"""Literal Unicode/resource boundaries; no expected values from an evaluator."""

import json

import pytest

from open_building_analytics.vpacc.admission import POLICY, NumberToken, nonblank
from open_building_analytics.vpacc.public import evaluate_request
from open_building_analytics.vpacc.transport import loads


def refusal(code="invalid_configuration", path=""):
    return {"policyId": POLICY, "error": {"code": code, "path": path}}


@pytest.mark.parametrize(
    "text",
    [
        r'{"ruleId":"other","ignored":"\ud800"}',
        r'{"ruleId":"other","ignored":"\udfff"}',
        r'{"ruleId":"other","ignored":"\ud800","ignored":"ok"}',
        r'{"ruleId":"other","\ud800":null}',
        '{"ruleId":"other","ignored":"\ud800"}',
        b'{"ruleId":"other","ignored":"\xff"}',
        b'{"ruleId":"other","ignored":"\x00"}',
        '{"ruleId":"other"}'.encode("utf-16"),
        b'\xef\xbb\xbf{"ruleId":"other"}',
    ],
)
def test_all_lexical_strings_and_utf8_bytes(text):
    assert evaluate_request(text) == refusal()


def test_lossless_strings_duplicate_keys_and_number_tokens():
    decoded = loads(
        r'{"\u0000":1,"\u0000":null,"\\u0000":2,'
        r'"pair":"\ud834\udd1e","literal":"𝄞","a":"e\u0301","b":"é",'
        r'"huge":1e999999,"negativeZero":-0.0}'
    )
    assert decoded["\x00"] is None
    assert isinstance(decoded[r"\u0000"], NumberToken)
    assert decoded[r"\u0000"].token == "2"
    assert decoded["pair"] == decoded["literal"] == "𝄞"
    assert decoded["a"] != decoded["b"]
    assert isinstance(decoded["huge"], NumberToken)
    assert decoded["huge"].token == "1e999999"
    assert isinstance(decoded["negativeZero"], NumberToken)
    assert decoded["negativeZero"].token == "-0.0"


@pytest.mark.parametrize("kind", ["array", "object"])
@pytest.mark.parametrize("terminal", ["0", "[]", "{}"])
@pytest.mark.parametrize("containers", [126, 127, 128, 129])
def test_exact_container_budget_in_ignored_root_member(kind, terminal, containers):
    # Root contributes one; an empty terminal contributes one; a scalar adds zero.
    inner = containers - 1 - int(terminal != "0")
    left, right = ("[", "]") if kind == "array" else ('{"v":', "}")
    text = '{"ruleId":"other","ignored":' + left * inner + terminal + right * inner + "}"
    assert evaluate_request(text) == (
        refusal("unknown_rule", "/ruleId") if containers <= 127 else refusal()
    )


def test_nul_parameter_pointer_keeps_owning_phase_and_codepoint_order():
    text = r'{"ruleId":"vpacc.airflow","params":{"z":0,"a/b~\u0000":0}}'
    assert evaluate_request(text) == refusal("invalid_parameter", "/params/a~1b~0\x00")


def test_json_punctuation_inside_strings_does_not_count_as_containers():
    text = json.dumps({"ruleId": "other", "ignored": "[" * 200 + '\\"{}]'})
    assert evaluate_request(text) == refusal("unknown_rule", "/ruleId")


@pytest.mark.parametrize(
    "point",
    [9, 10, 11, 12, 13, 32, 133, 160, 5760, *range(8192, 8203), 8232, 8233, 8239, 8287, 12288],
)
def test_unicode_white_space_is_blank(point):
    assert not nonblank(chr(point))


@pytest.mark.parametrize("point", [0, 0x1C, 0x1D, 0x1E, 0x1F, 0x200B, 0xFEFF])
def test_other_points_are_not_silently_whitespace(point):
    assert nonblank(chr(point))
