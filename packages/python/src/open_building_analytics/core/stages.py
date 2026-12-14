"""Independent measurement windows and optional applicability for stateless kernels.

Control stages are explicit and optional. The legacy evaluator remains separate.
"""

from collections import deque
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from itertools import pairwise
from sys import float_info
from types import MappingProxyType
from typing import Any, cast

from .confirm import Confirmation
from .operating_state import _scalar, _vector
from .operands import KernelResult, Operands
from .result import RuleResult
from .status import assessment_status
from .stage_controls import ModeChange, Startup, TestMode, expand, validate
from .timebase import held_seconds


@dataclass(frozen=True)
class FanProof:
    role: str
    source: str
    threshold: float


@dataclass(frozen=True)
class WindowSpec:
    role: str
    seconds: float
    diagnostic: str


@dataclass(frozen=True)
class StateGate:
    role: str
    allowed: tuple[int, ...]


@dataclass(frozen=True)
class StageConfig:
    fan: FanProof
    windows: tuple[WindowSpec, ...]
    gate: StateGate | None
    current_required: tuple[str, ...]
    max_gap_seconds: float
    confirmation_seconds: float
    coverage_floor: float
    startup: Startup | None = None
    mode_change: ModeChange | None = None
    test_mode: TestMode | None = None
    computed_diagnostics: tuple[str, ...] = ()

    def roles(self) -> set[str]:
        """Validate the typed plan and determine its complete input structure."""
        if self.fan.source not in ("status", "command"):
            raise ValueError("invalid fan proof source")
        threshold = _scalar(self.fan.threshold)
        if threshold is None or (self.fan.source == "command" and not 0 <= threshold <= 100):
            raise ValueError("invalid fan proof threshold")
        for name, value, lower, upper in (
            ("max gap", self.max_gap_seconds, 0, float("inf")),
            ("confirmation", self.confirmation_seconds, 0, float("inf")),
            ("coverage floor", self.coverage_floor, 0, 1),
        ):
            number = _scalar(value)
            if number is None or not lower <= number <= upper:
                raise ValueError(f"invalid {name}")
        if self.max_gap_seconds == 0:
            raise ValueError("max gap must be positive")
        validate(self.startup, self.mode_change, self.test_mode)
        roles = {self.fan.role, *self.current_required}
        if self.mode_change:
            roles.add(self.mode_change.last_changed_role)
        window_roles, diagnostic_names = set(), set()
        for window in self.windows:
            seconds = _scalar(window.seconds)
            if seconds is None or seconds < 0:
                raise ValueError("measurement window must be nonnegative")
            if window.role in window_roles or window.diagnostic in diagnostic_names:
                raise ValueError("duplicate measurement role or diagnostic")
            window_roles.add(window.role)
            diagnostic_names.add(window.diagnostic)
            if not isinstance(window.diagnostic, str) or not window.diagnostic:
                raise ValueError("empty measurement diagnostic")
        reserved = set()
        if self.mode_change:
            reserved.add("modeSuppressed")
        if self.test_mode:
            reserved.add("testModeActive")
        if reserved & diagnostic_names:
            raise ValueError("measurement diagnostic collides with a control diagnostic")
        for name in self.computed_diagnostics:
            if not isinstance(name, str) or not name:
                raise ValueError("empty computed diagnostic")
            if name in diagnostic_names or name in {"modeSuppressed", "testModeActive"}:
                raise ValueError("duplicate or reserved computed diagnostic")
            diagnostic_names.add(name)
        roles.update(window_roles)
        if self.gate:
            allowed = self.gate.allowed
            if (
                not allowed
                or len(set(allowed)) != len(allowed)
                or any(_scalar(value) is None or value not in (1, 2, 3, 4, 5) for value in allowed)
            ):
                raise ValueError("invalid operating-state gate")
            roles.add(self.gate.role)
        if any(not isinstance(role, str) or not role for role in roles):
            raise ValueError("empty role binding")
        return roles


class _Window:
    def __init__(self, seconds: float):
        self.seconds = seconds
        self.points: deque[tuple[float, float | None]] = deque()

    def append(self, now: float, value: float | None) -> float | None:
        self.points.append((now, value))
        left = now - self.seconds
        while len(self.points) > 1 and self.points[1][0] <= left:
            self.points.popleft()
        if self.seconds == 0:
            return value
        if self.points[0][0] > left:
            return None
        intervals: list[tuple[float, float]] = []
        for (start, held), (end, _) in pairwise(self.points):
            overlap = min(now, end) - max(left, start)
            if overlap > 0:
                if held is None:
                    return None
                intervals.append((held, overlap))
        scale = max((abs(value) for value, _ in intervals), default=0.0)
        if scale == 0:
            return 0.0
        if scale <= (float_info.max / 2) / self.seconds:
            return sum(value * overlap for value, overlap in intervals) / self.seconds
        normalized = sum((value / scale) * (overlap / self.seconds) for value, overlap in intervals)
        # A held mean is a convex combination; clamp only normalized rounding error.
        return scale * max(-1.0, min(1.0, normalized))


def _proof(value: float | None, config: FanProof) -> bool | None:
    if value is None or (config.source == "command" and not 0 <= value <= 100):
        return None
    return value > config.threshold


def _supported(current: Mapping[str, float | None], gate: StateGate | None) -> bool | None:
    if gate is None:
        return True
    state = current[gate.role]
    if state is None or state not in (1, 2, 3, 4, 5):
        return None
    return state in gate.allowed


