"""Pin a manually selected coverage inventory; no FDD calculation or evaluator."""

import hashlib
import json
from collections import Counter
from pathlib import Path

ROOT = Path("/tmp/oba-aircx-reviewed-hand-corpus-20261214")
B = ROOT / "docs/evidence/aircx-hand-corpus"
OPERATIONAL = Path(
    "/tmp/oba-aircx-operational-contract-20261214/docs/evidence/aircx-operational-contract/hand"
)
S = Path(
    "/tmp/oba-aircx-full-source-review-20261214/docs/evidence/aircx-full-source-review/hand-source-discriminators.json"
)
C = ROOT / "docs/evidence/aircx-condition-cases/controls/clock-hand.json"
# Explicit human-selected mappings. They assert policy equivalence, never exact
# equality of every abstract operand to a different whole-run chronology.
whole = """air-known-off-valid-collects|air-daily-supply-gate-off
 air-unknown-proof|proof-any-air-low-sat-known0-unknown-a
 air-warmup-still-daily|air-daily-supply-fault
 optional-pressure-target-hole|air-selected-sat-ignores-missing-pressure-target
 statically-speed-selected20|proof-speed-air-low-sat-20percent-off
 statically-speed-selected21|proof-speed-air-low-sat-21percent-on
 status-off-speed-high|proof-status-off-unbound-speed-air-low-sat
 warmup900|air-low-sat-fault
 AND-false-skips-unneeded-mean|hw-overflow-pump25-skips-temporal-oat
 AND-true-needs-OAT|hw-overflow-pump50-attempts-temporal-oat
 global-role-cannot-be-shortcut|econ-insufficient-economizing-missing-cohort-return-member-a
 known-damper-fault-skips-Q|econ-insufficient-economizing-fault
 mean-left-to-right-cancellation|target-order-lost-small-addend
 mean-order-distinct|target-order-cancellation-first
 mean-overflow-not-cancelled-later|air-required-current-member-sum-overflow
 day-start-after-midnight|air-daily-composite-gap-partial-missing-lowcount
 day-start-midnight|hw-daily-pressure-fault
 empty-unoccupied-hour|air-daily-unoccupied-boundary
 empty-weekend-schedule|air-daily-unoccupied-fault
 final-eof-no-midnight|hw-daily-pressure-eof-no-midnight
 newdate-current-unknown-does-not-poison-old|hw-daily-newdate-unknown-does-not-poison
 pressure-fallback-equality|air-daily-unoccupied-pressure-equality
 runtime30-boundary|air-daily-unoccupied-boundary
 skipped-date|hw-daily-skipped-date-no-record
 air-default-count-equal10|air-old10-inclusive
 air-default-count9|air-old9-current10-no-rescue
 air-old-before-current|air-old-ready-eof-no-trigger
 econ-max3600-count-short|econ-sensor-maxspan-before-count
 econ-max3600|econ-sensor-maxspan-before-count
 econ1799-pending|econ-downstream-1799-count31-pending
 econ1800-count10|econ-downstream-1800-count10
 econ1800-count9|econ-downstream-1800-count9
 hw-append-current|hw-5700-count20-inclusive
 hw-count19|hw-5400-count19-terminal-insufficient
 hw60-not-full-parent|hw-default3600-count21-still-pending
 sensor-count19|econ-mixing-1800-count19-retained
 temporal-half-even|air-temporal-even-halves
 temporal-half-odd|air-temporal-odd-halves
 unsupported-econ-mode-clears-bank|econ-applicability-false-clears-then-reentry
 all-day-known-off|hw-daily-pressure-gate-off
 boiler-one-on-one-unknown|proof-any-hw-low-water-delta-t-known1-unknown-a
 boiler-zero-and-unknown|proof-any-hw-low-water-delta-t-known0-unknown-a
 incomplete-precedes-suspicious-range|hw-daily-pressure-missing
 off-missing-everything|hw-low-delta-proof-off
 on-known-inside-oat-hole|hw-high-pressure-missing-cohort-outdoor-member-a
 on-known-inside-one-target-hole|hw-daily-pressure-missing
 high-hw-dp-oat60|hw-high-pressure-outdoor60
 high-hw-dp-positive|hw-high-pressure-fault
 high-hw-dp-pump45|hw-high-pressure-boundary
 high-hw-supply-positive|hw-high-supply-fault
 high-hw-supply-pump35|hw-high-supply-pump35
 high-hw-supply130|hw-high-supply-boundary
 high-pressure-upper30|air-high-pressure-boundary
 high-sat-damper60|air-high-sat-boundary
 high-sat-positive|air-high-sat-fault
 high-sat-reheat25|air-high-sat-reheat25
 hw-pressure-reset2_5|hw-daily-pressure-boundary
 hw-supply-reset10|hw-daily-supply-boundary
 insufficient-econ-Q59|econ-open80-q59-fault
 insufficient-econ-open80-Q60|econ-open80-q60-equality
 insufficient-intake-q4|econ-insufficient-q4-fault
 insufficient-intake-q5|econ-insufficient-intake-boundary
 low-hw-delta10|hw-low-delta-default-boundary
 low-hw-delta9|hw-low-delta-default-fault
 low-sat-mean50|air-low-sat-boundary
 low-sat-positive|air-low-sat-positive60
 pressure-reset-range-quarter|air-daily-pressure-boundary
 sat-reset-range2|air-daily-supply-boundary
 sensor-lower4|sensor-lower-first4
 sensor-lower5|sensor-lower-both5
 sensor-upper5|sensor-upper-both5
 unnecessary-econ30|econ-unnecessary-economizing-boundary
 unnecessary-econ31|econ-unnecessary-economizing-fault
 excess-intake-q40-d30|econ-excess-q40-d30-boundary
 excess-intake-q41-d31|econ-excess-q41-d31-fault
 closed-open-pass-not-required|econ-sensor-mixing-healthy
 closing-does-not-clear-open-failure|econ-sensor-other-pass-keeps-open-latch
 freshness3600-inclusive|econ-sensor-fresh3600-expiry3900
 freshness3601-expired|econ-sensor-fresh3600-expiry3900
 new-failure-blocks-current-row|econ-current-sensor-failure-before-ready-child
 new-pass-admits-current-row|econ-insufficient-economizing-fault
 new-run-only-initialization|econ-sensor-mixing-fault
 open-count20-waits|econ-sensor-open-count20-pending
 open-count21-difference5-passes|econ-sensor-open-boundary
 open-count21-difference6-fails|econ-sensor-open-fault
 open-start-does-not-sample|econ-sensor-open-warmup-eof
 open-unknown-blocks|econ-sensor-open-healthy
 open300-adds|econ-sensor-open-healthy
 other-test-pass-cannot-repair|econ-sensor-other-pass-keeps-open-latch
 qualifying-open-pass-clears-own|econ-sensor-open-healthy"""
