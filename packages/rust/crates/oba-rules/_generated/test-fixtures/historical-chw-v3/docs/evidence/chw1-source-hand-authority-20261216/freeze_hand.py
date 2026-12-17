"""Materialize predeclared hand arithmetic; never import a detector or upstream oracle."""

from datetime import datetime, timedelta, timezone
from fractions import Fraction
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
COLUMNS = [
    "supply_chilled_water_temperature",
    "return_chilled_water_temperature",
    "chilled_water_pump_command",
    "pump_operating_status",
    "chiller_operating_status",
    "chiller_electric_current",
    "chiller_electric_power",
    "chilled_water_volume_flow_rate",
    "operating_status",
]
BASE = dict(zip(COLUMNS, [6, 7, None, 1, None, None, None, None, 1], strict=True))
CASES = []


def ratio(value):
    if value is None:
        return None
    return [value.numerator, value.denominator]


def add(
    identifier,
    kind,
    explanation,
    *,
    changes=None,
    times=None,
    poll=300,
    overrides=None,
    raw="001111",
    confirmed="000011",
    startup="001111",
    proof="111111",
    holds=None,
    fault=300,
    covered=1500,
    active=1500,
    no_proof=False,
    scope="single-equipment SQL-primary admitted-domain draft",
):
    # All flags, holds and totals below are independently declared literal hand inputs.
    times = [0, 300, 600, 900, 1200, 1500] if times is None else times
    rows = []
    for i, offset in enumerate(times):
        row = dict(BASE)
        for key, value in (changes or {}).items():
            row[key] = value[i] if isinstance(value, list) else value
        timestamp = datetime(2026, 1, 1, tzinfo=timezone.utc) + timedelta(seconds=offset)
        rows.append(dict(equipment_id="CHW-HAND", timestamp_utc=timestamp.isoformat(), **row))
    assert len(raw) == len(confirmed) == len(startup) == len(proof) == len(rows)
    values = (
        None
        if not rows
        else dict(
            equipment_id="CHW-HAND",
            fault_hours=None if no_proof else ratio(Fraction(fault, 3600)),
            covered_hours=ratio(Fraction(0 if no_proof else covered, 3600)),
            active_hours=ratio(Fraction(0 if no_proof else active, 3600)),
            fault_pct=None
            if no_proof
            else ratio(Fraction(100 * fault, active) if active else Fraction(0)),
        )
    )
    CASES.append(
        dict(
            id=identifier,
            kind=kind,
            scope=scope,
            request=dict(pollSeconds=poll, sourceTunerOverrides=overrides or {}, rows=rows),
            hand=dict(
                arithmetic=explanation,
                rawBits=raw,
                confirmedBits=confirmed,
                startupOkBits=startup,
                physicalProofBits=proof,
                heldSeconds=holds if holds is not None else [300, 300, 300, 300, 300, 0],
                faultSeconds=fault,
                coveredSeconds=0 if no_proof else covered,
                activeSeconds=0 if no_proof else active,
                noRunProof=no_proof,
            ),
            expectedSourceAggregateRational=values,
            expectedDecimalWire="Pending separately authorized original PG probe; no invented scale text.",
        )
    )


