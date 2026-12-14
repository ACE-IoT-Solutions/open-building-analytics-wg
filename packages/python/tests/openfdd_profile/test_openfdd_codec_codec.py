"""Literal preimplementation primitive witnesses; no FDD row predicates or expected arrays."""

import math
import struct
import pytest
from open_building_analytics.openfdd_profile._codec import (
    CodecError,
    PgNumeric,
    SqlLiteral,
    confirmation_reached,
    confirmation_wire,
    flow_wire,
    encode_source_summary,
    forward_intervals,
    hour_bucket,
    microseconds_from_float,
    numeric_sum,
    parse_utc_microseconds,
    ratio_to_float,
    rss_threshold,
    seconds_from_microseconds,
)


def test_literal_type_route_matches_pinned_renderer():
    assert SqlLiteral.from_float(3.0).text == "3"
    assert SqlLiteral.from_float(3.0).kind == "integer"
    assert SqlLiteral.from_float(0.1).text == "0.1"
    assert SqlLiteral.from_float(0.1).kind == "numeric"
    assert SqlLiteral.from_float(-0.0).text == "0"
    for invalid in [True, "0.1", None, math.inf, math.nan, 10**400]:
        with pytest.raises(CodecError):
            SqlLiteral.from_float(invalid)


def test_numeric_rss_route_and_final_float_bits_are_frozen():
    decimal = rss_threshold(0.1, 0.2)
    integral = rss_threshold(3.0, 4.0)
    assert decimal.kind == "numeric"
    assert decimal.numeric_text == "0.22360679774997897"
    assert struct.pack(">d", decimal.value).hex() == "3fcc9f25c5bfedd9"
    assert struct.pack(">d", math.sqrt(0.1 * 0.1 + 0.2 * 0.2)).hex() == "3fcc9f25c5bfedda"
    assert integral.kind == "float8"
    assert integral.value == 5.0
    assert rss_threshold(3.0, 4.0, 0.1).kind == "float8"
    assert rss_threshold(0.1, 0.2, 1.0).kind == "numeric"
    assert rss_threshold(0.1, 0.2) is decimal
    # Cache identity must never allow Boolean True to reuse a numerical key.
    with pytest.raises(CodecError):
        rss_threshold(True, 4.0)


def test_numeric_sums_products_and_scale_follow_postgresql():
    a, b = PgNumeric.from_text("0.1"), PgNumeric.from_text("0.20")
    assert a.add(b).text == "0.30"
    assert a.mul(b).text == "0.020"
    summed = numeric_sum([a, None, b])
    assert summed is not None
    assert summed.text == "0.30"
    assert numeric_sum([]) is None
    assert numeric_sum([None]) is None
    assert PgNumeric.from_text("-0.00").text == "0.00"
    assert PgNumeric.from_text("2e-6").text == "0.000002"
    assert PgNumeric.from_text("1e3").text == "1000"


@pytest.mark.parametrize("text,result", [("0.125", "0.13"), ("-0.125", "-0.13")])
def test_decimal_rounding_is_half_away_from_zero(text, result):
    assert PgNumeric.from_text(text).round(2).text == result


def test_numeric_division_retains_source_scale_not_binary_hours():
    seconds = PgNumeric.from_text("0.000002")
    divisor = PgNumeric.from_text("3600.0")
    assert seconds.div(divisor).text == "0.0000000005555555555555555556"
    assert PgNumeric.from_text("0.0").div(divisor).text == "0.00000000000000000000"
    assert PgNumeric.from_text("0.05").sqrt().text == "0.22360679774997897"
    with pytest.raises(CodecError):
        seconds.div(PgNumeric.from_text("0"))
    with pytest.raises(CodecError):
        PgNumeric.from_text("-1").sqrt()


