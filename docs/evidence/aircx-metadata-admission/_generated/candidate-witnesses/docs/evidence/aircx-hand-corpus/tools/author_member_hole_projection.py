"""Project literal first-hole hand traces onto two-member source cohorts.

No numeric AST, predicate, mean, state fold or detector is evaluated.
"""

from pathlib import Path
from copy import deepcopy
import json
import hashlib

B = Path("/tmp/oba-aircx-final-hand-corpus-20261214/docs/evidence/aircx-hand-corpus")
P = B.parent / "aircx-condition-proposal"
conditions = {
    json.loads(p.read_text())["conditionId"]: json.loads(p.read_text())
    for p in (P / "conditions").glob("*.json")
}
TEMPLATES = {
    "aircx.air.low-sat": "air-low-sat-missing",
    "aircx.air.high-sat": "air-high-sat-missing",
    "aircx.air.low-duct-pressure": "air-low-pressure-missing",
    "aircx.air.high-duct-pressure": "air-high-pressure-missing",
    "aircx.air.no-sat-target-reset": "air-daily-supply-missing",
    "aircx.air.no-pressure-target-reset": "air-daily-pressure-missing",
    "aircx.air.unoccupied-fan-operation": "air-daily-unoccupied-missing",
    "aircx.hw.low-water-delta-t": "hw-low-delta-first-return-hole",
    "aircx.hw.high-supply-water-temperature": "hw-high-supply-missing",
    "aircx.hw.high-loop-pressure": "hw-high-pressure-missing",
    "aircx.hw.no-loop-pressure-target-reset": "hw-daily-pressure-missing",
    "aircx.hw.no-supply-water-target-reset": "hw-daily-supply-missing",
    "aircx.econ.temperature-sensor-inconsistency": "econ-sensor-mixing-missing",
    "aircx.econ.insufficient-economizing": "econ-insufficient-economizing-missing",
    "aircx.econ.unnecessary-economizing": "econ-unnecessary-economizing-missing",
    "aircx.econ.excess-outdoor-intake": "econ-excess-intake-missing",
    "aircx.econ.insufficient-outdoor-intake": "econ-insufficient-intake-missing",
}
TARGETS = {
    "aircx.air.no-sat-target-reset": "supplyTemperatureTarget",
    "aircx.air.no-pressure-target-reset": "ductPressureTarget",
    "aircx.hw.no-loop-pressure-target-reset": "loopPressureTarget",
    "aircx.hw.no-supply-water-target-reset": "supplyWaterTemperatureTarget",
}


def pretty(obj, depth=0):
    if isinstance(obj, dict):
        if not obj:
            return "{}"
        if all(not isinstance(v, (dict, list)) for v in obj.values()):
            return json.dumps(obj, ensure_ascii=False)
        return (
            "{\n"
            + ",\n".join(
                "  " * (depth + 1) + json.dumps(k) + ": " + pretty(v, depth + 1)
                for k, v in obj.items()
            )
            + "\n"
            + "  " * depth
            + "}"
        )
    if isinstance(obj, list):
        if not obj:
            return "[]"
        return (
            "[\n"
            + ",\n".join("  " * (depth + 1) + pretty(v, depth + 1) for v in obj)
            + "\n"
            + "  " * depth
            + "]"
        )
    return json.dumps(obj, ensure_ascii=False)


