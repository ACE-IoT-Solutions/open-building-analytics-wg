"""Independent held-bank and operational fold for private source-first SZ candidate."""

import math
import sys
from collections import deque
from typing import Any
from fractions import Fraction

from .numeric import RANK, Value, div, mul, number, predicate, reason, sub, unknown


def bit(x):
    n = number(x).value
    return bool(n) if n in (0, 1) else None


def classify(b, cell):
    commands = []
    for coil in ("heating", "cooling"):
        if not b[coil + "Installed"]:
            commands.append(0)
            continue
        raw = cell(b["coils"][coil]["commandColumn"])
        v = number(raw).value
        if v is None or not 0 <= v <= 100:
            return {
                "state": None,
                "reason": "missing_command" if raw is None else "invalid_command",
            }
        commands.append(v)
    raw = cell(b["outdoorTopology"]["damperColumn"])
    damper = number(raw).value
    if damper is None or not 0 <= damper <= 100:
        return {"state": None, "reason": "missing_command" if raw is None else "invalid_command"}
    raw = cell(b["outdoorTopology"]["minimumEndpoint"]["column"])
    endpoint = number(raw).value
    if endpoint is None or not 0 <= endpoint <= 100:
        return {"state": None, "reason": "missing_endpoint" if raw is None else "invalid_endpoint"}
    h, c = commands
    matches = [
        h > 0 and c == 0 and damper == endpoint,
        h == 0 and c == 0 and endpoint < damper < 100,
        h == 0 and c > 0 and damper == 100,
        h == 0 and c > 0 and damper == endpoint,
    ]
    states = [i + 1 for i, v in enumerate(matches) if v]
    if len(states) > 1:
        return {"state": None, "reason": "ambiguous_state"}
    return {"state": states[0] if states else 5, "reason": None}


def mean(history, current, at, window, proof, gap):
    if proof is False:
        return unknown("proof_off")
    if proof is None:
        return unknown("unknown_proof")
    if current.value is None:
        return unknown("current_missing")
    if window == 0:
        return current
    left = at - window
    pieces = []
    covered = 0.0
    for start, end, value in history:
        overlap = max(0.0, min(end, at) - max(start, left))
        if overlap > 0:
            pieces.append((value, overlap))
            covered += overlap
    if covered < window:
        return unknown("gap" if gap else "measurement_warmup")
    scale = max((abs(v) for v, _ in pieces), default=0)
    if scale == 0:
        return Value(0.0)
    if scale <= (sys.float_info.max / 2) / window:
        total = 0.0
        for v, overlap in pieces:
            total += v * overlap
        result = total / window
    else:
        total = 0.0
        for v, overlap in pieces:
            total += (v / scale) * (overlap / window)
        result = max(-1.0, min(1.0, total)) * scale
    return Value(result) if math.isfinite(result) else unknown("arithmetic_unavailable")


def fractions(b, cell):
    flow = b["totalFlow"]
    if flow["source"] == "measured":
        total = number(cell(flow["column"]))
    else:
        speed = number(cell(flow["fanSpeedColumn"]))
        spec = flow["MaxCoolSpeed"]
        maximum = number(spec["constant"] if "constant" in spec else cell(spec["column"]))
        if (speed.value is not None and not 0 <= speed.value <= 100) or (
            maximum.value is not None and not 0 < maximum.value <= 100
        ):
            total = unknown("input_ineligible")
        else:
            total = div(mul(speed, number(flow["designCoolingFlow"]["constant"])), maximum)
    if total.value is not None and total.value <= 0:
        total = unknown("input_ineligible")
    minimum = number(cell(b["activeMinimumDemand"]["column"]))
    if minimum.value is not None and minimum.value < 0:
        minimum = unknown("input_ineligible")
    minimum = mul(number(100), div(minimum, total))
    if b["method"] == "thermalRatio":
        m, r, o = (number(cell(k)) for k in ("M", "R", "O"))
        selected = mul(number(100), div(sub(m, r), sub(o, r)))
    else:
        outdoor = number(cell(b["outdoorFlowStation"]["column"]))
        if outdoor.value is not None and outdoor.value < 0:
            outdoor = unknown("input_ineligible")
        selected = mul(number(100), div(outdoor, total))
    return selected, minimum


