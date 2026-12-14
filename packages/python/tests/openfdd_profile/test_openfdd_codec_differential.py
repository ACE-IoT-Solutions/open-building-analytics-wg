"""Read-only primitive PostgreSQL oracle controls; never execute an FDD template."""

import math
import os
import random
import struct
import pytest
import psycopg
from open_building_analytics.openfdd_profile._codec import (
    CodecError,
    PgNumeric,
    numeric_sum,
    rss_threshold,
)

DSN = os.environ.get("OBA_CODEC_POSTGRES_DSN")
pytestmark = pytest.mark.skipif(not DSN, reason="Explicit PG17.12 primitive-oracle DSN required")


@pytest.fixture(scope="module")
def connection():
    assert DSN is not None
    with psycopg.connect(
        DSN,
        autocommit=True,
        client_encoding="UTF8",
        options="-c default_transaction_read_only=on -c TimeZone=UTC",
    ) as conn:
        assert conn.info.server_version == 170012, (
            "Refresh pinned number-codec evidence for a different PG release"
        )
        yield conn


def test_independent_parse_and_numeric_out(connection):
    for text in ["000.1000", "-0.000", "+.2500", "1e3", "2.0e-6", "0.638888889", "5e-324"]:
        row = connection.execute("SELECT (%s::numeric)::text", (text,)).fetchone()
        assert row is not None
        assert PgNumeric.from_text(text).text == row[0]


def test_independent_arithmetic_and_selected_scale(connection):
    randomizer = random.Random(170012)
    values = ["0.0", "0.1", "0.20", "-0.125", "0.638888889", "0.000002", "3600.0", "5e-324"]
    values += [f"{randomizer.randrange(-5555, 5556) / 1000:.3f}" for _ in range(24)]
    for index, text in enumerate(values):
        other = values[(index * 7 + 3) % len(values)]
        a, b = PgNumeric.from_text(text), PgNumeric.from_text(other)
        # Operators below are fixed test literals, never untrusted input or a rule AST.
        for operator, operation in [("+", a.add), ("-", a.sub), ("*", a.mul)]:
            row = connection.execute(
                f"SELECT (%s::numeric {operator} %s::numeric)::text", (text, other)
            ).fetchone()
            assert row is not None
            assert operation(b).text == row[0], (operator, text, other)
        if b.coefficient:
            row = connection.execute(
                "SELECT (%s::numeric / %s::numeric)::text", (text, other)
            ).fetchone()
            assert row is not None
            assert a.div(b).text == row[0], ("/", text, other)
        if a.coefficient >= 0:
            row = connection.execute("SELECT sqrt(%s::numeric)::text", (text,)).fetchone()
            assert row is not None
            assert a.sqrt().text == row[0], ("sqrt", text)
    row = connection.execute(
        "SELECT sum(v::numeric)::text FROM unnest(%s::text[]) t(v)", (values + [None],)
    ).fetchone()
    assert row is not None
    summed = numeric_sum([*(PgNumeric.from_text(v) for v in values), None])
    assert summed is not None and summed.text == row[0]


def _source_literal(value):
    # Independently copied pinned renderer expression; this does not call the codec renderer.
    return str(int(value)) if float(value).is_integer() else repr(float(value))


def test_independent_typed_parameter_thresholds(connection):
    randomizer = random.Random(631)
    pairs = [(3.0, 4.0), (0.1, 0.2), (0.638888889, 0.638888889), (0.0, 0.0), (5e-324, 5e-324)]
    pairs += [
        (randomizer.randrange(0, 5555) / 1000, randomizer.randrange(0, 5555) / 1000)
        for _ in range(35)
    ]
    for a, b in pairs:
        for fan in [None, 0.1, 1.0, 0.305555556]:
            first, second = _source_literal(a), _source_literal(b)
            expression = f"sqrt({first}*{first}+{second}*{second})"
            if fan is not None:
                expression += "+" + _source_literal(fan)
            row = connection.execute(
                f"SELECT pg_typeof(x)::text, CASE WHEN pg_typeof(x)::text='numeric' THEN x::numeric::text ELSE NULL END, encode(float8send(x::float8),'hex') FROM (SELECT {expression} x) q"
            ).fetchone()
            assert row is not None
            result = rss_threshold(a, b, fan)
            assert result.kind == {"numeric": "numeric", "double precision": "float8"}[row[0]]
            assert result.numeric_text == row[1], (a, b, fan)
            assert struct.pack(">d", result.value).hex() == row[2], (a, b, fan)


def test_selected_source_errors_are_not_healthy_values(connection):
    for expression, target in [
        ("1.0::numeric/0", lambda: PgNumeric.from_text("1.0").div(PgNumeric.from_text("0"))),
        ("sqrt(-1.0::numeric)", lambda: PgNumeric.from_text("-1.0").sqrt()),
        ("(1e-1000::numeric)::float8", lambda: PgNumeric.from_text("1e-1000").to_float8()),
        ("sqrt(50000*50000+0.1*0.1)", lambda: rss_threshold(50000, 0.1)),
    ]:
        with pytest.raises(psycopg.Error):
            connection.execute("SELECT " + expression)
        with pytest.raises(CodecError):
            target()
    assert math.isfinite(rss_threshold(0.1, 0.2).value)
