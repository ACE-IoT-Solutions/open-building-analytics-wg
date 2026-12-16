"""Expand authored descriptors into literal cases, never execute source/candidate logic."""

import csv
from datetime import UTC, datetime, timedelta
from fractions import Fraction
import hashlib
import io
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
from common import BASE  # noqa: E402
from gate_cases import CASES as GATES  # noqa: E402
from scalar_cases import CASES as SCALARS  # noqa: E402
from shape_cases import CASES as SHAPES  # noqa: E402
from timing_cases import CASES as TIMING  # noqa: E402

COLUMNS = ["equipment_id", "fault_hours", "covered_hours", "active_hours", "fault_pct"]


def row_expected(equipment, fs, covered, active, skip):
    if skip:
        return dict(
            equipment_id=equipment,
            fault_hours=None,
            covered_hours=0,
            active_hours=0,
            fault_pct=None,
        ), dict(fault_hours=None, covered_hours="0", active_hours="0", fault_pct=None)
    exact = dict(
        fault_hours=Fraction(fs, 3600),
        covered_hours=Fraction(covered, 3600),
        active_hours=Fraction(active, 3600),
        fault_pct=Fraction(100 * fs, active) if active else Fraction(0),
    )
    return {"equipment_id": equipment, **{k: float(v) for k, v in exact.items()}}, {
        k: str(v) for k, v in exact.items()
    }


def main():
    destination = HERE / "_generated"
    destination.mkdir(exist_ok=False)
    cases = SCALARS + GATES + TIMING + SHAPES
    assert len({c["id"] for c in cases}) == len(cases)
    records = []
    for c in cases:
        folder = destination / c["id"]
        folder.mkdir()
        rows, expected, exact = [], [], []
        offsets = (
            c["offsets"]
            if c["offsets"] is not None
            else [i * c["pollSeconds"] for i in range(c["n"])]
        )
        assert len(offsets) == c["n"]
        for equipment in c.get("equipment", [dict(id="OA-HAND", values={})]):
            for i, offset in enumerate(offsets):
                values = {**BASE, **c["values"], **equipment["values"]}
                for role, series in c["series"].items():
                    assert len(series) == c["n"]
                    values[role] = series[i]
                timestamp = (
                    (datetime(2020, 1, 1, tzinfo=UTC) + timedelta(seconds=offset))
                    .isoformat()
                    .replace("+00:00", "Z")
                )
                if i == 0 and "firstTimestamp" in c:
                    timestamp = c["firstTimestamp"]
                rows.append(
                    {
                        "equipment_id": equipment["id"],
                        "timestamp_utc": timestamp,
                        **{k: v for k, v in values.items() if k not in c["omit"]},
                    }
                )
            if not c["empty"]:
                r, fractions = row_expected(
                    equipment["id"],
                    equipment.get("faultSeconds", c["hand"]["faultSeconds"]),
                    c["hand"]["coveredSeconds"],
                    c["hand"]["activeSeconds"],
                    c["hand"]["skip"],
                )
                expected.append(r)
                exact.append(dict(equipment_id=equipment["id"], **fractions))
        request = dict(
            id=c["id"],
            kind=c["kind"],
            sourceRuleId="OA-1",
            pollSeconds=c["pollSeconds"],
            params=c["params"],
            omittedColumns=c["omit"],
            rows=rows,
        )
        expectation = dict(columns=COLUMNS, rows=expected)
        if "rendererError" in c:
            expectation = dict(rendererError=c["rendererError"])
        elif "sqlError" in c:
            expectation = dict(sqlState=c["sqlError"])
        elif "alternateFaultSeconds" in c:
            alternatives = []
            for fs in c["alternateFaultSeconds"]:
                r, f = row_expected(
                    "OA-HAND", fs, c["hand"]["coveredSeconds"], c["hand"]["activeSeconds"], False
                )
                alternatives.append(dict(rows=[r], exact=[f]))
            expectation = dict(
                sourceOrderingAmbiguous=True,
                columns=COLUMNS,
                alternatives=alternatives,
                qualification="not a deterministic golden vector; unique timestamps required",
            )
        arithmetic = dict(
            authorDeclaredSeconds=c["hand"],
            exactRationalRows=exact,
            note="No source/candidate predicate is called; numerical division only materializes these declared seconds.",
        )
        for name, value in [
            ("request.json", request),
            ("expected.json", expectation),
            ("arithmetic.json", arithmetic),
        ]:
            (folder / name).write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")
        fields = [
            "equipment_id",
            "timestamp_utc",
            *sorted({k for r in rows for k in r if k not in {"equipment_id", "timestamp_utc"}}),
        ]
        if not rows:
            fields += sorted(BASE)
        text = io.StringIO(newline="")
        writer = csv.DictWriter(text, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
        (folder / "input.csv").write_text(text.getvalue())
        records.append(
            dict(
                id=c["id"],
                kind=c["kind"],
                files={
                    p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                    for p in sorted(folder.iterdir())
                },
            )
        )
    (destination / "index.json").write_text(
        json.dumps(
            dict(
                sourceRuleId="OA-1",
                cases=records,
                status="frozen hand arithmetic BEFORE oracle; no candidate/capability claim",
            ),
            indent=2,
        )
        + "\n"
    )
    print(
        f"Prepared {len(records)} original hand cases without renderer, oracle or candidate execution"
    )


if __name__ == "__main__":
    main()