M = {
    line.strip().split("|")[0]: line.strip().split("|")[1]
    for line in whole.splitlines()
}
primitive = {
    "absolute-five-C",
    "absolute-zero-C",
    "declared-inch-pressure",
    "declared-psi-pressure",
    "difference-five-K",
}
abstract = {
    "low-sat-fraction25": "The original abstract tuple combines mean60 with only25% of0..100 commands strictly>10. That fraction bounds mean<=32.5, so no legal whole trace isolates that impossible tuple. Whole air-low-sat-fraction25 isolates the actual25% atom with the second comparison skipped; original tuple remains an independent abstract control."
}
source_map = {
    "high-sat-scaling": "air-high-sat-reheat25",
    "reheat-equality10": "air-low-sat-fraction25",
    "pressure-temporal-versus-zone-halves": "air-pressure-temporal-not-zone-halves",
    "pressure30-equality": "air-high-pressure-boundary",
    "airside-count-equality": "air-old10-inclusive",
    "airside-close-before-current": "air-old9-current10-no-rescue",
    "sat-reset2-equality": "air-daily-supply-boundary",
    "pressure-reset-quarter-equality": "air-daily-pressure-boundary",
    "unoccupied-sample-not-duration": "air-daily-unoccupied-irregular",
    "empty-hour": "air-daily-unoccupied-boundary",
    "econ-proof-conflict": "proof-status-off-unbound-speed-econ-excess-outdoor-intake",
    "sensor-max60": "econ-sensor-maxspan-before-count",
    "open-damper-count20": "econ-sensor-open-count20-pending",
    "hw-all-pump-cohort": "hw-high-supply-all-pump-members",
    "hw-tracking-does-not-gate": "hw-low-delta-default-fault",
    "fahrenheit-tracking-denominator": "air-tracking-fahrenheit-ratio",
    "hw-window-call-boundary": "hw-default3600-count21-still-pending",
    "hw-count20": "hw-5700-count20-inclusive",
    "hw-low-delta-equality": "hw-low-delta-default-boundary",
    "hw-daily-supply-range10": "hw-daily-supply-boundary",
}
source_abstract = {
    "zone-pooling": "The original variable-N source example changes the commissioned zone set between observations. This contract requires fixed nonempty ordered cohorts and no point dropping. Keep the source arithmetic discriminator abstract; whole fixed-cohort controls do not falsely claim a varying-membership execution."
}
M.update(
    {
        "dp-max-equality-excluded": "hw-parent-dp-max-equality",
        "dp-min-equality-excluded": "hw-parent-dp-min-equality",
        "supply-min-equality-excluded": "hw-parent-supply-min-equality",
        "return-min-equality-excluded": "hw-parent-return-min-equality",
        "on-one-missing-one-outside": "hw-parent-missing-before-outside",
        "unknown-proof-known-outside": "hw-parent-proof-unknown-before-outside",
        "excess-intake-q125": "econ-excess-q125-unreliable",
        "insufficient-intake-q0": "econ-insufficient-q0-unreliable",
        "excess-reliability-gate-before-flags": "econ-excess-q125-unreliable",
        "both-failures-survive-gap": "sensor-both-fail-gap-other-test-repair",
        "mix-failure-survives-missing": "sensor-failed-mixing-survives-missing",
        "open-failure-survives-off": "sensor-failed-open-survives-off",
        "ratio-average-not-average-ratio": "econ-excess-q40-d30-boundary",
        "fahrenheit-tracking-threshold": "air-tracking-fahrenheit-ratio",
    }
)
source_map.update(
    {
        "ddb-overwrite": "econ-configured-ddb-no-hl-overwrite",
        "oaf-average-of-ratios": "econ-excess-q40-d30-boundary",
        "ventilation-zero-average": "econ-insufficient-q0-unreliable",
        "hw-dp-max": "hw-parent-dp-max-equality",
        "hw-minima-variant": "hw-parent-supply-min-equality",
        "hw-return-bound-visual-control": "hw-parent-return-min-equality",
    }
)
notes = {
    "hw-count19": "Whole control explicitly overrides analysis window5400 because default7200/19 is infeasible with maxgap300. Original abstract default count tuple remains separately pinned.",
    "hw-append-current": "Whole20-row count equality uses explicit5700 override; default7200 needs>=25 rows. APPEND-current behavior is unchanged.",
    "hw-count20": "Default7200/20 is infeasible atmaxgap300; declared5700 override is explicit, not a modified default.",
    "freshness3601-expired": "Whole trace demonstrates expiry at age3900, not the exact3601 atom; the original exact boundary remains literal independent authority.",
    "new-run-only-initialization": "Whole trace observes clean initialization, not a second API invocation carrying an old object; row reset-field negative remains separately uncovered.",
    "qualifying-open-pass-clears-own": "Whole trace establishes a matching positive from a clean latch; clearing a previously failed same open test still needs a transition witness.",
    "open-count21-difference6-fails": "Whole trace uses mean9F rather than6F; same strict>5 behavior, original exact6 remains abstract.",
    "low-hw-delta9": "Whole trace uses paired5/deficit15 rather than9/11; same positive branch, exact9 primitive tuple retained.",
    "unnecessary-econ31": "Whole trace uses damper50>30, not exact31; source31 atom remains separately literal.",
    "new-pass-admits-current-row": "Actual final sensor pass1800 immediately becomes first child observation1800.",
    "reheat-equality10": "Whole four-member fraction trace includes three exact10 commands excluded from strict>10 selection.",
    "hw-tracking-does-not-gate": "Whole target-absent capture retains the independent low-delta result; exact finite-bad-tracking tuple is separate.",
}

