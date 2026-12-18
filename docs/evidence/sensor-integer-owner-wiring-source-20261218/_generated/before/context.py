"""Private computation context, independent of public metadata admission."""

from .typing_helpers import numeric
from dataclasses import dataclass
from typing import Callable
import pandas as pd


@dataclass
class SweepContext:
    frame: pd.DataFrame
    parameters: dict
    poll: float
    roles: tuple[str, ...]
    profiles: dict[str, dict]
    proof: pd.Series
    scale_for: Callable[[str, str], float]

    def numeric(self, role: str) -> pd.Series:
        return numeric(self.frame[role])

    def present(self):
        for role in self.roles:
            if role in self.profiles and role in self.frame.columns:
                numbers = self.numeric(role)
                if numbers.notna().any():
                    yield (role, numbers)

    def number(self, key: str, fallback: float) -> float:
        try:
            return float(self.parameters.get(key, fallback))
        except (TypeError, ValueError):
            return fallback
