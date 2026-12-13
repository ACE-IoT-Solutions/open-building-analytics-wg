"""Elapsed-time confirmation, without retroactive fault time."""

from dataclasses import dataclass


@dataclass
class Confirmation:
    """A streak resets on both false and unknown samples."""

    since: float | None = None

    def step(self, timestamp: float, raw: bool | None, duration: float) -> bool | None:
        if raw is not True:
            self.since = None
            return raw
        if self.since is None:
            self.since = timestamp
        return timestamp - self.since >= duration