def summarize(segments, omitted, count, floor):
    active = sum(s["activeSeconds"] for s in segments)
    covered = sum(s["coveredSeconds"] for s in segments)
    fault = sum(s["faultSeconds"] for s in segments)
    status, why = "not_assessed", None
    if omitted:
        status, why = "not_applicable", "structural_unavailable"
    elif not count:
        why = "no_data"
    elif fault > 0:
        status = "fault"
    elif covered > 0:
        if covered / active >= floor:
            status = "pass"
        else:
            why = "insufficient_coverage"
    else:
        reasons = {s["reason"] for s in segments}
        for r in ["unknown_proof", "unknown_context", "unknown_reportability"] + RANK:
            if r in reasons:
                why = r
                break
        if why is None:
            if active > 0:
                why = (
                    "operator_suppressed"
                    if all(
                        s["reason"] == "operator_suppressed"
                        for s in segments
                        if s["activeSeconds"] > 0
                    )
                    else "no_coverage"
                )
            elif "operating_state_not_applicable" in reasons:
                status, why = "not_applicable", "operating_state_not_applicable"
            elif "equipment_off" in reasons:
                status, why = "not_applicable", "equipment_off"
            else:
                why = "no_active_time"
    return dict(
        status=status, reason=why, activeSeconds=active, coveredSeconds=covered, faultSeconds=fault
    )


