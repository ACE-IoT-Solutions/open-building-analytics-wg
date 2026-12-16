"""Observation/event partition, real confirmation streak, and duration summary."""

from typing import Any

from .admission import POLICY, TRANSPORT, number
from .science import Bank, classify, predicate

PRIORITY = [
    "unknown_proof",
    "unknown_context",
    "unknown_reportability",
    "arithmetic_unavailable",
    "missing_required_input",
    "mode_delay",
    "measurement_warmup",
    "transition_history_warmup",
]


def evaluate(rule, admitted):
    q, b, p, w, times, structural = admitted
    n = rule["pipeline"]["unitary"]["condition"]
    if not structural:
        return omitted(rule, q, w, times)
    banks = {k: Bank(v) for k, v in w.items()}
    result: dict[str, Any] = dict(policyId=POLICY, raw=[], unsuppressedConfirmed=[], confirmed=[])
    trace: dict[str, Any] = dict(
        timestampUtc=q["timestampsUtc"],
        state=[],
        processedMeans={k: [] for k in w},
        transitionCount=[],
        rawReason=[],
        operatorSuppression=[],
        heldSeconds=[],
        segments=[],
    )
    streak = None
    history_start = None
    previous_state = None
    changes = []
    reasons = set()
    totals = [0.0, 0.0, 0.0]
    known_off = False
    unsupported = False
    suppressed_active = False
    for i, us in enumerate(times):
        # Relative observation clock avoids loss of exact subsecond original-grid differences.
        t = (us - times[0]) / 1000000.0
        unix = us / 1000000.0

        def cell(k):
            return q["columns"].get(k, [None] * len(times))[i]

        proof = cell(b["proof"]["column"])
        proof = proof if number(proof) and proof in (0, 1) else None
        suppression = cell(b["operatorSuppression"]["column"])
        suppression = bool(suppression) if number(suppression) and suppression in (0, 1) else None
        state = classify(b, cell)
        st = state["state"]
        gap = i > 0 and us - times[i - 1] != 60000000
        if gap or proof != 1:
            history_start = None
            previous_state = None
            changes = []
            streak = None
            for bank in banks.values():
                bank.reset()
        if proof == 1 and st is not None:
            if history_start is None:
                history_start = t
            if previous_state is not None and previous_state != st:
                changes.append(t)
            previous_state = st
        else:
            history_start = None
            previous_state = None
            changes = []
        changes = [x for x in changes if x > t - 3600]
        count = len(changes) if history_start is not None and t - history_start >= 3600 else None
        means = {}
        for k, bank in banks.items():
            reset = "unknown_proof" if proof is None else "proof_off" if proof == 0 else None
            means[k] = bank.mean(t, cell(k), reset, gap)
            trace["processedMeans"][k].append(means[k])
        if proof == 1 and held_ready(times, i):
            for k, bank in banks.items():
                bank.hold(t, cell(k))
        mode = cell(b["servedGroups"]["latestModeChangedColumn"])
        if not number(mode) or mode > unix:
            mode = None
        held = 60.0 if i + 1 < len(times) and times[i + 1] - us == 60000000 else 0.0
        boundaries = {0.0: "observation"}
        events = []
        start = p["testModeStartedAt"]
        if start >= 0:
            events += [(start, "test_start"), (start + p["testModeDurationSeconds"], "test_end")]
        if mode is not None:
            events.append((mode + p["modeDelaySeconds"], "mode_expiry"))
        # Subtract original Unix instant only for control offset; never quantize events.
        priority = {"observation": 0, "test_end": 1, "test_start": 2, "mode_expiry": 3}
        for event_time, label in events:
            offset = event_time - unix
            if 0 < offset < held and (
                offset not in boundaries or priority[label] < priority[boundaries[offset]]
            ):
                boundaries[offset] = label
        points = sorted(boundaries)
        for j, offset in enumerate(points):
            now = t + offset
            event_unix = unix + offset
            test = start >= 0 and start <= event_unix < start + p["testModeDurationSeconds"]
            event_means = (
                means
                if offset == 0
                else {
                    k: bank.mean(
                        now,
                        cell(k),
                        "unknown_proof" if proof is None else "proof_off" if proof == 0 else None,
                    )
                    for k, bank in banks.items()
                }
            )
            event_count = (
                sum(x > now - 3600 for x in changes)
                if history_start is not None and now - history_start >= 3600
                else None
            )
            active = proof == 1 and (st is None or st in rule["allowedStates"])
            raw, reason = assess(
                n, p, event_means, cell, b, event_count, proof, st, rule, mode, test, event_unix
            )
            if raw is True:
                if streak is None:
                    streak = now
                confirmed = now - streak >= (0.0 if test else p["alarmDelaySeconds"])
            else:
                streak = None
                confirmed = raw
            public = confirmed if suppression is False else None
            unresolved = reason
            if reason not in (
                "unknown_proof",
                "equipment_off",
                "unknown_context",
                "operating_state_not_applicable",
            ):
                if suppression is None:
                    unresolved = "unknown_reportability"
                elif suppression is True:
                    unresolved = "operator_suppressed"
            if j == 0:
                result["raw"].append(raw)
                result["unsuppressedConfirmed"].append(confirmed)
                result["confirmed"].append(public)
                trace["state"].append(state)
                trace["rawReason"].append(reason)
                trace["operatorSuppression"].append(suppression)
                trace["transitionCount"].append(count if n == 1 else None)
                trace["heldSeconds"].append(held)
            end = points[j + 1] if j + 1 < len(points) else held
            duration = end - offset
            if duration > 0:
                a = duration if active else 0.0
                c = duration if active and suppression is False and raw is not None else 0.0
                f = duration if active and public is True else 0.0
                for k, v in enumerate((a, c, f)):
                    totals[k] += v
                if proof is None:
                    reasons.add("unknown_proof")
                elif active:
                    if st is None or reason == "unknown_context":
                        reasons.add("unknown_context")
                    elif suppression is None:
                        reasons.add("unknown_reportability")
                    elif suppression is False and reason:
                        reasons.add(reason)
                    elif suppression is True:
                        suppressed_active = True
                known_off |= proof == 0
                unsupported |= proof == 1 and st is not None and st not in rule["allowedStates"]
                trace["segments"].append(
                    dict(
                        sourceRow=i,
                        startOffsetSeconds=offset,
                        endOffsetSeconds=end,
                        event=boundaries[offset],
                        state=state,
                        raw=raw,
                        unsuppressedConfirmed=confirmed,
                        confirmed=public,
                        operatorSuppression=suppression,
                        reason=unresolved,
                        activeSeconds=a,
                        coveredSeconds=c,
                        faultSeconds=f,
                    )
                )
    a, c, f = totals
    status = "not_assessed"
    reason = None
    if not structural:
        status = "not_applicable"
        reason = "structural_unavailable"
    elif not times:
        reason = "no_data"
    elif f > 0:
        status = "fault"
    elif c > 0:
        if c / a >= p["coverageFloor"]:
            status = "pass"
        else:
            reason = "insufficient_coverage"
    else:
        reason = next((r for r in PRIORITY if r in reasons), None)
        if reason is None:
            if a and suppressed_active:
                reason = "operator_suppressed"
            elif a:
                reason = "no_coverage"
            elif unsupported:
                status = "not_applicable"
                reason = "operating_state_not_applicable"
            elif known_off:
                status = "not_applicable"
                reason = "equipment_off"
            else:
                reason = "no_active_time"
    result["summary"] = dict(
        status=status, reason=reason, activeSeconds=a, coveredSeconds=c, faultSeconds=f
    )
    return dict(
        transportId=TRANSPORT,
        policyId=POLICY,
        ruleId=rule["cardId"],
        equipmentId=q["equipmentId"],
        result=result,
        trace=trace,
    )


