"""Unlinked normalized owners; no wire/PG constructor or admission claim."""

from dataclasses import dataclass
from fractions import Fraction
from typing import TypeAlias

PROFILE = "oba-utility-si-python-direct-v1"
Token: TypeAlias = tuple[int, ...]
Month: TypeAlias = tuple[int, int]


@dataclass(frozen=True)
class Instant:
    # -1/+1 are infinities; zero is finite exact integer ticks of the declared unit.
    kind: int
    ticks: int = 0
    unit: str = "us"

    def coordinate(self) -> tuple[int, Fraction]:
        assert self.kind in {-1, 0, 1}
        if self.kind:
            return self.kind, Fraction(0)
        scales = {"s": 1, "ms": 1000, "us": 1000000, "ns": 1000000000}
        assert type(self.ticks) is int and self.unit in scales
        return 0, Fraction(self.ticks, scales[self.unit])


@dataclass(frozen=True)
class OpaquePeriod:
    # A lexical key remains an opaque key until a separately owned codec binds it.
    text: str


@dataclass(frozen=True)
class HistoryRow:
    token: Token
    clock: Instant | None
    energy_j: float | None
    power_w: float | None


@dataclass(frozen=True)
class IntervalBill:
    token: Token
    clock: Instant | None
    energy_j: float | None


@dataclass(frozen=True)
class MonthlyBill:
    token: Token
    period: Month | OpaquePeriod | None
    energy_j: float | None


@dataclass(frozen=True)
class Contribution:
    token: Token
    clock: Instant | None
    energy_j: float


@dataclass(frozen=True)
class Obligation:
    owner: str
    detail: str


@dataclass(frozen=True)
class ExecutionWitness:
    # Mandatory internal witnesses; no stable-order fallback or public caller selector.
    history_order: tuple[Token, ...]
    interval_order: tuple[tuple[Token, Token], ...]
    monthly_orders: dict[Month | None, tuple[Token, ...]]
    arithmetic_owner: str


@dataclass(frozen=True)
class Scope:
    equipment_id: str
    equipment_kind: str
