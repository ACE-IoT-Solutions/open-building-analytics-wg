"""Explicit control stages and held timer boundaries for independent measurements."""

from dataclasses import dataclass

from .operating_state import _scalar


@dataclass(frozen=True)
class Startup:
    seconds: float


@dataclass(frozen=True)
class ModeChange:
    last_changed_role: str
    seconds: float


@dataclass(frozen=True)
class TestMode:
    started_at: float
    duration_seconds: float


def validate(startup: Startup | None, mode: ModeChange | None, test: TestMode | None):
    for stage in (startup, mode):
        if stage is not None and (_scalar(stage.seconds) is None or stage.seconds < 0):
            raise ValueError("control delay must be finite and nonnegative")
    if mode and (not isinstance(mode.last_changed_role, str) or not mode.last_changed_role):
        raise ValueError("mode change needs an explicit role")
    if test and (
        _scalar(test.started_at) is None
        or _scalar(test.duration_seconds) is None
        or not 1 <= test.duration_seconds <= 7200
    ):
        raise ValueError("test mode needs a finite start and duration from 1 to 7200 seconds")


def expand(times, columns, roles, gap, mode: ModeChange | None, test: TestMode | None):
    """Normalize original evidence before copying it to eligible virtual events."""
    expanded_times, rows, original = [], [], []
    deadlines = []
    if test and test.started_at >= 0:
        deadlines = [test.started_at, test.started_at + test.duration_seconds]
    for index, now in enumerate(times):
        original.append(len(rows))
        current = {role: _scalar(columns[role][index]) for role in roles}
        if mode:
            changed = current[mode.last_changed_role]
            if changed is not None and changed > now:
                current[mode.last_changed_role] = None
        expanded_times.append(now)
        rows.append(current)
        if index + 1 == len(times) or times[index + 1] - now > gap:
            continue
        events = list(deadlines)
        if mode:
            changed = current[mode.last_changed_role]
            if changed is not None:
                events.append(changed + mode.seconds)
        for event in sorted(set(events)):
            if now < event < times[index + 1]:
                expanded_times.append(event)
                rows.append(current.copy())
    return expanded_times, rows, original