out = B / "coverage-ledger"
out.mkdir(exist_ok=True)
rows = []
for path in sorted(OPERATIONAL.glob("*/*.json")):
    local = out / "authorities" / "operational" / path.parent.name / path.name
    local.parent.mkdir(parents=True, exist_ok=True)
    local.write_bytes(path.read_bytes())
    control = json.loads(path.read_text())
    identifier = control["id"]
    row = {
        "id": identifier,
        "authority": "operational121",
        "sourcePath": str(local.relative_to(ROOT)),
        "sourceSha256": hashlib.sha256(path.read_bytes()).hexdigest(),
    }
    if identifier in M:
        row.update(
            status="whole_behavioral",
            caseIds=[M[identifier]],
            qualification=notes.get(
                identifier,
                "Whole trace exercises the same named policy branch; abstract operands/counts need not be identical. Original literal control remains independently authoritative.",
            ),
        )
    elif identifier in primitive:
        row.update(
            status="primitive_or_admission",
            caseIds=[],
            qualification="Exact scalar conversion control is retained as input-codec evidence; not a condition verdict or fabricated completed record.",
        )
    elif identifier in abstract:
        row.update(
            status="justified_abstract_only",
            caseIds=["air-low-sat-fraction25"],
            qualification=abstract[identifier],
        )
    else:
        row.update(
            status="retained_abstract",
            caseIds=[],
            qualification="Exact alternate operands/cut/metadata event remain a separately pinned hand control, not a fabricated whole outcome. The bounded whole corpus supplies all17 seven-kind conditions and the independently selected genuine-branch supplement; no exhaustive cross-product claim.",
        )
    rows.append(row)