add(
    "healthy",
    "healthy",
    "R-S=10-6=4 >=2.222222. Five300s holds=1500s; no fault.",
    changes={"return_chilled_water_temperature": 10},
    raw="000000",
    confirmed="000000",
    fault=0,
)
add(
    "fault",
    "fault",
    "R-S=1<2.222222. Startup admits row2. Fault prefix300,600,900 reaches900 at row4; only row4 has300s confirmed hold.300/1500=20%.",
)
add(
    "boundary-delta-equal",
    "boundary",
    "8-6=2, equal min_dt2; strict < is false.",
    changes={"return_chilled_water_temperature": 8},
    overrides={"min_dt": 2},
    raw="000000",
    confirmed="000000",
    fault=0,
)
add(
    "missing-temperature-null",
    "missing",
    "All return temperatures NULL makes raw0, but SQL still covers all1500s and resolved-on denominator1500s.",
    changes={"return_chilled_water_temperature": None},
    raw="000000",
    confirmed="000000",
    fault=0,
)
add(
    "gap-breaks-confirmation-not-startup",
    "gap",
    "900→5100 is4200s>3600, so its hold0 and next row starts a new confirmation streak. Row-count startup does not reset. Only row6 holds300s confirmed; six300s holds=1800s, percentage50/3.",
    times=[0, 300, 600, 900, 5100, 5400, 5700, 6000],
    raw="00111111",
    confirmed="00000011",
    startup="00111111",
    proof="11111111",
    holds=[300, 300, 300, 0, 300, 300, 300, 0],
    fault=300,
    covered=1800,
    active=1800,
)
add(
    "gate-off",
    "gate_off",
    "Resolved operating_status0 is present, so no_run_proof0; mandatory gate suppresses all raw. Coverage1500s, active0; SQL COALESCE gives0%.",
    changes={"operating_status": 0},
    raw="000000",
    confirmed="000000",
    fault=0,
    active=0,
)
add(
    "irregular",
    "irregular",
    "Third sample at120s passes row-count startup. Eligible fault holds300+600 reach900 at row3; its full600s and next300+300 count. Fault1200s/active1620s gives2000/27%.",
    times=[0, 60, 120, 420, 1020, 1320, 1620],
    raw="0011111",
    confirmed="0001111",
    startup="0011111",
    proof="1111111",
    holds=[60, 60, 300, 600, 300, 300, 0],
    fault=1200,
    covered=1620,
    active=1620,
)
add(
    "resolved-proof-all-null",
    "missing",
    "COUNT(operating_status)=0 with gate1 triggers group-wide NULL fault/pct and covered=active0, even with physical pump1.",
    changes={"operating_status": None},
    raw="000000",
    confirmed="000000",
    fault=0,
    no_proof=True,
)
add(
    "physical-proof-known-off",
    "gate_off",
    "First present pump status0 suppresses later chiller status1. Resolved status1 still gives active1500s; physical proof never on.",
    changes={"pump_operating_status": 0, "chiller_operating_status": 1},
    raw="000000",
    confirmed="000000",
    startup="000000",
    proof="000000",
    fault=0,
)
add(
    "rowwise-null-proof-fallback",
    "boundary",
    "Pump NULL at rows1,2 falls through to chiller1 on those rows; pump1 wins elsewhere. SQL physical proof is1 throughout; default fault300s.",
    changes={"pump_operating_status": [1, None, None, 1, 1, 1], "chiller_operating_status": 1},
)
add(
    "resolved-only-proof-fallback",
    "boundary",
    "No separate physical proof; SQL falls back to operating_status1 and preserves default300s fault.",
    changes={"pump_operating_status": None},
)
for role, threshold, above in [
    ("chiller_electric_current", 0.5, 0.500001),
    ("chiller_electric_power", 0.5, 0.500001),
    ("chilled_water_volume_flow_rate", 0.0630902, 0.0630903),
    ("chilled_water_pump_command", 0.5, 0.500001),
]:
    add(
        role + "-equal",
        "boundary",
        f"First present {role} equals{threshold}; strict > is false and suppresses later resolved status1. Fault0, covered=active1500s.",
        changes={"pump_operating_status": None, role: threshold},
        raw="000000",
        confirmed="000000",
        startup="000000",
        proof="000000",
        fault=0,
    )
    add(
        role + "-above",
        "boundary",
        f"First present {role}={above}>{threshold}, so on continuously; default300s fault.",
        changes={"pump_operating_status": None, role: above},
    )
