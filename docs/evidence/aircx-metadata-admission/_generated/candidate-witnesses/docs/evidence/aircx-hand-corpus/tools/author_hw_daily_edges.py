"""Additional literal daily/EOF/clock facts; never evaluates measurements."""

from pathlib import Path
from copy import deepcopy
import json
import sys

B = Path("/tmp/oba-aircx-hand-corpus-20261214/docs/evidence/aircx-hand-corpus")
sys.path.insert(0, str(B.parent / "aircx-condition-cases/tools"))
from aircx_parameters import resolve_parameters  # noqa: E402
from aircx_static import CONDITIONS  # noqa: E402


def write(c, x):
    d = B / "cases" / c["id"]
    d.mkdir()
    for n, o in [("case.json", c), ("expected.json", x)]:
        (d / n).write_text(json.dumps(o, ensure_ascii=False, indent=2) + "\n")


for prefix, target in [
    ("hw-daily-pressure", "loopPressureTarget"),
    ("hw-daily-supply", "supplyWaterTemperatureTarget"),
]:
    folder = B / "cases" / f"{prefix}-fault"
    a = json.loads((folder / "case.json").read_text())
    e = json.loads((folder / "expected.json").read_text())
    v = deepcopy(a["input"]["blocks"][0]["values"])
    collector = e["envelope"]["completedRecords"][0]["collectorId"]
    unit = e["envelope"]["completedRecords"][0]["metrics"]["targetRange"]["unit"]
    normal = e["observationBlocks"][0]["value"]
    off = deepcopy(normal)
    off.update(
        proof="off",
        parentEligibility="excluded",
        collectionEligibility="excluded",
        dailyEligibility="excluded",
        reason="proof_off",
    )
    offv = {
        k: ("AHU-A" if k == "equipment_id" else 0 if k == "proof" else None) for k in v
    }
    # Factual empty target evidence must not become a numeric range or a verdict.
    c = deepcopy(a)
    x = deepcopy(e)
    c.update(
        id=prefix + "-absent-selected-target",
        kind="missing",
        title="Absent selected target preserves parent count but has zero target evidence",
    )
    c["binding"]["optionalTargets"][target] = {
        "kind": "absent",
        "reason": "Explicitly uncommissioned selected target",
    }
    c["input"]["columns"].remove("target")
    c["input"]["blocks"][0]["values"].pop("target")
    c["basis"]["derivation"] = (
        "The complete observed UTC day has288 eligible parents, but selected target is explicitly absent. No target cohort/ID is invented. targetEligibleCount0 is factual, targetRange unavailable/target_unavailable, and day is not_assessed/missing_evidence. The range comparison is skipped. Other daily targets/ordinary leaves are not implicitly missing. Destination midnight belongs only to new pending date."
    )
    r = x["envelope"]["completedRecords"][0]
    r.update(status="not_assessed", reason="missing_evidence")
    r["calendar"]["qualityIssues"] = ["missing_evidence"]
    r["metrics"]["targetRange"] = {
        "state": "unavailable",
        "reason": "target_unavailable",
        "unit": unit,
    }
    r["metrics"]["targetEligibleCount"].update(value=0, wireHex="0x0.0p+0")
    r["components"][0].update(state="not_evaluated", reason="missing_evidence")
    for ob in x["observationBlocks"]:
        ob["value"].update(
            collectionEligibility="unknown",
            dailyEligibility="unknown",
            reason="missing_evidence",
            unavailableCohortIds=[],
        )
    x["envelope"]["pendingState"][0]["qualityIssues"] = [
        "incomplete_day",
        "missing_evidence",
    ]
    x["envelope"]["pendingState"][0]["calendar"]["qualityIssues"] = [
        "incomplete_day",
        "missing_evidence",
    ]
    x["envelope"]["parameterEvidence"] = resolve_parameters(
        CONDITIONS[c["conditionId"]], c["binding"], {}
    )["evidence"]
    write(c, x)
    # Twenty selected eligible rows across an otherwise knownOFF full day are legal.
    for count, excluded, start, hexcount, label in [
        (20, 268, "80400000000", "0x1.4000000000000p+4", "twenty-eligible"),
        (19, 269, "80700000000", "0x1.3000000000000p+4", "nineteen-eligible"),
    ]:
        c = deepcopy(a)
        x = deepcopy(e)
        c.update(
            id=prefix + "-" + label,
            kind="boundary",
            title=f"Observed complete day with exactly{count} eligible targets",
        )
        c["input"]["blocks"] = [
            {
                "startMicroseconds": "0",
                "stepMicroseconds": "300000000",
                "repeat": excluded,
                "values": offv,
            },
            {
                "startMicroseconds": start,
                "stepMicroseconds": "300000000",
                "repeat": count + 1,
                "values": v,
            },
        ]
        c["basis"]["derivation"] = (
            f"All288 prior-date timestamps are observed from midnight without a gap. First{excluded} knownOFF rows exclude before reading null globals/targets. Remaining{count} knownON rows have complete eligible parents and finite constant target; destination midnight is new date. Parent/target counts are exactly{count}. "
            + (
                "Equality20 meets inclusive minimum; known range0 gives fault."
                if count == 20
                else "Count19 is below20: retain actual range0 but skip comparison; not_assessed/insufficient_count, never healthy evidence."
            )
        )
        r = x["envelope"]["completedRecords"][0]
        for name in ["parentEligibleCount", "targetEligibleCount"]:
            r["metrics"][name].update(value=count, wireHex=hexcount)
        if count == 19:
            r.update(status="not_assessed", reason="insufficient_count")
            r["calendar"]["qualityIssues"] = ["insufficient_count"]
            r["components"][0].update(
                state="not_evaluated", reason="insufficient_count"
            )
        dest = deepcopy(normal)
        dest["localDate"] = "1970-01-02"
        x["observationBlocks"] = [
            {"repeat": excluded, "value": off},
            {"repeat": count, "value": normal},
            {"repeat": 1, "value": dest},
        ]
        write(c, x)
    # Midnight never comes from EOF; the suspicious range is not a completed fault.
    c = deepcopy(a)
    x = deepcopy(e)
    c.update(
        id=prefix + "-eof-no-midnight",
        kind="gate-off",
        title="EOF before observed date closure remains pending only",
    )
    c["input"]["blocks"][0]["repeat"] = 288
    c["basis"]["derivation"] = (
        "Exactly288 complete eligible rows cover UTC midnight through23:55. EOF has no new original timestamp. No midnight/date closure is synthesized: completedRecords is empty despite known constant target values. The actual288-row observed date remains pending/incomplete_day, preserving bounds0..86100s. This is not a healthy/fault completed outcome."
    )
    x["envelope"].update(inputCount=288, completedRecords=[])
    x["envelope"]["pendingState"][0].update(
        bounds={
            "firstSampleMicros": "0",
            "lastSampleMicros": "86100000000",
            "sampleCount": 288,
            "spanMicroseconds": "86100000000",
        },
        calendar={
            "localDate": "1970-01-01",
            "timezone": "UTC",
            "startMidnightMicros": "0",
            "endMidnightMicros": "86400000000",
            "qualityIssues": ["incomplete_day"],
        },
    )
    x["observationBlocks"] = [{"repeat": 288, "value": normal}]
    write(c, x)
    # Literal IANA2025b facts already authored in the23 independent clock controls.
    for label, start, last, end, nextend, count, span, date, nextdate, hexcount in [
        (
            "spring23",
            "1772946000000000",
            "1773028500000000",
            "1773028800000000",
            "1773115200000000",
            276,
            "82500000000",
            "2026-03-08",
            "2026-03-09",
            "0x1.1400000000000p+8",
        ),
        (
            "fall25",
            "1793505600000000",
            "1793595300000000",
            "1793595600000000",
            "1793682000000000",
            300,
            "89700000000",
            "2026-11-01",
            "2026-11-02",
            "0x1.2c00000000000p+8",
        ),
    ]:
        c = deepcopy(a)
        x = deepcopy(e)
        c.update(
            id=prefix + "-" + label,
            kind="irregular",
            title="New York " + label + " observed local-date closure",
        )
        c["binding"]["reportingTimezone"] = "America/New_York"
        c["input"]["blocks"][0].update(startMicroseconds=start, repeat=count + 1)
        c["basis"]["derivation"] = (
            f"Pinned IANA2025b New York bounds are{start} through{end}µs on{date}. Original300-second observations yield{count} prior-date rows, with last{last}, observed span{span}µs. Next midnight is actually observed at{end}; prior date closes before new-row quality. Every parent/target row is eligible and constant, so known range0 gives fault. No assumed24-hour denominator; both repeated fall hours are retained as distinct UTC observations. New date remains pending."
        )
        r = x["envelope"]["completedRecords"][0]
        r["bounds"].update(
            firstSampleMicros=start,
            lastSampleMicros=last,
            sampleCount=count,
            spanMicroseconds=span,
        )
        r["emittedAtMicros"] = end
        r["calendar"].update(
            localDate=date,
            timezone="America/New_York",
            startMidnightMicros=start,
            endMidnightMicros=end,
        )
        for name in ["parentEligibleCount", "targetEligibleCount"]:
            r["metrics"][name].update(value=count, wireHex=hexcount)
        p = x["envelope"]["pendingState"][0]
        p["bounds"].update(firstSampleMicros=end, lastSampleMicros=end)
        p["calendar"].update(
            localDate=nextdate,
            timezone="America/New_York",
            startMidnightMicros=end,
            endMidnightMicros=nextend,
        )
        x["envelope"]["inputCount"] = count + 1
        day = deepcopy(normal)
        day["localDate"] = date
        dest = deepcopy(normal)
        dest["localDate"] = nextdate
        x["observationBlocks"] = [
            {"repeat": count, "value": day},
            {"repeat": 1, "value": dest},
        ]
        write(c, x)