def evaluate(rule, admitted):
    d, c, p, windows, mapping, micros, omitted = admitted
    b = d["unitaryBinding"]
    cols = d["columns"]
    n = len(micros)
    held = [60.0 if i + 1 < n and micros[i + 1] - micros[i] == 60000000 else 0.0 for i in range(n)]
    trace: dict[str, Any] = {
        "timestampUtc": d["timestampsUtc"],
        "state": [],
        "processedMeans": {k: [] for k in sorted(windows)},
        "transitionCount": [],
        "rawReason": [],
        "operatorSuppression": [],
        "heldSeconds": held,
        "segments": [],
    }
    result: dict[str, Any] = {
        "policyId": "oba-g36-fcu-sz-60s-v1",
        "raw": [],
        "unsuppressedConfirmed": [],
        "confirmed": [],
    }
    if omitted:
        for _ in range(n):
            trace["state"].append({"state": None, "reason": "structural_unavailable"})
            for k in windows:
                trace["processedMeans"][k].append(
                    dict(value=None, ready=False, reason="structural_unavailable")
                )
            trace["transitionCount"].append(None)
            trace["rawReason"].append("structural_unavailable")
            trace["operatorSuppression"].append(None)
            for k in ("raw", "unsuppressedConfirmed", "confirmed"):
                result[k].append(None)
        result["summary"] = summarize([], True, n, p["coverageFloor"])
        return result, trace
    histories = {k: deque() for k in windows}
    baseline = None
    transitions = deque()
    previous_state = None
    streak = None
    for i, us in enumerate(micros):
        t = (us - micros[0]) / 1000000
        epoch = Fraction(us, 1000000)

        def cell(k):
            return cols[k][i] if k in cols else None

        proof = bit(cell(b["proof"]["column"]))
        suppression = bit(cell(b["operatorSuppression"]["column"]))
        state = classify(b, cell)
        known = state["state"]
        gap = i > 0 and micros[i] - micros[i - 1] != 60000000
        if gap or proof is not True:
            histories = {k: deque() for k in windows}
            baseline = None
            transitions = deque()
            previous_state = None
            streak = None
        if known is None:
            baseline = None
            transitions = deque()
            previous_state = None
        elif proof is True:
            if baseline is None:
                baseline = t
            elif previous_state != known:
                transitions.append(t)
            previous_state = known
        current = {k: number(cell(mapping[k])) for k in windows}
        if c == 6 and not b["MATInstalled"]:
            current["M"] = unknown("structural_branch_unavailable")
        for k, v in current.items():
            if v.value is None:
                histories[k] = deque()
        # Only completed intervals with no overlap at this row or any later cut expire.
        # Keep crossing endpoints and chronological arithmetic order unchanged.
        for k, history in histories.items():
            left = t - windows[k]
            while history and history[0][1] <= left:
                history.popleft()
        while transitions and transitions[0] <= t - 3600:
            transitions.popleft()
        mode = number(cell(b["servedGroups"]["latestModeChangedColumn"])).value
        if mode is not None and Fraction.from_float(mode) > epoch:
            mode = None
        mode_age = float(epoch - Fraction.from_float(mode)) if mode is not None else 0.0
        start = p["testModeStartedAt"]
        test_start = float(Fraction.from_float(start) - epoch)
        test_end = float(Fraction.from_float(start + p["testModeDurationSeconds"]) - epoch)
        cuts = {0.0: "observation"}
        if held[i]:
            # Absolute configured event times produce native binary64 local offsets.
            start = p["testModeStartedAt"]
            if start >= 0:
                for event, at in [
                    ("test_end", start + p["testModeDurationSeconds"]),
                    ("test_start", start),
                ]:
                    offset = float(Fraction.from_float(at) - epoch)
                    if 0 < offset < 60:
                        cuts.setdefault(offset, event)
            if mode is not None:
                offset = p["modeDelaySeconds"] - mode_age
                if 0 < offset < 60:
                    cuts.setdefault(offset, "mode_expiry")
        offsets = sorted(cuts)
        for j, offset in enumerate(offsets):
            at = t + offset
            means = {}
            for k in windows:
                hist = list(histories[k])
                if offset > 0 and current[k].value is not None and proof is True:
                    hist.append((t, at, current[k].value))
                means[k] = mean(hist, current[k], at, windows[k], proof, gap and offset == 0)
                if c == 6 and k == "M" and not b["MATInstalled"]:
                    means[k] = unknown("structural_unavailable")
            counter = (
                sum(at - 3600 < x <= at for x in transitions)
                if baseline is not None and at - baseline >= 3600
                else None
            )
            v = {k: number(value) for k, value in p.items()}
            for key, desc in rule["operands"].items():
                stage = desc["stage"]
                if stage == "held-mean":
                    symbol = desc["columnSymbol"]
                    a = means[symbol]
                    if a.reason == "structural_unavailable":
                        a = unknown("structural_branch_unavailable")
                    elif a.reason == "current_missing":
                        a = unknown("missing_required_input")
                    elif a.reason == "gap":
                        a = unknown("measurement_warmup")
                    v[key] = a
                elif stage == "current":
                    symbol = desc["columnSymbol"]
                    v[key] = number(cell(mapping.get(symbol, symbol)))
                elif stage == "fixed":
                    v[key] = number(desc["value"])
                elif stage == "complete-left-open-hour":
                    v[key] = (
                        number(counter)
                        if counter is not None
                        else unknown("transition_history_warmup")
                    )
            if c == 6:
                selected, minimum = fractions(b, cell)
                v["selectedOutdoorFraction"] = selected
                v["minimumOutdoorFraction"] = minimum
            test = start >= 0 and test_start <= offset < test_end
            if proof is None:
                raw = unknown("unknown_proof")
            elif proof is False:
                raw = unknown("equipment_off")
            elif known is None or mode is None:
                raw = unknown("unknown_context")
            elif known not in rule["allowedStates"]:
                raw = unknown("operating_state_not_applicable")
            else:
                raw = predicate(c, v)
                if not test and mode_age + offset < p["modeDelaySeconds"]:
                    mode_unknown = unknown("mode_delay")
                    raw = (
                        unknown(reason([raw, mode_unknown])) if raw.value is None else mode_unknown
                    )
            if raw.value is True:
                if streak is None:
                    streak = at
                unsuppressed = at - streak >= (0 if test else p["alarmDelaySeconds"])
            else:
                streak = None
                unsuppressed = False if raw.value is False else None
            public = unsuppressed if suppression is False else None
            if offset == 0:
                trace["state"].append(state)
                trace["transitionCount"].append(counter if c == 4 else None)
                trace["rawReason"].append(raw.reason)
                trace["operatorSuppression"].append(suppression)
                for k, a in means.items():
                    trace["processedMeans"][k].append(
                        dict(value=a.value, ready=a.value is not None, reason=a.reason)
                    )
                result["raw"].append(raw.value)
                result["unsuppressedConfirmed"].append(unsuppressed)
                result["confirmed"].append(public)
            if held[i]:
                end = offsets[j + 1] if j + 1 < len(offsets) else 60.0
                duration = end - offset
                active = proof is True and (known is None or known in rule["allowedStates"])
                covered = active and suppression is False and raw.value is not None
                fault = covered and public is True
                why = raw.reason
                if why not in (
                    "unknown_proof",
                    "equipment_off",
                    "unknown_context",
                    "operating_state_not_applicable",
                ):
                    if suppression is None:
                        why = "unknown_reportability"
                    elif suppression:
                        why = "operator_suppressed"
                trace["segments"].append(
                    dict(
                        sourceRow=i,
                        startOffsetSeconds=offset,
                        endOffsetSeconds=end,
                        event=cuts[offset],
                        state=state,
                        raw=raw.value,
                        unsuppressedConfirmed=unsuppressed,
                        confirmed=public,
                        operatorSuppression=suppression,
                        reason=why,
                        activeSeconds=duration if active else 0.0,
                        coveredSeconds=duration if covered else 0.0,
                        faultSeconds=duration if fault else 0.0,
                    )
                )
        if held[i] and proof is True:
            for k, a in current.items():
                if a.value is not None:
                    histories[k].append((t, t + 60, a.value))
    result["summary"] = summarize(trace["segments"], False, n, p["coverageFloor"])
    return result, trace
