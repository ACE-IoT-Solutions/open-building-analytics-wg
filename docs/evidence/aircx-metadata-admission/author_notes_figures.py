"""Render original teaching prose and literal hand timing; no numerical evaluator."""

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from scripts.aircx_metadata import definition, presentation  # noqa: E402
from scripts.aircx_figures import equipment, timing  # noqa: E402

GROUP_NOTES = {
    "airside": "The complete airside parent includes supply temperature, pressure, zone dampers, zone reheat and explicit operation proof. Ordinary collection begins after the named 900-second startup and checks the OLD 900-second bank before current append. The parent count is at least 10. Daily collection is separate: complete known ON and known OFF rows can be eligible, and ordinary warmup does not suppress daily evidence. A schedule is mandatory for the unoccupied diagnostic.",
    "hot-water": "Boiler status proof is explicit; there is no pump-speed substitute or added low-load gate. known OFF skips unused numeric evidence. known ON needs every pressure/supply/return/pump member before strict source envelope checks2.5<DP<25psi,125<S<190F and115<R<180F. Outdoor temperature belongs only to the pressure leaf. Ordinary parent windows append current before readiness and use 7200seconds/at least 20observations. The published standalone60-minute leaf timing is a documented variant, not the selected parent.",
    "economizer": "Both sensor collectors run before downstream collection on every globally eligible current row, independently of whether a leaf is applicable. Mixing uses 1800seconds/at least 20observations. Fully-open collection requires current damper>90, observed 300-second stabilization and more than 20 post-stabilization observations. Each matching failure latch survives missing/OFF/gap/closing and is repaired only by its own pass or a new call. Positive qualification is currently usable only through age 3600seconds. Downstream banks use 1800seconds/at least 10observations and must remain strictly below 3600seconds maximum span; a duration-ready short count is retained.",
}

