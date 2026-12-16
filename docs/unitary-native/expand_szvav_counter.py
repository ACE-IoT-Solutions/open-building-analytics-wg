"""Expand explicit FC04 hand timeline assertions, without running a detector."""

import json
from typing import Any
from expand_szvav_hand import OUT, POLICY, TRANSPORT, binding


def write(kind):
    # 0..3660 has61 positive60-second holds and a zero-duration final row.
    times = list(range(0, 3661, 60))
    states = [1] * 62
    raw = [None] * 60 + [False, False]
    counts = [None] * 60 + [0, 0]
    reasons = ["transition_history_warmup"] * 60 + [None, None]
    status = "pass"
    reason = None
    active = 3660
    covered = 60
    fault = 0
    if kind == "fault":
        states = [1, 2, 1, 2, 1, 2, 1, 2] + [1] * 54
        raw = [None] * 60 + [True, False]
        counts = [None] * 60 + [8, 7]
        status = "fault"
        fault = 60
    elif kind == "boundary":
        states = [1, 2, 1, 2, 1, 2, 1] + [2] * 55
        counts = [None] * 60 + [7, 6]
    elif kind == "missing":
        states = [None] * 62
        raw = [None] * 62
        counts = [None] * 62
        reasons = ["unknown_context"] * 62
        status = "not_assessed"
        reason = "unknown_context"
        covered = 0
    elif kind == "gate_off":
        raw = [None] * 62
        counts = [None] * 62
        reasons = ["equipment_off"] * 62
        status = "not_applicable"
        reason = "equipment_off"
        active = covered = 0
    elif kind in ("gap", "irregular"):
        # Drop1800 only; gap1740->1860 resets hour history. No run reaches3600.
        times = list(range(0, 1800, 60)) + list(range(1860, 3661, 60))
        states = [1] * 61
        raw = [None] * 61
        counts = [None] * 61
        reasons = ["transition_history_warmup"] * 61
        active = 3540
        covered = 0
        status = "not_assessed"
        reason = "transition_history_warmup"
    confirmation = raw
    if kind == "gap":
        # A true counter streak starts3600, then the gap3660->3780 resets it.
        times = list(range(0, 3661, 60)) + [3780, 3840]
        states = [1, 2] * 32
        raw = [None] * 60 + [True, True, None, None]
        confirmation = [None] * 60 + [False, False, None, None]
        counts = [None] * 60 + [60, 60, None, None]
        reasons = (
            ["transition_history_warmup"] * 60 + [None, None] + ["transition_history_warmup"] * 2
        )
        active, covered, fault, status, reason = 3720, 60, 0, "pass", None
    timestamps = [f"1970-01-01T{t // 3600:02d}:{(t % 3600) // 60:02d}:00Z" for t in times]
    # Geometry assertions correspond to the declared timeline, not detector evaluation.
    held = [60] * 61 + [0] if len(times) == 62 else [60] * 29 + [0] + [60] * 30 + [0]
    if kind == "gap":
        held = [60] * 61 + [0, 60, 0]
    state_objs = [{"state": s, "reason": "missing_command" if s is None else None} for s in states]
    commands = [None if s is None else 100 if s == 1 else 0 for s in states]
    columns = {
        "H": commands,
        "C": [0] * len(times),
        "D": [20 if s == 1 else 50 for s in states],
        "E": [20] * len(times),
        "proof": [0 if kind == "gate_off" else 1] * len(times),
        "suppress": [0] * len(times),
        "mode": [-3600] * len(times),
    }
    request: dict[str, Any] = {
        "transportId": TRANSPORT,
        "policyId": POLICY,
        "equipmentId": "hand-sz",
        "unitaryBinding": binding(4, None),
        "timestampsUtc": timestamps,
        "columns": columns,
        "parameters": {"alarmDelaySeconds": 0, "modeDelaySeconds": 0},
        "measurementWindowsSeconds": {},
    }
    if kind == "gap":
        request["parameters"].update(alarmDelaySeconds=120, maxTransitions=0)
    segments = []
    for i, duration in enumerate(held):
        if duration:
            segments.append(
                {
                    "sourceRow": i,
                    "startOffsetSeconds": 0,
                    "endOffsetSeconds": 60,
                    "event": "observation",
                    "state": state_objs[i],
                    "raw": raw[i],
                    "unsuppressedConfirmed": confirmation[i],
                    "confirmed": confirmation[i],
                    "operatorSuppression": False,
                    "reason": reasons[i],
                    "activeSeconds": 0 if kind == "gate_off" else 60,
                    "coveredSeconds": 60 if raw[i] is not None else 0,
                    "faultSeconds": 60 if confirmation[i] is True else 0,
                }
            )
    expected = {
        "transportId": TRANSPORT,
        "policyId": POLICY,
        "ruleId": "g36.szvav.fc04",
        "equipmentId": "hand-sz",
        "result": {
            "policyId": POLICY,
            "raw": raw,
            "unsuppressedConfirmed": confirmation,
            "confirmed": confirmation,
            "summary": {
                "status": status,
                "reason": reason,
                "activeSeconds": active,
                "coveredSeconds": covered,
                "faultSeconds": fault,
            },
        },
        "trace": {
            "timestampUtc": timestamps,
            "state": state_objs,
            "processedMeans": {},
            "transitionCount": counts,
            "rawReason": reasons,
            "operatorSuppression": [False] * len(times),
            "heldSeconds": held,
            "segments": segments,
        },
    }
    authority = {
        "kind": "hand-derived",
        "status": "draft-awaiting-independent-review",
        "arithmetic": "../../szvav-hand-arithmetic.md",
        "derivation": "Full hour readiness at3600 only; count interval(t-3600,t]. Initial state excluded. Fault8 then7; boundary7 then6. Gap removes two holds from3660 yielding3540 active. Commands missing reset history. Proof off contributes zero.",
    }
    if kind == "gap":
        authority["derivation"] = (
            "Alternating knownstates every60s from0..3660. Fullhourready3600 has60 "
            "changes in(0,3600]; at3660 has60 in(60,3660]. Override threshold0:both "
            "rawtrue. Alarm120 starts3600; at3660 elapsed60 unconfirmed. Excluded "
            "gap3660->3780 resets history/streak;3780/3840 rawwarmup. Holds61*60+60 "
            "=3720 active;only[3600,3660)covered60;fault0. No automatic maturitycut."
        )
    path = OUT / f"fc04-{kind}"
    path.mkdir(parents=True, exist_ok=True)
    for name, data in [("request", request), ("expected", expected), ("authority", authority)]:
        (path / f"{name}.json").write_text(json.dumps(data, indent=2) + "\n")


if __name__ == "__main__":
    for kind in ("healthy", "fault", "boundary", "missing", "gap", "gate_off", "irregular"):
        write(kind)
