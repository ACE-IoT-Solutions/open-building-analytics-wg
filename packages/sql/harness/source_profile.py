"""PostgreSQL-only Source dispatch and clock plotting transport; no FDD arithmetic."""

from dataclasses import dataclass
from pathlib import Path
import struct
from packages.sql.openfdd_profile.api import evaluate_with_diagnostics
from packages.sql.openfdd_profile.binding import validate_card
from packages.sql.openfdd_profile.source import PROFILE_ID, registry
from packages.sql.openfdd_profile.transport import ProfileError, read_csv
from packages.sql.openfdd_profile.codec import CodecError, microseconds_from_float


@dataclass
class SourceRows:
    timestamps: list[str]
    columns: dict[str, list[float | str | None]]


def is_source(card: dict) -> bool:
    return "profile" in card.get("pipeline", {})


def validate(card: dict) -> None:
    profile = next((p for p in registry()["rules"] if p["cardId"] == card["id"]), None)
    if profile is None or card["pipeline"]["profile"].get("id") != PROFILE_ID:
        raise ProfileError("unknown_rule", "No native SQL Source binding", "/ruleId")
    validate_card(card, profile)


def load(path: Path) -> SourceRows:
    return SourceRows(*read_csv(path))


def evaluate(
    card: dict, rows: object, overrides: dict, engine: str, dsn: str | None, root: Path
) -> dict:
    validate(card)
    if engine != "postgres":
        raise ProfileError("unsupported_engine", "This Source profile requires PostgreSQL 17")
    if not isinstance(rows, SourceRows):
        raise ProfileError("invalid_input", "Source rows require original UTC clock transport")
    result = evaluate_with_diagnostics(
        card["id"], rows.timestamps, rows.columns, overrides, root=root, dsn=dsn
    )
    evidence = result["sourceExecution"]
    coordinates = [
        struct.unpack(">d", bytes.fromhex(token))[0]
        for token in evidence["clockUnixSecondsFloat64Hex"]
    ]
    available = all(a < b for a, b in zip(coordinates, coordinates[1:]))
    try:
        available = available and [microseconds_from_float(v) for v in coordinates] == [
            int(v) for v in evidence["clockMicroseconds"]
        ]
    except CodecError:
        available = False
    result["timeline"] = dict(
        timestamps=coordinates if available else [],
        raw=result["raw"] if available else [],
        confirmed=result["confirmed"] if available else [],
    )
    evidence["nativeSqlWitness"] = result.pop("executionDiagnostics")
    return result
