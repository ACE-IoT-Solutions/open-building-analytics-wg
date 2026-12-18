"""Unlinked request-local logical clock and actual produced-index ownership.

Callbacks are private factory products from authenticated DATA and fixed Source
formatting, never request fields. No original/candidate evaluator is accepted.
The class stores no caller tick array and cannot copy caller labels onto outputs.
"""

from dataclasses import dataclass
from datetime import timezone
from typing import Any, Callable

from clock_ticks_proposed import ClockFault, MAXIMUM, NAT, ProviderOffset, TransitionTable


TableForUnit = Callable[[str], TransitionTable]
StampRenderer = Callable[[int, str, int | None], str]


def utc_wall(value: int, table: TransitionTable, offset: ProviderOffset) -> tuple[int, int]:
    """Source Localizer160–202, for a non-NaT UTC storage value.

    A wall result equal to the integer NaT sentinel is a valid rendering value;
    only the original stored UTC sentinel denotes missingness here. The offset
    must not be silently wrapped or the wall label replaced with another century.
    """
    if not table.cached or (table.has_rule and value > table.last_cached_wall):
        delta = offset(value, table.unit, False, -1)
    else:
        delta = table.offset_at_utc(value)
    wall = value + delta
    if wall < NAT or wall > MAXIMUM:
        raise ClockFault(
            "out_of_bounds", value, table.unit, "overflow" if delta > 0 else "underflow"
        )
    return wall, delta


@dataclass(frozen=True)
class ProducedIndex:
    actual: Any
    owner: "LogicalClock"


@dataclass(frozen=True)
class ProducedSeries:
    """Pairs values and the actual index of one native-produced series."""

    actual: Any
    owner: "LogicalClock"

    def index(self) -> ProducedIndex:
        return ProducedIndex(self.actual.index, self.owner)


@dataclass(frozen=True)
class LogicalClock:
    source_timezone_label: str | None
    source_provider_label: str
    data_sha256: str | None
    table_for_unit: TableForUnit
    offset: ProviderOffset
    render_stamp: StampRenderer

    @property
    def aware(self) -> bool:
        return self.source_timezone_label is not None

    def require_index_owner(self, produced: ProducedIndex) -> None:
        """Internal invariant, not a new caller timezone restriction.

        Aware carrier storage is created with the explicit UTC singleton after
        owned localization. Naive carrier storage stays naive. Library-produced
        subsets/reorders are rendered from their own storage, never positions in
        a remembered input. Explicit binding comes from the frame call graph,
        not a global provider lookup. It is kept outside pandas attrs, whose
        deepcopy/merge semantics must remain the caller's original semantics.
        """
        if produced.owner is not self:
            raise AssertionError("Produced index belongs to a different request clock")
        index = produced.actual
        if (self.aware and index.tz is not timezone.utc) or (
            not self.aware and index.tz is not None
        ):
            raise AssertionError("Produced index lost its request-local logical clock owner")

    def timestamp(self, value: int, unit: str) -> str:
        """Source str(Timestamp) label for actual UTC/naive storage."""
        if value == NAT:
            return "NaT"
        if self.aware:
            wall, delta = utc_wall(value, self.table_for_unit(unit), self.offset)
        else:
            wall, delta = value, None
        return self.render_stamp(wall, unit, delta)

    def datetime_index_record(self, produced: ProducedIndex, scalar_record, pd, np) -> dict:
        self.require_index_owner(produced)
        index = produced.actual
        unit = index.unit
        dtype = (
            "datetime64[" + unit + ", " + self.source_timezone_label + "]"
            if self.source_timezone_label is not None
            else "datetime64[" + unit + "]"
        )
        return {
            "kind": "datetime",
            "unit": unit,
            "timezone": self.source_timezone_label,
            "dtype": dtype,
            "ticks": [str(int(value)) for value in index.asi8],
            "name": scalar_record(index.name, pd, np),
        }

    def actual_index_record(
        self, produced: ProducedIndex, ordinary_index_record, scalar_record, pd, np
    ) -> dict:
        if produced.owner is not self:
            raise AssertionError("Produced index belongs to a different request clock")
        index = produced.actual
        if isinstance(index, pd.DatetimeIndex):
            return self.datetime_index_record(produced, scalar_record, pd, np)
        # Numeric/object labels are their actual output labels. Scalar Timestamp
        # parsing for those labels remains its distinct Source compatibility lane.
        return ordinary_index_record(index, pd, np)

    def index_timestamp(self, produced: ProducedIndex, position: int) -> str:
        """Formats the selected actual produced index value, without caller lookup."""
        self.require_index_owner(produced)
        index = produced.actual
        return self.timestamp(int(index.asi8[position]), index.unit)