def test_clock_uses_exact_source_microseconds_at_modern_epoch():
    first = parse_utc_microseconds("2026-01-01T00:00:00Z")
    second = parse_utc_microseconds("2026-01-01T00:00:00.000001Z")
    third = parse_utc_microseconds("2026-01-01T00:00:00.000002+00:00")
    assert (first, second, third) == (1767225600000000, 1767225600000001, 1767225600000002)
    assert forward_intervals([first, second, third]) == [(1, False), (1, False), (0, False)]
    assert confirmation_reached(1, SqlLiteral.from_float(0.000001))
    assert microseconds_from_float(1767225600.000001) == second
    assert parse_utc_microseconds("2026-01-01T00:00:00.000001000Z") == second
    with pytest.raises(CodecError):
        microseconds_from_float(1767225600.0 + 2**-22)


@pytest.mark.parametrize(
    "stamp",
    [
        "2026-01-01T00:00:00.0000001Z",
        "2026-01-01T00:00:00.000001001Z",
        "2026-01-01T00:00:00Zjunk",
        "2026-01-01T00:00:00-0500junkZ",
        "2026-01-01T00:00:00Z+00:00",
        "2026-01-01T00:00:00Z\n",
        "2026-02-30T00:00:00Z",
        "2026-01-01T00:00:00",
        True,
    ],
)
def test_clock_rejects_original_lexical_loss_before_parsing(stamp):
    with pytest.raises(CodecError):
        parse_utc_microseconds(stamp)


def test_integer_microseconds_are_not_float_streak_accumulation():
    # Frozen primitive PG comparison: exact decimal .3 < .30000000000000004.
    threshold = SqlLiteral.from_float(0.30000000000000004)
    assert not confirmation_reached(100000 + 200000, threshold)
    assert 0.1 + 0.2 >= float(threshold.text)
    assert hour_bucket(-1) == -3600000000
    assert hour_bucket(3600000000) == 3600000000
    assert forward_intervals([0, 3600000000, 7200000001]) == [
        (3600000000, False),
        (0, True),
        (0, False),
    ]


def test_once_rounded_ratio_and_unique_f64_tick():
    # Hand derivation: (3*2^32 + 1/64)s is exactly binary64. Its integerµs is
    # odd and >2^53, so int→f64→divide loses one tick and rounds one ULP low.
    ticks = 12884901888015625
    expected = float.fromhex("0x1.8000000002000p+33")
    assert ratio_to_float(ticks, 1000000) == expected
    assert seconds_from_microseconds(ticks) == expected
    assert float(ticks) / 1000000 == float.fromhex("0x1.8000000001fffp+33")
    assert microseconds_from_float(expected) == ticks
    # At2^35 seconds, adjacentµticks encode to the same f64: no unique input.
    with pytest.raises(CodecError):
        microseconds_from_float(float(2**35))


def test_source_summary_is_serialization_not_assessment():
    zero = PgNumeric.from_text("0.0")
    hours = PgNumeric.from_text("0.0000000005555555555555555556")
    assert encode_source_summary(None) is None
    source = {"faultHours": None, "coveredHours": zero, "activeHours": zero, "faultPercent": None}
    assert encode_source_summary(source) == {
        "faultHours": None,
        "coveredHours": "0.0",
        "activeHours": "0.0",
        "faultPercent": None,
    }
    source["faultHours"] = hours
    source["faultPercent"] = PgNumeric.from_text("100.0000000000000000")
    assert encode_source_summary(source)["faultHours"] == "0.0000000005555555555555555556"
    assert source["coveredHours"] is zero
    with pytest.raises(CodecError):
        encode_source_summary({**source, "coveredHours": 0.0})


def test_wire_underflow_is_refused_without_clamping_signed_zero():
    assert confirmation_wire(600.0).minutes == 10.0
    assert confirmation_wire(600.0).effective_seconds == 600.0
    assert confirmation_wire(-0.0).literal.text == "0"
    assert math.copysign(1.0, confirmation_wire(-0.0).minutes) == -1.0
    assert flow_wire(-1.0) == -1000.0
    with pytest.raises(CodecError) as error:
        confirmation_wire(float.fromhex("0x0.0000000000001p-1022"))
    assert error.value.code == "wire_conversion_underflow"
    with pytest.raises(CodecError) as error:
        flow_wire(float.fromhex("0x1.fffffffffffffp+1023"))
    assert error.value.code == "wire_conversion_overflow"