def evaluate_stages(
    inputs: Mapping[str, Any],
    config: StageConfig,
    predicate: Callable[[Operands], bool | None | KernelResult],
) -> RuleResult:
    """Evaluate held-time stages around a handwritten, stateless native predicate.

    Window roles are always current-required as well as needing a complete past window.
    Predicate-specific state is not supported by this stateless callback interface.
    """
    roles = config.roles()
    columns, raw_times = inputs.get("columns"), inputs.get("timestamps")
    if not isinstance(columns, Mapping) or not _vector(raw_times):
        raise ValueError("stage inputs need timestamps and numerical columns")
    missing = roles - columns.keys()
    if missing:
        raise ValueError(f"missing stage columns: {sorted(missing)}")
    time_values = cast(Sequence[Any], raw_times)
    if any(not _vector(values) or len(values) != len(time_values) for values in columns.values()):
        raise ValueError("unequal or invalid stage column lengths")
    times: list[float] = []
    for value in time_values:
        now = _scalar(value)
        if now is None or (times and now <= times[-1]):
            raise ValueError("stage timestamps must be finite and strictly increasing")
        times.append(now)
    times, rows, original = expand(
        times, columns, roles, config.max_gap_seconds, config.mode_change, config.test_mode
    )
    durations = held_seconds(times, config.max_gap_seconds)
    banks = {window.role: _Window(window.seconds) for window in config.windows}
    diagnostics: dict[str, list[float | None]] = {w.diagnostic: [] for w in config.windows}
    diagnostics.update({name: [] for name in config.computed_diagnostics})
    required = set(config.current_required) | set(banks)
    if config.mode_change:
        required.add(config.mode_change.last_changed_role)
    if config.test_mode:
        diagnostics["testModeActive"] = []
    if config.mode_change:
        diagnostics["modeSuppressed"] = []
    started: float | None = None
    confirmation = Confirmation()
    raw_series: list[bool | None] = []
    confirmed_series: list[bool | None] = []
    proofs = []
    active = covered = fault = unknown_proof_seconds = 0.0
    any_running_interval, all_running_unsupported = False, True
    for index, now in enumerate(times):
        current = rows[index]
        proof = _proof(current[config.fan.role], config.fan)
        supported = _supported(current, config.gate)
        proofs.append(proof)
        broken = index > 0 and now - times[index - 1] > config.max_gap_seconds
        if broken or proof is not True:
            for bank in banks.values():
                bank.points.clear()
            confirmation.since = None
            started = None
        if proof is True and started is None:
            started = now
        testing = bool(
            config.test_mode
            and config.test_mode.started_at >= 0
            and config.test_mode.started_at
            <= now
            < config.test_mode.started_at + config.test_mode.duration_seconds
        )
        suppressed = None
        if config.mode_change:
            changed = current[config.mode_change.last_changed_role]
            if changed is not None:
                suppressed = now - changed < config.mode_change.seconds
            diagnostics["modeSuppressed"].append(None if suppressed is None else float(suppressed))
        if config.test_mode:
            diagnostics["testModeActive"].append(float(testing))
        startup_ready = started is not None and (
            config.startup is None or now - started >= config.startup.seconds
        )
        mode_ready = config.mode_change is None or suppressed is False or testing
        means = {
            role: bank.append(now, current[role]) if proof is True else None
            for role, bank in banks.items()
        }
        for window in config.windows:
            diagnostics[window.diagnostic].append(means[window.role])
        raw = None
        computed: Mapping[str, float | None] = {}
        if (
            proof is True
            and supported is True
            and startup_ready
            and mode_ready
            and all(current[role] is not None for role in required)
            and all(value is not None for value in means.values())
        ):
            processed = {role: cast(float, value) for role, value in current.items()}
            processed.update({role: cast(float, value) for role, value in means.items()})
            operands = Operands(
                MappingProxyType(cast(dict[str, float], current)), MappingProxyType(processed)
            )
            outcome = predicate(operands)
            if isinstance(outcome, KernelResult):
                if set(outcome.diagnostics) != set(config.computed_diagnostics):
                    raise ValueError("computed diagnostic names must match the declared plan")
                if outcome.raw is not None and not isinstance(outcome.raw, bool):
                    raise ValueError("kernel raw output must be boolean or unknown")
                raw, computed = outcome.raw, outcome.diagnostics
            else:
                if config.computed_diagnostics:
                    raise ValueError("computed kernel must return a KernelResult")
                raw = None if outcome is None else bool(outcome)
        for name in config.computed_diagnostics:
            diagnostics[name].append(_scalar(computed.get(name)))
        confirmed = confirmation.step(now, raw, 0 if testing else config.confirmation_seconds)
        raw_series.append(raw)
        confirmed_series.append(confirmed)
        duration = durations[index]
        if duration > 0 and proof is True:
            any_running_interval = True
            all_running_unsupported &= supported is False
            if supported is not False:
                active += duration
        if proof is None:
            unknown_proof_seconds += duration
        if raw is not None:
            covered += duration
        if confirmed is True:
            fault += duration
    if any_running_interval and all_running_unsupported and unknown_proof_seconds == 0:
        status, reason, fault = "not_applicable", "operating_state_not_applicable", 0.0
    else:
        status, reason, fault = assessment_status(
            bool(times), proofs, active, covered, fault, config.coverage_floor
        )
    return RuleResult(
        [raw_series[index] for index in original],
        [confirmed_series[index] for index in original],
        {
            "status": status,
            "reason": reason,
            "activeSeconds": active,
            "coveredSeconds": covered,
            "faultSeconds": fault,
        },
        {name: [values[index] for index in original] for name, values in diagnostics.items()},
        {"timestamps": times, "raw": raw_series.copy(), "confirmed": confirmed_series.copy()},
    )
