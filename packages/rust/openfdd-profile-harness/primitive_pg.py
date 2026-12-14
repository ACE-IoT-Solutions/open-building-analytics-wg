"""Read-only PG17 primitive comparison; never source FDD SQL or expectation generation."""

import json
import os
import random
import subprocess
from pathlib import Path
from typing import LiteralString, cast

import psycopg

requests = []
expected = []


def add(request, value):
    requests.append(request)
    expected.append(value)


with psycopg.connect(
    os.environ["OBA_CODEC_POSTGRES_DSN"],
    autocommit=True,
    client_encoding="UTF8",
    options="-c default_transaction_read_only=on -c TimeZone=UTC",
) as conn:
    assert conn.info.server_version == 170012

    def pgtext(query: LiteralString, params: tuple[object, ...] | None = None) -> str:
        row = conn.execute(query, params).fetchone()
        assert row is not None and isinstance(row[0], str)
        return row[0]

    values = [
        "000.1000",
        "-0.000",
        "+.2500",
        "1e3",
        "2.0e-6",
        "0.638888889",
        "5e-324",
        "0.0",
        "0.1",
        "0.20",
        "-0.125",
        "3600.0",
    ]
    randomizer = random.Random(170012)
    values += [f"{randomizer.randrange(-5555, 5556) / 1000:.3f}" for _ in range(24)]
    for index, first in enumerate(values):
        second = values[(index * 7 + 3) % len(values)]
        add({"op": "parse", "a": first}, pgtext("SELECT (%s::numeric)::text", (first,)))
        for operation, symbol in [("add", "+"), ("sub", "-"), ("mul", "*")]:
            # Symbols are the three fixed test literals above, not input expression text.
            query = cast(LiteralString, f"SELECT (%s::numeric {symbol} %s::numeric)::text")
            add({"op": operation, "a": first, "b": second}, pgtext(query, (first, second)))
        if float(second) != 0:
            add(
                {"op": "div", "a": first, "b": second},
                pgtext("SELECT (%s::numeric / %s::numeric)::text", (first, second)),
            )
        if not first.startswith("-"):
            add({"op": "sqrt", "a": first}, pgtext("SELECT sqrt(%s::numeric)::text", (first,)))
    pairs = [(3.0, 4.0), (0.1, 0.2), (0.638888889, 0.638888889), (0.0, 0.0), (5e-324, 5e-324)]
    randomizer = random.Random(631)
    pairs += [
        (randomizer.randrange(5555) / 1000, randomizer.randrange(5555) / 1000) for _ in range(35)
    ]

    def literal(value):
        # Pinned renderer formatting, independent of the Rust implementation under test.
        return str(int(value)) if float(value).is_integer() else repr(float(value))

    for first, second in pairs:
        for fan in [None, 0.1, 1.0, 0.305555556]:
            x, y = literal(first), literal(second)
            expression = f"sqrt({x}*{x}+{y}*{y})"
            if fan is not None:
                expression += "+" + literal(fan)
            query = cast(LiteralString, f"SELECT encode(float8send(({expression})::float8),'hex')")
            add({"op": "rss", "a": first, "b": second, "fan": fan}, pgtext(query))
    for ticks in [
        0,
        1,
        -1,
        12884901888015625,
        1767225600000001,
        9007199254740993,
        -9007199254740993,
        253402300799999999,
    ]:
        add(
            {"op": "ratio", "a": str(ticks), "b": "1000000"},
            pgtext(
                "SELECT encode(float8send((%s::numeric * .000001)::float8),'hex')", (str(ticks),)
            ),
        )

binary = Path(
    os.environ.get("OBA_PRIMITIVE_BINARY", str(Path(__file__).parent / "target/debug/primitive"))
)
result = subprocess.run(
    [str(binary)],
    input="".join(json.dumps(value) + "\n" for value in requests),
    capture_output=True,
    text=True,
    check=True,
)
actual = [json.loads(line) for line in result.stdout.splitlines()]
assert len(actual) == len(expected)
for index, (observed, oracle) in enumerate(zip(actual, expected)):
    assert observed == {"ok": oracle}, (index, requests[index], observed, oracle)
receipt = {
    "primitiveComparisons": len(expected),
    "postgresVersion": 170012,
    "allExact": True,
    "sourceFddQueriesExecuted": 0,
    "expectationsWritten": False,
    "requests": requests,
    "expectedPgResults": expected,
    "actualRust": actual,
}
Path(
    os.environ.get("OBA_PRIMITIVE_RECEIPT", "/tmp/oba-openfdd-rust-primitive-pg-result.json")
).write_text(json.dumps(receipt, separators=(",", ":")) + "\n")
print(
    json.dumps(
        {
            key: value
            for key, value in receipt.items()
            if key not in ["requests", "expectedPgResults", "actualRust"]
        }
    )
)