created = []
for cond, template in TEMPLATES.items():
    folder = B / "cases" / template
    base = json.loads((folder / "case.json").read_text())
    expected = json.loads((folder / "expected.json").read_text())
    contract = conditions[cond]
    selected = [
        ("cohorts", name, "global")
        for name in contract["fullParent"]["requiredCohorts"]
    ]
    selected += [
        ("cohorts", name, "leaf")
        for name in contract["fullParent"].get("leafSpecificRequiredCohorts", [])
    ]
    if cond in TARGETS:
        selected += [("optionalTargets", TARGETS[cond], "target")]
    for section, name, scope in selected:
        for masked in ["a", "b"]:
            c = deepcopy(base)
            x = deepcopy(expected)
            cohort = c["binding"][section][name]
            old = cohort["members"][0]
            column = old["column"]
            columns = [column + "__a", column + "__b"]
            members = []
            for suffix, newcol in zip(["a", "b"], columns, strict=True):
                member = deepcopy(old)
                member.update(
                    memberId=old["memberId"] + "." + suffix,
                    column=newcol,
                    provenance="Synthetic distinct declared aggregate member; fixed order, no point dropping",
                )
                members.append(member)
            cohort["members"] = members
            cohort["scopeProvenance"] = (
                "Fixed two-member ordered source-role inventory; both required for a mean"
            )
            # Restore the template's former first missing role before choosing this hole.
            # Every template first block is one raw row; next block is complete/fault data.
            assert c["input"]["blocks"][0]["repeat"] == 1
            c["input"]["blocks"][0]["values"] = deepcopy(
                c["input"]["blocks"][1]["values"]
            )
            c["input"]["columns"].remove(column)
            c["input"]["columns"] += columns
            c["input"]["columns"].sort()
            for index, block in enumerate(c["input"]["blocks"]):
                value = block["values"].pop(column)
                block["values"][columns[0]] = value
                block["values"][columns[1]] = value
                if index == 0:
                    block["values"][column + "__" + masked] = None
            first = x["observationBlocks"][0]["value"]
            first.update(
                proof="on",
                reason="missing_evidence",
                unavailableCohortIds=[cohort["cohortId"]],
                collectionEligibility="unknown",
            )
            first["parentEligibility"] = "unknown" if scope == "global" else "eligible"
            if contract["resultKind"] == "local-date":
                first["dailyEligibility"] = "unknown"
            if scope == "global" and cond in TARGETS:
                # Literal previously derived first GLOBAL-hole daily count, not a row fold.
                for record in x["envelope"]["completedRecords"]:
                    record["metrics"]["parentEligibleCount"].update(
                        value=287, wireHex="0x1.1f00000000000p+8"
                    )
            identifier = (
                template + "-cohort-" + cohort["cohortId"] + "-member-" + masked
            )
            c.update(
                id=identifier,
                title="Required "
                + name
                + " member"
                + masked
                + " unknown; preserve whole cohort",
            )
            c["basis"]["derivation"] = (
                "This is a DATA-cell hole: both fixed member columns remain declared. At first original row, member"
                + masked
                + " is null and its partner is known; the required"
                + scope
                + " cohort cannot drop a member or read only one endpoint. Every later row duplicates the original bounded known wire value in both members, so exact ordered sum/divide2 preserves that value. "
                + (
                    "Full parent is unknown first; all rest of the literal family startup/qualification/window/date trace is the independently authored frozen missing template."
                    if scope == "global"
                    else "Global parent remains eligible; only the selected"
                    + (
                        " target-reset stream is unknown, parent count288/target287 retained."
                        if scope == "target"
                        else " DP-specific OAT collection is unknown; no global HW temperature/daily prerequisite is introduced."
                    )
                )
                + " Original template "
                + template
                + " preserves all literal phase times, bounds, verdicts, means and RLE apart from this explicitly declared cohort/parent qualification. No evaluator is used."
            )
            c["basis"]["sourceLocators"] += [
                "Member-hole projection hand-plan: fixed all-member means, no proof-ANY projection"
            ]
            dest = B / "cases" / identifier
            dest.mkdir()
            for filename, obj in [("case.json", c), ("expected.json", x)]:
                text = pretty(obj) + "\n"
                assert json.loads(text) == obj
                (dest / filename).write_text(text)
            created.append(
                {
                    "id": identifier,
                    "conditionId": cond,
                    "role": name,
                    "scope": scope,
                    "maskedMember": masked,
                    "literalTemplate": template,
                }
            )
assert len(created) == 156, len(created)
out = B.parent / "aircx-member-hole-projection"
parts = []
for start in range(0, len(created), 24):
    part = out / f"cases-part-{start // 24 + 1:02}.json"
    part.write_text(json.dumps({"cases": created[start : start + 24]}, indent=2) + "\n")
    parts.append(
        {
            "path": part.name,
            "caseCount": len(created[start : start + 24]),
            "sha256": hashlib.sha256(part.read_bytes()).hexdigest(),
        }
    )
(out / "cases-index.json").write_text(
    json.dumps(
        {
            "scope": "156 structural projections of frozen literal hand traces, no FDD evaluation",
            "caseCount": 156,
            "parts": parts,
        },
        indent=2,
    )
    + "\n"
)
print(len(created))
