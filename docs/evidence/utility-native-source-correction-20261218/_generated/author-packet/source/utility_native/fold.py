"""Native duplicate-preserving filtering and lazy energy selection."""

from typing import cast

from . import arithmetic
from .clock_core import elapsed, order_key
from .model import Contribution, ExecutionWitness, HistoryRow, Obligation


def history_energy(rows: tuple[HistoryRow, ...], witness: ExecutionWitness):
    eligible = {r.token: r for r in rows if r.energy_j is not None or r.power_w is not None}
    assert len({row.token for row in rows}) == len(rows)
    assert len(witness.history_order) == len(eligible) and set(witness.history_order) == set(
        eligible
    )
    ordered = [eligible[token] for token in witness.history_order]
    assert all(order_key(a.clock) <= order_key(b.clock) for a, b in zip(ordered, ordered[1:]))
    output = []
    for i, row in enumerate(ordered):
        if row.energy_j is not None:
            # Do not touch unused power or elapsed arithmetic.
            value = row.energy_j
        else:
            next_clock = ordered[i + 1].clock if i + 1 < len(ordered) else None
            seconds = elapsed(row.clock, next_clock)
            if isinstance(seconds, Obligation):
                return seconds
            value = (
                arithmetic.held_energy(cast(float, row.power_w), seconds)
                if seconds is not None and 0 < seconds <= 3600
                else 0.0
            )
        output.append(Contribution(row.token, row.clock, value))
    return tuple(output)
