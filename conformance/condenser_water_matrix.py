"""Six disjoint source-boolean profile cells; never canonical/global evidence."""

from typing import Any
import jsonschema
from conformance.condenser_water_protocol import (
    AUTHORITY,
    LANGUAGES,
    OUTPUT,
    PATHS,
    PROFILE,
    RULES,
    SERIES,
    capability,
    membership,
)


def profile_cells(root, card, reports) -> dict[str, Any]:
    from conformance.profiles import validate_report

    failures = (ValueError, KeyError, TypeError, OSError, jsonschema.ValidationError)
    problem, manifest, reference = None, None, None
    try:
        manifest, reference = membership(root)
    except failures as error:
        problem = str(error)
    required = (
        set()
        if manifest is None
        else {row["caseId"] for row in manifest["cases"] if row["ruleId"] == card.get("id")}
    )
    cells = {}
    for language in LANGUAGES:
        record = card.get("implementations", {}).get(language, {}).get("profiles", {}).get(PROFILE)
        declared = (
            isinstance(record, dict)
            and type(record.get("status")) is str
            and record["status"] in {"implemented", "verified"}
        )
        cell = dict(
            status="failing" if declared else "not implemented",
            casesRequired=len(required),
            casesPassed=0,
            reason="Source-boolean Level2 profile is unavailable.",
            reports=[],
        )
        if language not in PATHS:
            cell["status"] = "not implemented"
            cells[language] = cell
            continue
        try:
            if problem is not None:
                raise ValueError(problem)
            if reference is None:
                raise ValueError("Missing CW primary membership reference")
            capability(root, card, language, reference)
            if card.get("id") not in RULES or len(required) != 7:
                raise ValueError("CW primary card has no exact nonempty seven-case subset")
            evidence = [
                r
                for r in reports
                if r.get("evaluationProfile") == PROFILE and r.get("language") == language
            ]
            if not evidence:
                raise ValueError("CW primary profile has no result report")
            for report in evidence:
                literal = {k: v for k, v in report.items() if not k.startswith("_")}
                if not validate_report(literal, root):
                    raise ValueError("Stale CW primary profile evidence")
                subset = [row for row in report["results"] if row["ruleId"] == card["id"]]
                if len(subset) != 7 or any(
                    not row["pass"] or row["differences"] or row["level"] != 2 for row in subset
                ):
                    raise ValueError("CW primary result failed or lacks source Level2")
            cell.update(
                status="verified",
                casesPassed=7,
                reason="Seven complete source-boolean envelopes match at Level2; no canonical claim.",
                reports=[r.get("_path", "profile report") for r in evidence],
            )
        except failures as error:
            cell["reason"] = str(error)
            if str(error) == "Stale CW primary profile evidence":
                cell["status"] = "stale"
            elif str(error) == "CW primary profile has no result report":
                cell["status"] = "unverified"
        cells[language] = cell
    return {
        PROFILE: dict(
            authorityId=AUTHORITY,
            outputContractId=OUTPUT,
            conformanceLevel=2,
            seriesSemantics=SERIES,
            languages=cells,
        )
    }
