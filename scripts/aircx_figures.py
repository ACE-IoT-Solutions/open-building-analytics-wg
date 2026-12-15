"""Readonly C6 process/equipment/timing presentation from declared hand evidence."""

from copy import deepcopy


def process_graph(condition):
    group = condition["groupId"]
    order = (
        "Check OLD bank before current append"
        if group == "airside"
        else "Append current before readiness"
    )
    nodes = [
        {"id": "binding", "label": "Explicit selected condition / ordered cohorts / identity"},
        {
            "id": "clock",
            "label": "Original UTC microsecond row; close prior observed local date first",
        },
        {"id": "parent", "label": "Full parent and chosen operation proof known and eligible?"},
        {
            "id": "unknown",
            "label": "NO: excluded/unknown evidence; preserve qualified reasons and actual reset/abort",
        },
        {"id": "order", "label": order},
        {
            "id": "ready",
            "label": "Actual selected window/date ready with required quality and count?",
        },
        {
            "id": "pending",
            "label": "NO: pending or specified terminal rejection; EOF never invents completion",
        },
        {
            "id": "predicate",
            "label": "YES: evaluate displayed named branches; skipped arithmetic stays not evaluated",
        },
        {
            "id": "record",
            "label": "Named completed record + independent companions; no raw/confirmed/duration adapter",
        },
    ]
    edges = [
        {"from": a, "to": b}
        for a, b in [
            ("binding", "clock"),
            ("clock", "parent"),
            ("parent", "unknown"),
            ("parent", "order"),
            ("order", "ready"),
            ("ready", "pending"),
            ("ready", "predicate"),
            ("predicate", "record"),
        ]
    ]
    if group == "economizer":
        nodes.insert(
            4,
            {
                "id": "sensor",
                "label": "Eligible current row: BOTH sensor collectors first; qualification/latches stay independent",
            },
        )
        nodes.insert(
            5,
            {
                "id": "blocked",
                "label": "Downstream unqualified: retain sensor evidence; no selected-leaf assessment",
            },
        )
        edges.remove({"from": "parent", "to": "order"})
        edges.extend(
            [
                {"from": "parent", "to": "sensor"},
                {"from": "sensor", "to": "blocked"},
                {"from": "sensor", "to": "order"},
            ]
        )
    return {"nodes": nodes, "edges": edges}


def equipment(card, condition):
    return {
        "kind": "qualified-cohorts",
        "groupId": condition["groupId"],
        "highlightRoles": [r["name"] for r in card["roles"]["required"]],
        "textAlternative": "Commissioned ordered "
        + condition["groupId"]
        + " cohorts supply a full parent context. Every member keeps its hardware ID, column, unit and provenance. These are qualified cohort references, not claimed exact physical sensors or automatically discovered points.",
    }


def timing(card, example):
    envelope = example["expected"]["envelope"]
    return {
        "kind": "completed-window-hand-evidence",
        "workedCaseId": card["workedExample"],
        "caption": "Literal hand record bounds and actual emission observations. No numerical C6 implementation or raw/confirmed timeline exists.",
        "inputCount": envelope["inputCount"],
        "records": [
            {
                "collectorId": r["collectorId"],
                "bounds": deepcopy(r["bounds"]),
                "emittedAtMicros": r["emittedAtMicros"],
                "status": r["status"],
                "reason": r["reason"],
            }
            for r in envelope["completedRecords"]
        ],
        "pendingState": deepcopy(envelope["pendingState"]),
        "abortedBanks": deepcopy(envelope["abortedBanks"]),
    }
