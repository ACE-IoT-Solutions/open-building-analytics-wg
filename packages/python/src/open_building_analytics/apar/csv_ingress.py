"""APAR CSV transport: preserve identity labels and exact UTC nanoseconds."""

import csv
from pathlib import Path
import re

import pandas as pd

from ..core.csv_ingress import _cell
from .context import APARError

_UTC = re.compile(
    r"[0-9]{4}-(?:0[1-9]|1[0-2])-(?:0[1-9]|[12][0-9]|3[01])T"
    r"(?:[01][0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9]"
    r"(?:\.[0-9]{1,9})?(?:Z|\+00:00)",
    re.ASCII,
)


def read_apar_csv(path: str | Path) -> pd.DataFrame:
    """Parse explicit ASCII numeric cells; datetime admission remains native-owned."""
    with Path(path).open(newline="") as stream:
        reader = csv.DictReader(stream)
        fields = reader.fieldnames
        if not fields or len(fields) != len(set(fields)) or any(not name for name in fields):
            raise APARError("invalid_input", "/columns", "unique nonempty CSV headers required")
        if "timestamp_utc" not in fields:
            raise APARError("missing_column", "/columns/timestamp_utc", "UTC column required")
        rows, times = [], []
        for index, row in enumerate(reader):
            if None in row or any(value is None for value in row.values()):
                raise APARError(
                    "invalid_input", f"/rows/{index}", "CSV row width differs from headers"
                )
            text = row.pop("timestamp_utc")
            if not isinstance(text, str) or _UTC.fullmatch(text) is None:
                raise APARError(
                    "invalid_timestamp", f"/rows/{index}/timestamp", "exact UTC token required"
                )
            try:
                stamp = pd.Timestamp(text)
                stamp.value  # Check exact nanosecond representability before constructing an index.
            except (ValueError, OverflowError) as error:
                raise APARError(
                    "invalid_timestamp", f"/rows/{index}/timestamp", "invalid UTC instant"
                ) from error
            times.append(stamp)
            rows.append(
                {
                    name: value if name == "equipment_id" else _cell(value)
                    for name, value in row.items()
                }
            )
    return pd.DataFrame(
        rows,
        index=pd.DatetimeIndex(times, tz="UTC"),
        columns=pd.Index([name for name in fields if name != "timestamp_utc"]),
        dtype=object,
    )
