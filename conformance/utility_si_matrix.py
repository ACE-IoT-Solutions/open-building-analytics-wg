"""Named SQL-only aggregate cells; no global/native-Python or Level2 promotion."""

from conformance.utility_si import PROFILE, membership, capability, profile_digest


def profile_cells(root, card, reports):
    manifest, reference = membership(root)
    required = {row["caseId"] for row in manifest["cases"] if row["ruleId"] == card["id"]}
    cells = {}
    for language in ("python", "rust", "sql", "r", "axon", "cdl"):
        cell = {
            "status": "not implemented",
            "casesRequired": len(required),
            "casesPassed": 0,
            "reason": "Aggregate Level1; whole typed coverage, no series/elapsed-duration claim.",
            "reports": [],
        }
        record = card["implementations"][language].get("profiles", {}).get(PROFILE, {})
        if record.get("status") in {"implemented", "verified"}:
            cell["status"] = "failing"
            try:
                capability(card, language, reference, root)
                matching = [
                    r
                    for r in reports
                    if r.get("evaluationProfile") == PROFILE and r.get("language") == language
                ]
                if not matching:
                    raise ValueError("No fresh utility profile report")
                for report in matching:
                    rows = [r for r in report["results"] if r["ruleId"] == card["id"]]
                    if {r["caseId"] for r in rows} != required or any(
                        not r["pass"] or r["differences"] or r["level"] != 1 for r in rows
                    ):
                        raise ValueError("Utility typed membership/result differs")
                    if report["corpusDigest"] != profile_digest(root, language):
                        raise ValueError("Stale utility profile report")
                cell.update(
                    status="verified",
                    casesPassed=len(required),
                    reports=[r.get("_path", "utilityprofile") for r in matching],
                )
            except (ValueError, KeyError) as error:
                cell["reason"] = str(error)
        cells[language] = cell
    return {
        PROFILE: {
            "authorityId": manifest["authorityId"],
            "conformanceLevel": 1,
            "coverageName": "whole-typed-aggregate",
            "languages": cells,
        }
    }
