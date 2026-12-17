"""Additional pre-source hand arithmetic, using declared integer microsecond counts only."""

from datetime import datetime, timedelta
from fractions import Fraction
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "_generated/time-scale"
BASE = dict(
    supply_chilled_water_temperature=6,
    return_chilled_water_temperature=7,
    chilled_water_pump_command=None,
    pump_operating_status=1,
    chiller_operating_status=None,
    chiller_electric_current=None,
    chiller_electric_power=None,
    chilled_water_volume_flow_rate=None,
    operating_status=1,
)
CASES = []


def ratio(numerator, denominator):
    value = Fraction(numerator, denominator)
    return [value.numerator, value.denominator]


def add(
    identifier,
    arithmetic,
    *,
    offsets,
    holds,
    raw,
    confirmed,
    fault_us,
    covered_us,
    confirm_min=15,
    origin="2026-01-01T00:00:00+00:00",
):
    start = datetime.fromisoformat(origin)
    rows = [
        dict(
            equipment_id="CHW-TIME",
            timestamp_utc=(start + timedelta(microseconds=value)).isoformat(),
            **BASE,
        )
        for value in offsets
    ]
    assert len(rows) == len(holds) == len(raw) == len(confirmed)
    CASES.append(
        dict(
            id=identifier,
            scope="SQL-primary arithmetic boundary, not a historical-plant assertion",
            kind="boundary",
            request=dict(
                pollSeconds=300, sourceTunerOverrides={"confirm_min": confirm_min}, rows=rows
            ),
            hand=dict(
                originUtc=origin,
                exactOffsetMicroseconds=offsets,
                physicalProofBits="1" * len(rows),
                startupOkBits=raw,
                rawBits=raw,
                confirmedBits=confirmed,
                heldMicroseconds=holds,
                faultMicroseconds=fault_us,
                coveredMicroseconds=covered_us,
                activeMicroseconds=covered_us,
                arithmetic=arithmetic,
            ),
            expectedSourceAggregateRational=dict(
                equipment_id="CHW-TIME",
                fault_hours=ratio(fault_us, 3_600_000_000),
                covered_hours=ratio(covered_us, 3_600_000_000),
                active_hours=ratio(covered_us, 3_600_000_000),
                fault_pct=ratio(100 * fault_us, covered_us),
            ),
            expectedSqlState=None,
            exactDecimalWire="Pending separately authorized original SELECT; never candidate output.",
        )
    )