add(
    "flow-between-pandas-and-sql-thresholds",
    "boundary",
    "Flow0.06 is below SQL0.0630902 but above pandas hydronic0.05; SQL fault0, all1500s covered/active.",
    changes={"pump_operating_status": None, "chilled_water_volume_flow_rate": 0.06},
    raw="000000",
    confirmed="000000",
    startup="000000",
    proof="000000",
    fault=0,
)
add(
    "command-between-pandas-and-sql-thresholds",
    "boundary",
    "Command fraction0.1 is below SQL0.5 but above pandas0.05; no percent normalization is assumed. SQL fault0.",
    changes={"pump_operating_status": None, "chilled_water_pump_command": 0.1},
    raw="000000",
    confirmed="000000",
    startup="000000",
    proof="000000",
    fault=0,
)
add(
    "gate-disabled-no-physical-proof",
    "gate_off",
    "require_run_proof0 bypasses resolved gate and no-run-proof group override, but physical NULL still forces raw0. SQL coverage=active1500s.",
    changes={"operating_status": None, "pump_operating_status": None},
    overrides={"require_run_proof": 0},
    raw="000000",
    confirmed="000000",
    startup="000000",
    proof="??????",
    fault=0,
)
add(
    "gate-disabled-physical-on",
    "boundary",
    "require_run_proof0 permits resolved status0; physical pump1 and startup still required. Default300s fault, active1500s.",
    changes={"operating_status": 0},
    overrides={"require_run_proof": 0},
)
add(
    "legacy-gate-disabled",
    "boundary",
    "SQL legacy require_operational_gate0 becomes require_run_proof0; it does NOT remove physical proof/startup. Default300s fault. Pandas legacy switch is separate.",
    changes={"operating_status": 0},
    overrides={"require_operational_gate": 0},
)
add(
    "new-name-wins-legacy",
    "boundary",
    "SQL discards legacy1 when explicit new0 exists; resolved status0 permitted but physical startup remains. Default300s fault.",
    changes={"operating_status": 0},
    overrides={"require_operational_gate": 1, "require_run_proof": 0},
)
add(
    "confirm-zero",
    "boundary",
    "confirm_min0 gives threshold0. Every raw1 counts, including last zero-held row; three300s eligible holds=900s,60%.",
    overrides={"confirm_min": 0},
    confirmed="001111",
    fault=900,
)
add(
    "confirm-sixty-minutes",
    "boundary",
    "confirm_min60 gives3600s; fault streak has only900s eligible hold. No confirmed rows.",
    overrides={"confirm_min": 60},
    confirmed="000000",
    fault=0,
)
add(
    "delta-just-below",
    "boundary",
    "7.99999-6 is strictly below min_dt2 by a wide representable margin; default300s fault.",
    changes={"return_chilled_water_temperature": 7.99999},
    overrides={"min_dt": 2},
)
add(
    "delta-just-above",
    "boundary",
    "8.00001-6 is strictly above min_dt2; raw false.",
    changes={"return_chilled_water_temperature": 8.00001},
    overrides={"min_dt": 2},
    raw="000000",
    confirmed="000000",
    fault=0,
)
add(
    "gap-exact-limit",
    "boundary",
    "600→4200=3600s exactly is covered, not a gap. Row2 immediately credits its full3600s at threshold900; next300+300 yield fault4200s,covered4800s,87.5%.",
    times=[0, 300, 600, 4200, 4500, 4800],
    confirmed="001111",
    holds=[300, 300, 3600, 300, 300, 0],
    fault=4200,
    covered=4800,
    active=4800,
)
add(
    "gap-over-limit",
    "boundary",
    "600→4201=3601s exceeds limit. Fault prefix is0 before gap, then300+300<900; fault0. Four300s holds cover1200s.",
    times=[0, 300, 600, 4201, 4501, 4801],
    confirmed="000000",
    holds=[300, 300, 0, 300, 300, 0],
    fault=0,
    covered=1200,
    active=1200,
)
add(
    "poll-six-hundred",
    "boundary",
    "Nominal600s cadence gives ceil900/600=2 startup rows; raw starts row1. Prefix600 then1200 crosses900 at row2, and rows2–4 each hold600: fault1800s/covered3000s=60%.",
    times=[0, 600, 1200, 1800, 2400, 3000],
    poll=600,
    raw="011111",
    confirmed="001111",
    startup="011111",
    holds=[600, 600, 600, 600, 600, 0],
    fault=1800,
    covered=3000,
    active=3000,
)
add(
    "poll-nine-hundred",
    "boundary",
    "Nominal900s gives one startup row; row0 is eligible and its900s hold reaches confirmation. All five900s holds fault:4500s,100%.",
    times=[0, 900, 1800, 2700, 3600, 4500],
    poll=900,
    raw="111111",
    confirmed="111111",
    startup="111111",
    holds=[900, 900, 900, 900, 900, 0],
    fault=4500,
    covered=4500,
    active=4500,
)
add(
    "singleton-zero-hold",
    "boundary",
    "One sample, nominal900s, confirmation0: raw/confirmed1 but held0. A group exists with five zero/identity outputs; zero hours is not a physical-health verdict.",
    times=[0],
    poll=900,
    overrides={"confirm_min": 0},
    raw="1",
    confirmed="1",
    startup="1",
    proof="1",
    holds=[0],
    fault=0,
    covered=0,
    active=0,
)
add(
    "empty",
    "missing",
    "No rows means no SQL GROUP BY result, not an equipment row of zeroes.",
    times=[],
    raw="",
    confirmed="",
    startup="",
    proof="",
    holds=[],
    fault=0,
    covered=0,
    active=0,
)


def main():
    output = ROOT / "_generated"
    hand = dict(
        status="FROZEN HAND EXPECTATIONS BEFORE ANY CANDIDATE OR UPSTREAM EXECUTION",
        sourceCommit="16b34032255f76fc4ff527c094c1b63f6f7085bd",
        target="SQL-primary CHW-1; pandas equivalence explicitly not assumed",
        rationalEncoding="[numerator,denominator], reduced; hours and percent, not JSON numeric wire or PG scale text",
        physical=dict(
            equipment="one explicitly qualified chilled-water loop",
            temperature="source DEG_C",
            flow="source L/s",
            power="source kW",
            current="A",
            command="declared dimensionless source command; no magnitude-based normalization",
            resolvedProof="explicit operating_status column, not inferred from model or physical proof",
        ),
        sourceLocator="sql/fdd/postgres/rules/chw1_low_dt.sql:7-144; original renderer:133-207",
        cases=CASES,
    )
    paths = []
    for case in CASES:
        folder = output / "cases" / case["id"]
        folder.mkdir(parents=True, exist_ok=True)
        for name, value in [
            ("request", case["request"]),
            ("hand", case["hand"]),
            ("expected-rational", case["expectedSourceAggregateRational"]),
        ]:
            path = folder / (name + ".json")
            path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n")
            paths.append(path)
    path = output / "hand.json"
    path.write_text(json.dumps(hand, indent=2, ensure_ascii=False) + "\n")
    paths.append(path)
    pins = [
        dict(path=p.relative_to(ROOT).as_posix(), sha256=hashlib.sha256(p.read_bytes()).hexdigest())
        for p in paths
    ]
    (output / "hand-freeze.json").write_text(
        json.dumps(
            dict(caseCount=len(CASES), files=pins, candidateExecuted=False, upstreamExecuted=False),
            indent=2,
        )
        + "\n"
    )
    print("Frozen literal hand cases:", len(CASES))


if __name__ == "__main__":
    main()
