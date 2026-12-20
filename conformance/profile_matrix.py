"""Independent profile cells; no capability gate activation or global verification."""

from conformance.profiles import SZVAV, membership, capability, validate_report
import jsonschema
from typing import Any


def profile_cells(root, card, reports) -> dict[str, Any]:
    if card.get("id") == "openfdd.vav-2":
        from conformance.terminal_setback import profile_cells as terminal_cells

        return terminal_cells(root, card, reports)
    if type(card.get("id")) is str and card["id"] in {
        "openfdd.zone-co2-hi",
        "openfdd.zone-rh",
        "openfdd.zone-temp-sp",
    }:
        from conformance.zone_comfort import PROFILE, membership as zone_membership
        from conformance.zone_comfort import profile_cells as zone_cells

        manifest, _ = zone_membership(root)
        cells = zone_cells(root, card, reports)[PROFILE]
        cells = {
            language: {
                **cell,
                "status": "verified" if cell["status"] == "passing" else cell["status"],
            }
            for language, cell in cells.items()
        }
        return {
            PROFILE: {
                **{
                    key: manifest[key]
                    for key in (
                        "authorityId",
                        "outputContractId",
                        "conformanceLevel",
                        "seriesSemantics",
                    )
                },
                "languages": cells,
            }
        }
    if type(card.get("id")) is str and card["id"] in {
        "openfdd.util-interval",
        "openfdd.util-monthly",
    }:
        from conformance.utility_si_matrix import profile_cells as utility_cells

        return utility_cells(root, card, reports)
    if type(card.get("id")) is str and card["id"] in {
        "openfdd.cw-apr-1",
        "openfdd.cw-fan-1",
        "openfdd.cw-opt-1",
    }:
        from conformance.condenser_water_matrix import profile_cells as cw_cells

        return cw_cells(root, card, reports)
    if card.get("id") == "openfdd.chw-1":
        from conformance.chilled_water import profile_cells as chw_cells

        return chw_cells(root, card, reports)
    if card.get("id") == "openfdd.oa-1":
        from conformance.minimum_oa import profile_cells as oa_cells

        return oa_cells(root, card, reports)
    if (
        card.get("family") != "g36.szvav"
        or not (root / "spec/evaluation-profiles/registry.json").exists()
    ):
        return {}
    manifest, reference = membership(root, SZVAV)
    required = {r["caseId"] for r in manifest["cases"] if r["ruleId"] == card["id"]}
    cells = {}
    for language in ("python", "rust"):
        cell = dict(
            status="not implemented",
            casesRequired=len(required),
            casesPassed=0,
            reason="Missing or unavailable profile capability.",
            reports=[],
        )
        implementation = card.get("implementations", {}).get(language, {})
        record = implementation.get("profiles", {}).get(SZVAV)
        if (
            isinstance(record, dict)
            and type(record.get("status")) is str
            and record["status"] in {"implemented", "verified"}
        ):
            # A declared available profile is failing until its binding and
            # complete own evidence validate, including a nonempty subset.
            cell["status"] = "failing"
        try:
            capability(card, language, SZVAV, reference, root)
            if not required:
                raise ValueError("Card has no own profile membership subset")
            cell["status"] = "failing"
            evidence = [
                r
                for r in reports
                if r.get("evaluationProfile") == SZVAV and r["language"] == language
            ]
            if not evidence:
                raise ValueError("Profile has no result report")
            for report in evidence:
                literal = {k: v for k, v in report.items() if not k.startswith("_")}
                if not validate_report(literal, root):
                    raise ValueError("Stale profile evidence")
                subset = [r for r in report["results"] if r["ruleId"] == card["id"]]
                if any(not r["pass"] or r["differences"] or r["level"] != 2 for r in subset):
                    raise ValueError("Profile result failed or lacks Level 2")
            cell.update(
                status="verified",
                casesPassed=len(required),
                reason="Exact native profile subset passes.",
                reports=[r.get("_path", "profile report") for r in evidence],
            )
        except (ValueError, KeyError, jsonschema.ValidationError) as error:
            cell["reason"] = str(error)
            if str(error) == "Stale profile evidence":
                cell["status"] = "stale"
            elif str(error) == "Profile has no result report":
                cell["status"] = "unverified"
        cells[language] = cell
    return {
        SZVAV: dict(
            authorityId=manifest["authorityId"], stateScope=manifest["stateScope"], languages=cells
        )
    }


def policy_obligations(root):
    manifest, _ = membership(root, SZVAV)
    return {
        "oba-g36-fcu-sz-60s-v1": dict(
            status="open",
            casesRequired=155,
            casesPassed=0,
            reason="Preserved shared operational witnesses have no native execution admission.",
            preservationInventory=manifest["preservationInventory"],
        )
    }