source_copy = out / "authorities" / "source-discriminators.json"
source_copy.write_bytes(S.read_bytes())
for control in json.loads(S.read_text())["controls"]:
    identifier = control["id"]
    row = {
        "id": identifier,
        "authority": "source30",
        "sourcePath": str(source_copy.relative_to(ROOT)),
        "sourceFileSha256": hashlib.sha256(S.read_bytes()).hexdigest(),
    }
    if identifier in source_map:
        row.update(
            status="whole_behavioral",
            caseIds=[source_map[identifier]],
            qualification=notes.get(
                identifier,
                "Same source discriminator is exercised with the declared fixed-cohort/full-parent chronology; original exact scalar operands remain independent.",
            ),
        )
    elif identifier in source_abstract:
        row.update(
            status="justified_abstract_only",
            caseIds=[],
            qualification=source_abstract[identifier],
        )
    else:
        row.update(
            status="retained_abstract",
            caseIds=[],
            qualification="Exact source discriminator is retained as abstract authority; no whole equivalence silently inferred. Related condition seven-kind cases do not claim to reproduce these exact scalar values/default-alternative comparisons.",
        )
    rows.append(row)
for control in json.loads(C.read_text())["cases"]:
    row = {
        "id": control["id"],
        "authority": "clock23",
        "sourcePath": str(C.relative_to(ROOT)),
        "sourceFileSha256": hashlib.sha256(C.read_bytes()).hexdigest(),
        "status": "primitive_or_admission",
        "caseIds": [],
        "qualification": "Exact literal codec/calendar admission control. Invalid/ambiguous/out-of-domain inputs fail before any completed-condition output; no synthetic verdict is attached.",
    }
    if control["id"] in {"new-york-spring-23h", "new-york-fall-25h"}:
        row.update(
            status="whole_behavioral",
            caseIds=[
                "hw-daily-pressure-spring23"
                if "spring" in control["id"]
                else "hw-daily-pressure-fall25"
            ],
            qualification="Exact actual full-date target reset with pinned IANA23/25h bounds; clock primitive retains its own date/tick witness.",
        )
    rows.append(row)
assert len(rows) == 174, len(rows)
for row in rows:
    for identifier in row["caseIds"]:
        assert (B / "cases" / identifier / "case.json").exists(), identifier
for authority in ["operational121", "source30", "clock23"]:
    records = [row for row in rows if row["authority"] == authority]
    # Compact parallel records keep the maintained audit readable and below500lines.
    (out / (authority + ".json")).write_text(
        '{\n  "records": [\n'
        + ",\n".join("    " + json.dumps(row, ensure_ascii=False) for row in records)
        + "\n  ]\n}\n"
    )
summary = {
    "scope": "Final bounded coverage ledger; abstract authority remains explicit, no numerical evaluation",
    "sourceCounts": {"operational": 121, "source": 30, "clock": 23},
    "total": 174,
    "statusCounts": dict(Counter(row["status"] for row in rows)),
    "wholeCaseCount": 454,
    "notRuntimeAcceptance": True,
    "retainedAbstract": [
        row["authority"] + ":" + row["id"]
        for row in rows
        if row["status"] == "retained_abstract"
    ],
}
(out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
print(json.dumps(summary, indent=2))
