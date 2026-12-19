"""Unlinked checked tick owner; provider resolution/rendering remain separate.

Input transition arrays must be the authenticated Source-policy table, including
its beginning-of-time sentinel and recurrence coverage. This module neither
reads host timezone files nor treats a caller-provided table as trusted metadata.
No native pandas localization, datetime construction or detector call occurs here.
"""

from bisect import bisect_right
from dataclasses import dataclass
from typing import Callable

NAT = -(1 << 63)
MINIMUM = NAT + 1
MAXIMUM = (1 << 63) - 1
PER_SECOND = {"s": 1, "ms": 1000, "us": 1000000, "ns": 1000000000}


@dataclass
class ClockFault(Exception):
    """Internal arithmetic outcome; public diagnostic rendering is not wired."""

    kind: str
    wall_tick: int
    unit: str
    direction: str | None = None


def checked_shift(value: int, offset: int, unit: str, *, reject_nat: bool = True) -> int:
    """Source checked subtraction, not int64 wrapping or float projection."""
    result = value - offset
    if result < NAT or result > MAXIMUM or (reject_nat and result == NAT):
        raise ClockFault("out_of_bounds", value, unit, "underflow" if offset > 0 else "overflow")
    return result


@dataclass(frozen=True)
class TransitionTable:
    transitions: tuple[int, ...]
    offsets: tuple[int, ...]
    unit: str
    has_rule: bool
    cached: bool = True

    @classmethod
    def from_nanoseconds(
        cls, transitions: tuple[int, ...], offsets: tuple[int, ...], unit: str, has_rule: bool
    ) -> "TransitionTable":
        """Source Localizer125–144: preserve only the transition sentinel.

        Offsets and real transitions represent integral seconds in the Source
        cache. The sentinel rule must not leak into epoch/as_unit conversion.
        """
        divisor = PER_SECOND["ns"] // PER_SECOND[unit]
        if not transitions or len(transitions) != len(offsets):
            raise ValueError("A complete transition table is required")
        if transitions[0] != MINIMUM or tuple(sorted(transitions)) != transitions:
            raise ValueError("Transition table must retain the Source initial sentinel and order")
        converted = tuple(
            MINIMUM if value == MINIMUM else value // divisor for value in transitions
        )
        return cls(converted, tuple(value // divisor for value in offsets), unit, has_rule)

    @classmethod
    def provider_only(cls, unit: str) -> "TransitionTable":
        """Explicit Source no-twin route: no invented transition sentinel/table."""
        return cls((), (), unit, True, False)

    @property
    def last_cached_wall(self) -> int:
        if not self.cached:
            return NAT
        # Source stores the threshold in int64_t; retaining an unbounded
        # Python integer would change the route for an overflowing threshold.
        raw = self.transitions[-1] - 43200 * PER_SECOND[self.unit]
        return (raw + (1 << 63)) % (1 << 64) - (1 << 63)

    def offset_at_utc(self, value: int) -> int:
        return self.offsets[bisect_right(self.transitions, value) - 1]


# The provider receives the actual storage unit and a fold choice, returning
# integral offset ticks. For UTC-to-local it must implement Source astimezone;
# for wall-to-UTC it must implement Source datetime construction/utcoffset.
ProviderOffset = Callable[[int, str, bool, int], int]


def _candidate(value: int, offset: int) -> tuple[int, str | None]:
    candidate = value - offset
    if candidate < MINIMUM or candidate > MAXIMUM:
        return NAT, "underflow" if offset > 0 else "overflow"
    return candidate, None


def cached_bounds(value: int, table: TransitionTable) -> tuple[int, int]:
    """Source _get_utc_bounds694–735, preserving left/right operation order."""
    per_day = 86400 * PER_SECOND[table.unit]
    left_search = value - per_day
    right_search = value + per_day
    left_index = (
        0 if left_search < NAT else max(0, bisect_right(table.transitions, left_search) - 1)
    )
    right_index = (
        len(table.transitions) - 1
        if right_search > MAXIMUM
        else max(0, bisect_right(table.transitions, right_search) - 1)
    )
    left, left_status = _candidate(value, table.offsets[left_index])
    right, right_status = _candidate(value, table.offsets[right_index])
    if left_status is None and left + table.offset_at_utc(left) != value:
        left = NAT
    if right_status is None and right + table.offset_at_utc(right) != value:
        right = NAT
    if left == right == NAT and left_status is not None and right_status is not None:
        raise ClockFault("out_of_bounds", value, table.unit, left_status)
    return left, right


def provider_bounds(value: int, unit: str, offset: ProviderOffset) -> tuple[int, int]:
    """Source _get_utc_bounds657–692, including actual UTC round trips."""
    left_offset = offset(value, unit, True, 0)
    right_offset = offset(value, unit, True, 1)
    left, left_status = _candidate(value, left_offset)
    right, right_status = _candidate(value, right_offset)
    if left_status is None and left + offset(left, unit, False, -1) != value:
        left = NAT
    if right_status is None and right + offset(right, unit, False, -1) != value:
        right = NAT
    if left == right == NAT and left_status is not None and right_status is not None:
        raise ClockFault("out_of_bounds", value, unit, left_status)
    return left, right


def localize_default(
    values: tuple[int, ...], table: TransitionTable, offset: ProviderOffset
) -> tuple[int, ...]:
    """Default ambiguous/nonexistent='raise' path used by the declared wire.

    Source computes bounds for the whole vector before selecting final outcomes.
    This matters when a later bound/constructor error precedes an earlier
    ambiguous/nonexistent selection. No per-row eager selection is substituted.
    """
    bounds = []
    for value in values:
        if value == NAT:
            bounds.append((NAT, NAT))
        elif not table.cached or (table.has_rule and value > table.last_cached_wall):
            bounds.append(provider_bounds(value, table.unit, offset))
        else:
            bounds.append(cached_bounds(value, table))
    result = []
    for value, (left, right) in zip(values, bounds):
        if value == NAT:
            result.append(NAT)
        elif left != NAT and right != NAT:
            if left != right:
                raise ClockFault("ambiguous", value, table.unit)
            result.append(left)
        elif left != NAT:
            result.append(left)
        elif right != NAT:
            result.append(right)
        else:
            raise ClockFault("nonexistent", value, table.unit)
    return tuple(result)
