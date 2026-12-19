"""Exact named profile/card validation; source/data only, no native imports."""

import json
import struct
from conformance.zone_comfort import membership, RULES, PROFILE, checked


def exact(value, *, ordered=True):
    kind = type(value)
    if kind is float:
        return ("binary64", struct.pack(">d", value).hex())
    if kind is dict:
        keys = list(value) if ordered else sorted(value)
        return ("mapping", [(key, exact(value[key], ordered=ordered)) for key in keys])
    if kind is list:
        return ("list", [exact(v, ordered=ordered) for v in value])
    if kind in (bool, int, str, type(None)):
        return (kind.__name__, value)
    raise ValueError("Unexpected nonliteral source metadata type")


def validate_card(path, root):
    errors = []
    try:
        card = json.loads(path.read_bytes())
        if card["id"] not in RULES or card["pipeline"] != {
            "zoneComfort": dict(policyId=PROFILE, ruleId=card["id"])
        }:
            raise ValueError("Wrong exact zone identity/pipeline")
        manifest, reference = membership(root)
        own = [r for r in manifest["cases"] if r["ruleId"] == card["id"]]
        if {r["kind"] for r in own} != {
            "healthy",
            "fault",
            "boundary",
            "missing",
            "gate_off",
            "gap",
            "irregular",
        }:
            raise ValueError("Missing seven independent kinds")
        for item in own:
            case = checked(root, item["case"])
            request = checked(root, item["request"])
            expected = checked(root, item["expected"])
            authority = (
                checked(root, case["authority"]) if "caseId" not in case["authority"] else None
            )
            if authority is None:
                raw = (root / case["authority"]["path"]).read_bytes()
                import hashlib

                if hashlib.sha256(raw).hexdigest() != case["authority"]["sha256"]:
                    raise ValueError("Hand authority drift")
                hand = next(
                    c for c in json.loads(raw)["cases"] if c["id"] == case["authority"]["caseId"]
                )
                if exact(request["input"]) != exact(hand["input"]) or exact(
                    expected, ordered=False
                ) != exact(
                    {
                        "expected19": hand["expected19"],
                        "expectedSidecars": hand["expectedSidecars"],
                    },
                    ordered=False,
                ):
                    raise ValueError("Frozen vector expected/input changed")
        contract = json.loads((root / "spec/zone-comfort/v1/parameter-contract.json").read_bytes())
        defaults = {r["name"]: r["default"] for r in card["parameters"]}
        if exact(defaults) != exact(contract["numericDefaultsByRule"][card["id"]]):
            raise ValueError("Card defaults differ from pinned native parameter contract")
        recipe = json.loads(
            (
                root / "docs/evidence/zone-comfort-native-20261218/actor3/BINDING-RECIPES.json"
            ).read_bytes()
        )["cases"]
        for item in own:
            request = checked(root, item["request"])
            if exact(request["bindingRecipe"]) != exact(recipe[item["caseId"]]):
                raise ValueError(
                    "Binding/sourceUnit recipe differs from unchanged canonical authority"
                )
        for parameter in card["parameters"]:
            if (
                parameter["kind"] != "number"
                or parameter["domain"] != "finite-binary64"
                or parameter["min"] is not None
                or parameter["max"] is not None
            ):
                raise ValueError("Unfaithful finite/unbounded parameter domain")
        if len({p["name"] for p in card["parameters"]}) != len(card["parameters"]):
            raise ValueError("Duplicate parameter")
        for language, value in card["implementations"].items():
            if value["status"] != "not_implemented" or value["path"] is not None:
                raise ValueError("Global capability must remain unavailable")
        cap = card["implementations"]["python"]["profiles"][PROFILE]
        if cap["membershipManifest"] != reference:
            raise ValueError("Named membership mismatch")
        roles = {
            r["name"]: r
            for r in json.loads((root / "spec/roles/oba-roles.json").read_bytes())["roles"]
        }
        for row in card["roles"]["required"] + card["roles"]["optional"]:
            actual = roles[row["name"]]
            if row["unit"] != actual["unit"] or row["quantityKind"] != actual["quantityKind"]:
                raise ValueError("Local role mismatch")
        if {f["kind"] for f in card["figures"]} != {"equipment", "logic", "timing"}:
            raise ValueError("Missing3figures")
        for row in card["figures"]:
            descriptor = json.loads((path.parent / row["path"]).read_bytes())
            if not (path.parent / descriptor["svg"]).is_file():
                raise ValueError("Missing original SVG")
        notes = (path.parent / "notes.md").read_text()
        if any(f"## {n}." not in notes for n in range(1, 15)):
            raise ValueError("Missing14DoD sections")
    except (OSError, ValueError, KeyError, TypeError, StopIteration) as error:
        errors.append(str(error))
    return errors