for path in sorted((ROOT / "rules/aircx").glob("*/card.yaml")):
    card = json.loads(path.read_text())
    condition = definition(card, ROOT)
    worked = path.parent / "vectors" / card["workedExample"]
    case = json.loads((worked / "case.json").read_text())
    expected = json.loads((worked / "expected.json").read_text())
    example = {"case": case, "expected": expected}
    for kind, data in [
        ("equipment", equipment(card, condition)),
        ("logic", presentation(card, ROOT)),
        ("timing", timing(card, example)),
    ]:
        target = path.parent / "figures" / f"{kind}.json"
        target.parent.mkdir(exist_ok=True)
        target.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    metrics = []
    records = []
    for record in expected["envelope"]["completedRecords"]:
        b = record["bounds"]
        records.append(
            f"- `{record['collectorId']}`: observed bounds `{b['firstSampleMicros']}` to `{b['lastSampleMicros']}` microseconds, {b['sampleCount']} observations; emitted only at original `{record['emittedAtMicros']}`; hand status `{record['status']}`."
        )
        for name, value in record["metrics"].items():
            detail = (
                f"{value['value']} {value['unit']}"
                if value["state"] == "available"
                else value["state"] + " / " + value.get("reason", "")
            )
            metrics.append(f"- `{name}`: {detail}.")
    related = "\n".join(
        f"- [Related definition {v}](../../../rules/{v.rsplit('.', 1)[0]}/{v.rsplit('.', 1)[1]}/notes.md)."
        for v in card["variants"]
    )
    # Source screening IDs have dot-free rule names under openfdd; conventional
    # family/id directories are retained by the supplied variant list.
    if not related:
        related = "No admitted same-condition variant is asserted. The plant/economizer teaching material provides context, not a substitute equation."
    daily = (
        "A selected reset diagnostic assesses only an actually completed local date. Required local-midnight bounds must have unique UTC mappings. New-row quality cannot retroactively poison the prior completed date; a cross-date gap belongs to the just-closed date. The final incomplete date remains pending. Observed quality flags are retained; primary order is data_gap, incomplete_day, missing_evidence, no_eligible_data, insufficient_count. Later count gates are skipped when earlier quality blocks. Factual parent/target counts and finite observed target ranges can remain visible without a verdict."
        if condition["resultKind"] == "local-date"
        else "Ordinary EOF does not trigger a ready OLD bank or invent a future observation. A real gap above 300seconds resets collectors under this group policy. Only actual nonempty aborted banks are reported."
    )
    text = f"""# {card["title"]}

{card["summary"]}

## Why it matters

{card["whyItMatters"]}

## Applicability and complete input scope

{GROUP_NOTES[condition["groupId"]]}

Cohorts are fixed, nonempty and ordered, with explicit member hardware IDs, columns, units and provenance. No missing member is dropped and zero pump commands remain in the mean. Status ANY means any known numeric 1 is ON, all known 0 is OFF, otherwise unknown. An explicitly selected complete mean-speed proof is a different permitted air/economizer binding; there is no dynamic fallback. Declared equipment identity remains text, and numeric members cannot alias its reserved identity column. Required-role availability alone does not establish any of these qualifications.

## Governing relations and source units

The page's equation and symbol table are read-only labels for qualified completed-window metrics and resolved source wire parameters. They are not an executable AST. The procedural graph retains admission, qualification, timing, count/quality and short-circuit decisions separately. False eligibility is not taught as a healthy predicate.

Canonical measurements and overrides use SI. Each temperature member converts by `(C * binary64(9/5)) + 32`, with rounding after both operations; temperature differences multiply by the same 1.8 without adding32. Pressure uses `Pa / 249.08891` for inH2O or `Pa / 6894.757293168` for psi, never a rounded reciprocal. Convert members first, then sum in declared order, divide, and aggregate rows chronologically. Arithmetic sample means are not held-time weighted means. Thermal outdoor fraction is the mean of paired row ratios followed by100, not a ratio of mean temperatures. Unoccupied run percentages use 100*ONcount/unoccupiedCount. Zone and thermal fractions use per-row ratios, then the chronological mean, then 100. Never reassociate, clip, drop a member or rescue an overflow with later cancellation.

The parameter table shows canonical SI defaults and machine/API envelope bounds. The exact domain, source default/unit, source locator, effective-wire check and conditional binding scope remain in the policy registry. A displayed zero machine lower endpoint does not override a strictlypositive domain. Dynamic attempted overflow is unassessed with qualified arithmetic evidence; skipped arithmetic is not an error. Static nonfinite conversions and invalid ordered envelopes refuse configuration.

## Timing and missing evidence

{daily}

Unknown numeric cells, absent optional targets, unavailable arithmetic and skipped comparisons are distinct. Optional tracking does not gate ordinary leaves. Unselected optional streams are not converted or summed, even when validly bound. A target denominator of signed zero makes the tracking percentage unavailable while preserving computed paired means; it does not fabricate zero error or suppress an independent ordinary leaf.

## Worked hand example

`{case["id"]}` contains {expected["envelope"]["inputCount"]} original observations. The original case/expected JSON and compactRLE are downloadable without a CSV or a raw/confirmed adapter. These are literal hand expectations, not results from an available C6 implementation.

{case["basis"]["derivation"]}

Recorded hand bounds and actual emission:

{chr(10).join(records)}

Named hand metrics, including explicit skipped states:

{chr(10).join(metrics)}

## False positives, limits and tuning

Stable loads can legitimately produce a constant target or a persistent command pattern. Sensor bias, wrong active targets, incomplete cohorts, schedule mistakes and wrong units can imitate the symptom. Inspect the observed input, eligibility, companions and quality before changing a target; no commissioned control action is provided. Tune only declared functional parameters with an explicit source or commissioning basis. The OBA maxgap 300, startup 900 and positive freshness 3600 are fixed v1 policy controls, not hidden sliders.

## Likely causes and next checks

{chr(10).join("- " + v for v in card["likelyCauses"])}

## Variants and source conflicts

{related}

Related screens may use different operands, units, directions, windows or qualifications; a link does not establish numerical equivalence. PNNLprose/figures and the pinned VOLTTRON applications differ in documented places. The selected corrected policy retains the full parent timing/count contract, explicitly resolves the source conflicts, and is not literal agent execution. The complete source ledger and operational selections are retained with the immutable pre-native evidence. Source-unit means and completed records remain distinct from faithful Open-FDD `sourceSummary` decimalstrings and from canonical G36 duration summaries.

## Provenance, licence and implementation boundary

Primary locator: PNNL-27338 {condition["source"]["section"]}, Figure{condition["source"]["figure"]}. The pinned report, read-only source inventory, explicit OBA selections and independently authored hand evidence are linked from the family policy. No source PDF, copied flowchart artwork or blanket source-code licence is redistributed. Original prose/diagrams are CC-BY-4.0.

All six native targets remain not_implemented. The card is draft; full-corpus independent review and later handwritten native admission are separate gates. The typed C6 completed-window contract has no raw/confirmed/fault-duration mapping. Worker requests must refuse this unavailable family before interpreting its clocks, binding or parameters. This page does not establish certification, legal applicability, field accuracy or readiness for a building.
"""
    (path.parent / "notes.md").write_text(text)
print("17 original note sets and51 readonly figure payloads authored")
