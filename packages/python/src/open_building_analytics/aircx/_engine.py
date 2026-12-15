"""One isolated batch fold with observed-window and calendar ownership."""

from copy import deepcopy
from typing import Any

from ._binding import admit_binding
from ._clock import elapsed_compare
from ._daily import Daily
from ._evidence import current_parent, resolve_cohort
from ._errors import Refusal
from ._input import admit_input
from ._leaves import ordinary
from ._numbers import ArithmeticUnavailable, subtract
from ._parameters import associated_target, resolve
from ._results import bounds
from ._sensors import MIX, OPEN, Sensors


def evaluate_condition(condition_id, frame, *, aircx_binding, parameters=None):
    """Evaluate educational reference screening logic; this is not commissioned control."""
    try:
        binding, zone = admit_binding(condition_id, deepcopy(aircx_binding))
        p, parameter_evidence, spec = resolve(condition_id, binding, deepcopy(parameters))
        admitted = admit_input(frame, binding, zone)
        return Run(condition_id, binding, zone, p, spec, parameter_evidence).evaluate(admitted)
    except Refusal as error:
        return error.envelope()


class Run:
    def __init__(self, condition, binding, zone, p, spec, evidence):
        self.condition, self.binding, self.zone = condition, binding, zone
        self.p, self.spec, self.evidence = p, spec, evidence
        self.group = binding["groupId"]
        self.associated = associated_target(condition)
        self.bank = []
        self.startup = None
        self.records, self.aborts, self.observations = [], [], []
        self.sensors = Sensors(p, self.emit, self.aborts) if self.group == "economizer" else None
        self.daily = (
            Daily(condition, spec, binding, p, zone) if spec["resultKind"] == "local-date" else None
        )

    def emit(self, record):
        if record["collectorId"] in self.spec["collectorIds"]:
            self.records.append(record)

    def clear(self, tick, reason):
        if self.bank:
            self.aborts.append(
                {
                    "collectorId": self.spec["collectorIds"][0],
                    "bounds": bounds(self.bank),
                    "interruptedAtMicros": str(tick),
                    "reason": reason,
                }
            )
            self.bank.clear()
        self.startup = None

    def target(self, values):
        if not self.associated:
            return None, None
        cohort = self.binding["optionalTargets"][self.associated[0]]
        if cohort.get("kind") == "absent":
            return None, "target_unavailable"
        value, _, reason = resolve_cohort(cohort, values, self.group)
        return value, reason

    def evaluate(self, admitted):
        previous = None
        for index, (tick, local, values) in enumerate(admitted):
            gap = previous is not None and tick - previous > 300_000_000
            row = {"tick": tick, "local": local}
            if self.daily:
                if self.daily.day is not None and local.date() != self.daily.day:
                    self.emit(self.daily.finish(tick, gap))
                    self.daily.day = None
                if self.daily.day is None:
                    self.daily.begin(row, f"/input/rows/{index}/timestamp")
            if gap:
                self.clear(tick, "data_gap")
                if self.sensors:
                    self.sensors.clear(tick, "data_gap")
            parent = current_parent(self.binding, values, self.p, self.spec)
            row.update(means=parent["means"], members=parent["members"], proof=parent["proof"])
            observation: dict[str, Any] = {
                "timestampMicros": str(tick),
                "localDate": local.date().isoformat(),
                "proof": parent["proof"],
                "parentEligibility": parent["parent"],
                "collectionEligibility": "unknown" if parent["parent"] == "unknown" else "excluded",
                "dailyEligibility": None,
                "reason": parent["reason"],
                "unavailableCohortIds": parent["unavailable"],
                "sensorQualification": None,
                "sensorLatches": None,
                "sensorPassAtMicros": None,
            }
            if self.daily:
                target, issue = (
                    self.target(values) if parent["parent"] == "eligible" else (None, None)
                )
                if issue and issue != "target_unavailable" and self.associated:
                    observation["unavailableCohortIds"].append(
                        self.binding["optionalTargets"][self.associated[0]]["cohortId"]
                    )
                daily, collection, reason = self.daily.add(row, parent, target, gap)
                observation.update(
                    dailyEligibility=daily,
                    collectionEligibility=collection,
                    reason=parent["reason"]
                    or (
                        "data_gap"
                        if gap
                        else ("missing_evidence" if issue == "target_unavailable" else issue)
                        or reason
                    ),
                )
            elif self.sensors:
                self.economizer(row, parent, observation, gap)
            else:
                self.regular(row, parent, values, observation, gap)
            observation["unavailableCohortIds"] = sorted(set(observation["unavailableCohortIds"]))
            self.observations.append(observation)
            previous = tick
        pending = (
            self.daily.pending() if self.daily else (self.sensors.pending() if self.sensors else [])
        )
        if self.bank:
            span = self.bank[-1]["tick"] - self.bank[0]["tick"]
            short = (
                elapsed_compare(span, self.p["analysisWindowSeconds"])
                and len(self.bank) < self.p["minimumSamples"]
            )
            pending.append(
                {
                    "collectorId": self.spec["collectorIds"][0],
                    "kind": "window",
                    "bounds": bounds(self.bank),
                    "reason": "insufficient_count" if short else "window_pending",
                    "calendar": None,
                    "qualityIssues": [],
                }
            )
        elif not self.daily and self.group == "airside" and self.startup is not None:
            if admitted and admitted[-1][0] - self.startup < 900_000_000:
                pending.append(
                    {
                        "collectorId": self.spec["collectorIds"][0],
                        "kind": "window",
                        "bounds": None,
                        "reason": "warmup",
                        "calendar": None,
                        "qualityIssues": [],
                    }
                )
        order = {MIX: 0, OPEN: 1}
        self.records.sort(key=lambda r: (int(r["emittedAtMicros"]), order.get(r["collectorId"], 2)))
        self.aborts.sort(
            key=lambda r: (int(r["interruptedAtMicros"]), order.get(r["collectorId"], 2))
        )
        return {
            "profileId": self.binding["profileId"],
            "conditionId": self.condition,
            "groupId": self.group,
            "equipmentId": self.binding["equipmentId"],
            "inputCount": len(admitted),
            "completedRecords": self.records,
            "observationEligibility": self.observations,
            "pendingState": pending,
            "abortedBanks": self.aborts,
            "parameterEvidence": self.evidence,
        }

    def regular(self, row, parent, values, observation, gap):
        tick = row["tick"]
        if parent["parent"] != "eligible" or parent["proof"] != "on":
            reason = parent["reason"] or "proof_off"
            self.clear(tick, reason)
            observation.update(
                collectionEligibility="unknown" if parent["parent"] == "unknown" else "excluded",
                reason=reason,
            )
            return
        if self.group == "airside":
            if self.startup is None:
                self.startup = tick
            if tick - self.startup < 900_000_000:
                observation.update(
                    collectionEligibility="warmup", reason="data_gap" if gap else "warmup"
                )
                return
        if self.condition.endswith("high-loop-pressure"):
            cohort = self.binding["cohorts"]["outdoorTemperature"]
            value, _, issue = resolve_cohort(cohort, values, self.group)
            if issue:
                self.clear(tick, issue)
                observation["unavailableCohortIds"].append(cohort["cohortId"])
                observation.update(collectionEligibility="unknown", reason=issue)
                return
            row["means"]["outdoorTemperature"] = value
        row["target"], row["target_reason"] = self.target(values)
        observation.update(collectionEligibility="collecting", reason="data_gap" if gap else None)
        if self.group == "airside":
            self.complete(tick, observation)
            self.bank.append(row)
        else:
            self.bank.append(row)
            self.complete(tick, observation)

    def complete(self, tick, observation):
        if not self.bank:
            return
        span = self.bank[-1]["tick"] - self.bank[0]["tick"]
        blocked = None
        if self.group == "economizer" and elapsed_compare(span, self.p["maximumSpanSeconds"]):
            blocked = "maximum_span_exceeded"
        elif not elapsed_compare(span, self.p["analysisWindowSeconds"]):
            return
        elif len(self.bank) < self.p["minimumSamples"]:
            if self.group == "economizer":
                return
            blocked = "insufficient_count"
        record, failed = ordinary(
            self.condition,
            self.bank,
            tick,
            self.spec,
            self.p,
            self.binding,
            self.associated,
            blocked,
        )
        self.emit(record)
        self.bank.clear()
        if failed:
            observation["reason"] = "arithmetic_unavailable"

    def economizer(self, row, parent, observation, gap):
        assert self.sensors is not None
        tick = row["tick"]
        sensor_selected = self.condition.endswith("temperature-sensor-inconsistency")
        if parent["parent"] != "eligible":
            self.clear(tick, parent["reason"])
            self.sensors.clear(tick, parent["reason"])
            qualification, _ = self.sensors.qualification()
        else:
            qualification, reason, arithmetic = self.sensors.update(row)
            observation.update(
                collectionEligibility="collecting", reason="data_gap" if gap else None
            )
            if not sensor_selected:
                if qualification != "qualified":
                    self.clear(tick, reason)
                    observation.update(
                        collectionEligibility="sensor_blocked", reason="data_gap" if gap else reason
                    )
                else:
                    try:
                        applicable = self.applicable(row)
                        if not applicable:
                            self.clear(tick, "leaf_not_applicable")
                            observation.update(
                                collectionEligibility="leaf_not_applicable",
                                reason="data_gap" if gap else "leaf_not_applicable",
                            )
                        else:
                            self.bank.append(row)
                            self.complete(tick, observation)
                    except ArithmeticUnavailable:
                        self.clear(tick, "arithmetic_unavailable")
                        observation.update(
                            collectionEligibility="unknown", reason="arithmetic_unavailable"
                        )
            if arithmetic:
                observation["reason"] = "arithmetic_unavailable"
        latches, passed = self.sensors.exposure()
        observation.update(
            sensorQualification=qualification, sensorLatches=latches, sensorPassAtMicros=passed
        )

    def applicable(self, row):
        leaf = self.condition.rsplit(".", 1)[1]
        if leaf == "insufficient-outdoor-intake":
            return True
        m = row["means"]
        reference = (
            m["returnTemperature"]
            if self.binding["economizerMethod"] == "differential-dry-bulb"
            else self.p["fixedHighLimitTemperature"]
        )
        favorable = (
            subtract(reference, m["outdoorTemperature"]) > self.p["economizerTemperatureMargin"]
        )
        return (
            favorable and m["coolingCommand"] > self.p["coolingCallThreshold"]
            if leaf == "insufficient-economizing"
            else not favorable
        )
