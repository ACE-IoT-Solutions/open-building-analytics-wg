"""Explicit fixed-six SQL dispatch; metadata precedes payload and runtime access."""

from dataclasses import dataclass
from packages.sql.source_screening.binding import IDS, ScreeningSQLError, validate_card
from packages.sql.source_screening.api import (
    evaluate as native,
    implementation_version as implementation_version,
)
from packages.sql.source_screening.transport import read_csv
from packages.sql.source_screening.conformance import compare as compare


@dataclass
class ScreeningRows:
    timestamps: list
    columns: dict


def matches(card):
    return card.get("id") in IDS or "sourceScreening" in card.get("pipeline", {})


def validate(card, engine="postgres"):
    validate_card(card, card.get("id"))
    if engine != "postgres":
        raise ScreeningSQLError("unsupported_engine", "Fixed six AHU screens require PostgreSQL17")


def load(path):
    return ScreeningRows(*read_csv(path))


def evaluate(card, rows, overrides, engine, dsn, root, screening_binding):
    validate(card, engine)
    if not isinstance(rows, ScreeningRows):
        raise ScreeningSQLError("invalid_input", "Original clock/column transport required")
    return native(
        card["id"],
        rows.timestamps,
        rows.columns,
        overrides,
        screening_binding=screening_binding,
        engine=engine,
        dsn=dsn,
        root=root,
    )
