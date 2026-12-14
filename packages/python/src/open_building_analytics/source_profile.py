"""Public batch dispatch and plotting-clock transport, never source predicate arithmetic."""

import csv
from pathlib import Path
import struct
import pandas as pd
from .core.result import RuleResult
from .core.csv_ingress import _cell
from .openfdd_profile import evaluate_with_diagnostics
from .openfdd_profile._codec import CodecError, microseconds_from_float


def evaluate_batch(card: dict, frame: pd.DataFrame, params: dict | None) -> RuleResult:
    captured = evaluate_with_diagnostics(card, frame, params)
    evidence = captured["sourceExecution"]
    coordinates = [
        struct.unpack(">d", bytes.fromhex(token))[0]
        for token in evidence["clockUnixSecondsFloat64Hex"]
    ]
    ticks = [int(token) for token in evidence["clockMicroseconds"]]
    available = all(a < b for a, b in zip(coordinates, coordinates[1:]))
    try:
        available = available and [microseconds_from_float(value) for value in coordinates] == ticks
    except CodecError:
        available = False
    timeline = {
        "timestamps": coordinates if available else [],
        "raw": captured["raw"] if available else [],
        "confirmed": captured["confirmed"] if available else [],
    }
    return RuleResult(
        raw=captured["raw"],
        confirmed=captured["confirmed"],
        summary=captured["summary"],
        diagnostics=captured["diagnostics"],
        timeline=timeline,
        profileId=captured["profileId"],
        sourceSummary=captured["sourceSummary"],
        sourceExecution=evidence,
    )


def read_source_csv(path: str | Path) -> pd.DataFrame:
    """Preserve the original clock/equipment labels before the Source typed boundary."""
    with Path(path).open(encoding="utf-8", newline="") as handle:
        reader = csv.reader(handle)
        headers = next(reader, [])
        if len(headers) != len(set(headers)) or "timestamp_utc" not in headers:
            raise CodecError("invalid_columns", "Unique headers and timestamp_utc required")
        rows = list(reader)
    for index, row in enumerate(rows):
        if len(row) != len(headers):
            raise CodecError(
                "invalid_shape", "CSV row width differs from headers", f"/rows/{index}"
            )
    clock = headers.index("timestamp_utc")
    return pd.DataFrame(
        {
            name: [row[index] if name == "equipment_id" else _cell(row[index]) for row in rows]
            for index, name in enumerate(headers)
            if index != clock
        },
        index=pd.Index([row[clock] for row in rows], dtype=object),
    )
