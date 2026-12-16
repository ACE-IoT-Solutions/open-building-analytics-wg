"""Whole-window proof and partial-duty cycles, independent native implementation."""

from decimal import Decimal as D

from .pg_floatops import add, multiply
from .schedules import physical, totals


def evaluate(times, c, p):
    candidates = [
        c[k]
        for k in [
            "boiler_operating_status",
            "compressor_operating_status",
            "chiller_operating_status",
        ]
    ]
    for role, threshold in [("chiller_electric_current", 5), ("chiller_electric_power", 1)]:
        candidates.append([None if v is None else float(v > threshold) for v in c[role]])
    chosen = next((v for v in candidates if any(x is not None and x > 0.05 for x in v)), None)
    if chosen is None:
        chosen = next((v for v in candidates if any(x is not None for x in v)), None)
    n = len(times)
    _, held = physical(times)
    raw = [False] * n
    counted = [D(0)] * n
    if chosen is None:
        return (
            {
                "fault_hours": None,
                "covered_hours": 0,
                "fault_pct": None,
                "assessment": "no_run_status",
            },
            raw,
            raw[:],
            held,
            counted,
        )
    valid = [i for i, v in enumerate(chosen) if v is not None]
    cls = [0 if chosen[i] <= 0.05 else 2 if chosen[i] >= 0.95 else 1 for i in valid]
    rows = []
    for j, i in enumerate(valid):
        back = None if j == 0 else D(times[i] - times[valid[j - 1]]) / 1000000
        fwd = None if j + 1 == len(valid) else D(times[valid[j + 1]] - times[i]) / 1000000
        brk = back is None or back > 3600
        rows.append(
            {
                "i": i,
                "cls": cls[j],
                "prev": None if j == 0 else cls[j - 1],
                "brk": brk,
                "held": fwd if fwd is not None and 0 < fwd <= 3600 else D(0),
                "off_next": fwd is not None and fwd <= 3600 and cls[j + 1] == 0,
                "coarse": fwd is not None and 900 < fwd <= 3600,
                "start": 0,
                "short": 0,
            }
        )
    positives = [r for r in rows if r["cls"] > 0]
    chain = 0
    groups = {}
    for r in positives:
        r["run_start"] = r["brk"] or r["prev"] == 0
        r["seen_rise"] = not r["brk"] and r["prev"] == 0
        r["chain_start"] = r["cls"] == 1 and (r["brk"] or r["prev"] != 1)
        if r["chain_start"]:
            chain += 1
        r["chain"] = chain
        groups.setdefault(chain, []).append(r)
    for group in groups.values():
        at_start = any(r["chain_start"] and r["run_start"] for r in group)
        counts = {1: 0, 2: 0}
        for r in group:
            k = counts[r["cls"]]
            counts[r["cls"]] += 1
            r["closes"] = r["cls"] == 1 and (k % 2 == (1 if at_start else 0))
    cycles = []
    prev_close = False
    for r in positives:
        opens = r["run_start"] or prev_close
        if opens:
            cycles.append([])
        r["start"] = int(opens and (not r["run_start"] or r["seen_rise"]))
        cycles[-1].append(r)
        prev_close = r["closes"]
    for cycle in cycles:
        on_s = 0.0
        for r in cycle:
            u = min(max(chosen[r["i"]], 0.0), 1.0)
            on_s = add(on_s, multiply(u, float(r["held"])))
        start = any(r["start"] for r in cycle)
        stop = any(r["closes"] or r["off_next"] for r in cycle)
        if start and stop and on_s < float(p["min_on_seconds"]):
            cycle[-1]["short"] = 1
    floor = False
    left = 0
    for j, r in enumerate(rows):
        i = r["i"]
        while times[i] - times[rows[left]["i"]] > 3599999000:
            left += 1
        win = rows[left : j + 1]
        starts = sum(x["start"] for x in win)
        shorts = sum(x["short"] for x in win)
        coarse = any(x["coarse"] for x in win)
        raw[i] = starts > p["max_starts_per_hour"] or shorts >= p["min_short_cycles"]
        if not coarse or raw[i]:
            counted[i] = held[i]
        floor = floor or (coarse and raw[i] and counted[i] > 0)
    summary = totals(counted, raw)
    if sum(counted) <= 0:
        summary.update(fault_hours=None, fault_pct=None, assessment="insufficient_trend")
    else:
        summary["assessment"] = "coarse_floor" if floor else "assessed"
    return summary, raw, raw[:], held, counted
