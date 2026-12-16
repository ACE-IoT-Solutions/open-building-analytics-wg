"""Handwritten FCU state and independent held-bank arithmetic."""

import math
import sys
from .admission import number


def classify(b, cell):
    commands = []
    for coil in ("heating", "cooling"):
        c = b["coils"][coil]
        if not c["installed"]:
            commands.append(0.0)
            continue
        v = cell(c["commandColumn"])
        if not number(v) or not 0 <= v <= 100:
            return dict(state=None, reason="missing_command" if v is None else "invalid_command")
        commands.append(v)
    h, c = commands
    state = 1 if h > 0 and c == 0 else 2 if h == 0 and c == 0 else 3 if h == 0 and c > 0 else 4
    return dict(state=state, reason=None)


class Bank:
    def __init__(self, window):
        self.window = window
        self.intervals = []

    def reset(self):
        self.intervals.clear()

    def mean(self, t, current, reset_reason=None, gap=False):
        if reset_reason:
            self.reset()
            return dict(value=None, ready=False, reason=reset_reason)
        if not number(current):
            self.reset()
            return dict(value=None, ready=False, reason="current_missing")
        w = self.window
        if w == 0:
            return dict(value=current, ready=True, reason=None)
        self.intervals = [(a, b, v) for a, b, v in self.intervals if b > t - w]
        pieces = [
            (v, min(b, t) - max(a, t - w))
            for a, b, v in self.intervals
            if min(b, t) > max(a, t - w)
        ]
        if not self.intervals or self.intervals[0][0] > t - w or sum(d for _, d in pieces) < w:
            return dict(value=None, ready=False, reason="gap" if gap else "measurement_warmup")
        scale = max(abs(v) for v, d in pieces)
        total = 0.0
        if scale == 0:
            result = 0.0
        elif scale <= (sys.float_info.max / 2) / w:
            for v, d in pieces:
                total += v * d
            result = total / w
        else:
            for v, d in pieces:
                total += (v / scale) * (d / w)
            result = max(-1.0, min(1.0, total)) * scale
        return dict(
            value=result if math.isfinite(result) else None,
            ready=math.isfinite(result),
            reason=None if math.isfinite(result) else "arithmetic_unavailable",
        )

    def hold(self, t, v):
        if number(v):
            self.intervals.append((t, t + 60.0, v))


def predicate(n, p, means, cell, b, count):
    if n == 1:
        return count > p["maxTransitions"]
    s = means["S"]["value"]
    if n in (2, 3):
        sp = cell("SP")
        if not number(sp):
            return None
        target = sp - p["eS"] if n == 2 else sp + p["eS"]
        if not math.isfinite(target):
            raise ArithmeticError()
        coil = "heating" if n == 2 else "cooling"
        command = cell(b["coils"][coil]["commandColumn"])
        return (s < target if n == 2 else s > target) and command >= 99
    r = means["R"]["value"]
    delta = r - s if n == 4 else s - r
    errors = math.sqrt(p["eR"] * p["eR"] + p["eS"] * p["eS"])
    target = errors - p["includedFanRise"] if n == 4 else errors + p["includedFanRise"]
    if not math.isfinite(delta) or not math.isfinite(target):
        raise ArithmeticError()
    return delta >= target
