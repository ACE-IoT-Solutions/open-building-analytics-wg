"""Explicit native operand context and optional named computed diagnostics."""

from collections.abc import Iterator, Mapping
from dataclasses import dataclass


@dataclass(frozen=True, eq=False)
class Operands(Mapping[str, float]):
    """Legacy mapping access selects processed values; current evidence stays explicit."""

    current: Mapping[str, float]
    processed: Mapping[str, float]

    def __getitem__(self, key: str) -> float:
        return self.processed[key]

    def __iter__(self) -> Iterator[str]:
        return iter(self.processed)

    def __len__(self) -> int:
        return len(self.processed)


@dataclass(frozen=True)
class KernelResult:
    """Handwritten kernel assessment and its declared numerical diagnostic values."""

    raw: bool | None
    diagnostics: Mapping[str, float | None]
