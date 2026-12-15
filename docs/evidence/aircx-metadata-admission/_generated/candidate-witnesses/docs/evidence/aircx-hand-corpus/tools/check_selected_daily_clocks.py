"""Verify hand calendar coordinates against pinned IANA clock admission only."""

import json
from pathlib import Path
import sys
from typing import TypedDict, cast

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "aircx-condition-cases/tools"))
from aircx_static import inspect_request, CONDITIONS  # noqa: E402


class ClockInspection(TypedDict):
    ticks: list[str]
    calendarContexts: list[dict[str, str]]


TZIF = Path("/tmp/oba-aircx-calendar-source-20261214/compiled")
count = 0
for folder in sorted((ROOT / "cases").iterdir()):
    case = json.loads((folder / "case.json").read_text())
    kind = CONDITIONS[case["conditionId"]]["resultKind"]
    if kind == "window":
        continue
    assert kind == "local-date", "unknown metadata result kind must fail"
    expected = json.loads((folder / "expected.json").read_text())
    table = {"columns": case["input"]["columns"], "rows": []}
    for block in case["input"]["blocks"]:
        for index in range(block["repeat"]):
            table["rows"].append(
                {
                    "epochMicroseconds": str(
                        int(block["startMicroseconds"])
                        + index * int(block["stepMicroseconds"])
                    ),
                    "values": block["values"],
                }
            )
    static = cast(
        ClockInspection,
        inspect_request(
            case["conditionId"],
            case["binding"],
            table,
            case["parameters"],
            pinned_timezones=TZIF,
        ),
    )
    contexts = dict(zip(static["ticks"], static["calendarContexts"], strict=True))
    for item in (
        expected["envelope"]["completedRecords"] + expected["envelope"]["pendingState"]
    ):
        hand = item["calendar"]
        actual = contexts[item["bounds"]["firstSampleMicros"]]
        for key in ["localDate", "startMidnightMicros", "endMidnightMicros"]:
            assert hand[key] == actual[key], (folder.name, key)
    literal_dates = []
    for block in expected["observationBlocks"]:
        literal_dates.extend([block["value"]["localDate"]] * block["repeat"])
    assert literal_dates == [c["localDate"] for c in static["calendarContexts"]]
    count += 1
print(
    json.dumps(
        {
            "dailyCaseClockChecksPassed": count,
            "iana": "2025b",
            "conditionEvaluation": False,
        }
    )
)