PULSE = [0, 1, 2, 3, 4]
HOLDS = [1, 1, 1, 1, 0]
add(
    "positive-one-us-confirm-zero",
    "Four positive1us holds cover4us. Third observation passes startup. With confirmation0, eligible rows2/3 each hold1us; fault2us,50%.",
    offsets=PULSE,
    holds=HOLDS,
    raw="00111",
    confirmed="00111",
    fault_us=2,
    covered_us=4,
    confirm_min=0,
)
add(
    "confirm-six-tenths-us",
    "confirm_min1e-8 gives nominal0.6us after *60. It remains safely below1us after binary64 rounding/formatting. First eligible1us hold already passes; fault2us of4us,50%.",
    offsets=PULSE,
    holds=HOLDS,
    raw="00111",
    confirmed="00111",
    fault_us=2,
    covered_us=4,
    confirm_min=1e-8,
)
add(
    "confirm-one-point-two-us",
    "confirm_min2e-8 gives nominal1.2us, safely between1us and2us after binary64 rounding/formatting. Row2 prefix1us fails; row3 prefix2us passes and contributes1us. Fault1us of4us,25%.",
    offsets=PULSE,
    holds=HOLDS,
    raw="00111",
    confirmed="00011",
    fault_us=1,
    covered_us=4,
    confirm_min=2e-8,
)
add(
    "gap-exact-hour-microsecond-origin",
    "At row2, interval3,600,000,000us equals1h and is covered whole. Its3600s exceeds900s confirmation; next1us+1us also fault. Fault3,600,000,002us; covered/active3,600,000,004us.",
    offsets=[0, 1, 2, 3_600_000_002, 3_600_000_003, 3_600_000_004],
    holds=[1, 1, 3_600_000_000, 1, 1, 0],
    raw="001111",
    confirmed="001111",
    fault_us=3_600_000_002,
    covered_us=3_600_000_004,
)
add(
    "gap-one-hour-plus-one-us",
    "Row2 interval3,600,000,001us exceeds1h by1us: hold0 and next-row streak reset. Remaining eligible fault holds1us+1us cannot reach900s. Fault0, covered/active4us.",
    offsets=[0, 1, 2, 3_600_000_003, 3_600_000_004, 3_600_000_005],
    holds=[1, 1, 0, 1, 1, 0],
    raw="001111",
    confirmed="000000",
    fault_us=0,
    covered_us=4,
)
add(
    "gap-breaks-one-us-prefix",
    "Row2 contributes1us below1.2us threshold. Row3 has a3,600,000,001us gap, hold0. Row4 resets to1us and must still fail; rows5/6 contribute1us each after prefix reaches2us. Fault2us of6us,100/3%.",
    offsets=[0, 1, 2, 3, 3_600_000_004, 3_600_000_005, 3_600_000_006, 3_600_000_007],
    holds=[1, 1, 1, 0, 1, 1, 1, 0],
    raw="00111111",
    confirmed="00000111",
    fault_us=2,
    covered_us=6,
    confirm_min=2e-8,
)
for identifier, origin in [
    ("fractional-current-origin", "2026-01-01T00:00:00.123456+00:00"),
    ("pre-epoch-crossing-origin", "1969-12-31T23:59:59.999998+00:00"),
    ("wide-past-fractional-origin", "0001-01-01T00:00:00.123456+00:00"),
    ("wide-future-fractional-origin", "9999-12-31T23:59:59.123456+00:00"),
]:
    add(
        identifier,
        "Translate the exact five-observation1us pattern without altering differences. With1.2us confirmation, fault1us of4us,25%. Absolute/fractional/pre-epoch origin must not collapse microseconds through float epoch conversion.",
        offsets=PULSE,
        holds=HOLDS,
        raw="00111",
        confirmed="00011",
        fault_us=1,
        covered_us=4,
        confirm_min=2e-8,
        origin=origin,
    )


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    base = ROOT / "_generated/hand.json"
    hand = dict(
        status="FROZEN HAND BEFORE NEW SOURCE QUERIES OR CANDIDATE EXECUTION",
        sourceCommit="16b34032255f76fc4ff527c094c1b63f6f7085bd",
        original35HandSha256=hashlib.sha256(base.read_bytes()).hexdigest(),
        cases=CASES,
        interpretation="Nominal poll300 remains the startup-row parameter; actual intervals may be irregular. No dt>=poll floor is invented.",
        rounding="Tiny confirmation choices straddle1us with large margins; no exact equality of decimal1e-8 to its stored binary64 value is asserted.",
        sourceScope="Original timestamp/NUMERIC SQL. Wide years do not imply pandas timestamp support or actual historical equipment.",
    )
    files = []
    for case in CASES:
        folder = OUT / "cases" / case["id"]
        folder.mkdir(parents=True, exist_ok=True)
        for name, value in [
            ("request", case["request"]),
            ("hand", case["hand"]),
            ("expected-rational", case["expectedSourceAggregateRational"]),
        ]:
            path = folder / (name + ".json")
            path.write_text(json.dumps(value, indent=2) + "\n")
            files.append(path)
    path = OUT / "hand.json"
    path.write_text(json.dumps(hand, indent=2) + "\n")
    files.append(path)
    pins = [
        dict(path=p.relative_to(ROOT).as_posix(), sha256=hashlib.sha256(p.read_bytes()).hexdigest())
        for p in files
    ]
    (OUT / "freeze.json").write_text(
        json.dumps(
            dict(cases=len(CASES), files=pins, sourceExecuted=False, candidateExecuted=False),
            indent=2,
        )
        + "\n"
    )
    print("Frozen time/scale hand cases", len(CASES))


if __name__ == "__main__":
    main()