def held_ready(times, i):
    return i + 1 < len(times) and times[i + 1] - times[i] == 60000000


def omitted(rule, q, w, times):
    count = len(times)
    trace: dict[str, Any] = dict(
        timestampUtc=q["timestampsUtc"],
        state=[dict(state=None, reason="structural_unavailable") for _ in times],
        processedMeans={
            k: [dict(value=None, ready=False, reason="structural_unavailable") for _ in times]
            for k in w
        },
        transitionCount=[None] * count,
        rawReason=["structural_unavailable"] * count,
        operatorSuppression=[None] * count,
        heldSeconds=[60.0 if held_ready(times, i) else 0.0 for i in range(count)],
        segments=[],
    )
    result: dict[str, Any] = dict(
        policyId=POLICY,
        raw=[None] * count,
        unsuppressedConfirmed=[None] * count,
        confirmed=[None] * count,
        summary=dict(
            status="not_applicable",
            reason="structural_unavailable",
            activeSeconds=0.0,
            coveredSeconds=0.0,
            faultSeconds=0.0,
        ),
    )
    return dict(
        transportId=TRANSPORT,
        policyId=POLICY,
        ruleId=rule["cardId"],
        equipmentId=q["equipmentId"],
        result=result,
        trace=trace,
    )


def assess(n, p, means, cell, b, count, proof, st, rule, mode, test, unix):
    if proof is None:
        return None, "unknown_proof"
    if proof == 0:
        return None, "equipment_off"
    if st is None:
        return None, "unknown_context"
    if st not in rule["allowedStates"]:
        return None, "operating_state_not_applicable"
    if mode is None:
        return None, "unknown_context"
    facts = []
    if any(v["reason"] == "arithmetic_unavailable" for v in means.values()):
        facts.append("arithmetic_unavailable")
    if any(v["reason"] == "current_missing" for v in means.values()) or (
        n in (2, 3) and not number(cell("SP"))
    ):
        facts.append("missing_required_input")
    if not test and unix - mode < p["modeDelaySeconds"]:
        facts.append("mode_delay")
    if any(
        not v["ready"] and v["reason"] not in ("arithmetic_unavailable", "current_missing")
        for v in means.values()
    ):
        facts.append("measurement_warmup")
    if n == 1 and count is None:
        facts.append("transition_history_warmup")
    raw = None
    if (
        all(v["ready"] for v in means.values())
        and (n != 1 or count is not None)
        and "missing_required_input" not in facts
    ):
        try:
            raw = predicate(n, p, means, cell, b, count)
        except ArithmeticError:
            facts.append("arithmetic_unavailable")
    if facts:
        return None, next(x for x in PRIORITY if x in facts)
    return raw, None
