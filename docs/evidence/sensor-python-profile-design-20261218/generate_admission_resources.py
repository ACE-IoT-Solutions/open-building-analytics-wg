"""Data-only trusted contract/index proposal; never admits canonical metadata."""

import hashlib
import json
from pathlib import Path

NATIVE = Path("packages/python/src/open_building_analytics/sensor_sweeps")
PROPOSAL = Path("/tmp/oba-sensor-python-profile-proposal-level2-20261218")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(value):
    return (
        json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False)
        + "\n"
    ).encode()


def main():
    excluded = {
        "admission.py",
        "_source/admission.json",
        "_source/registration.json",
        "_source/profile-contracts.json",
        "_source/native-source-index.json",
    }
    pins = {
        str(p.relative_to(NATIVE)): sha(p.read_bytes())
        for p in sorted(NATIVE.rglob("*"))
        if p.is_file()
        and str(p.relative_to(NATIVE)) not in excluded
        and (p.suffix == ".py" or p.parent == NATIVE / "_source")
    }
    source_index = canonical(
        {
            "scope": "Scientific/transport package bytes; admission.py excluded from self-pin cycle and independently artifact/source-reviewed",
            "files": pins,
        }
    )
    receipt = json.loads((PROPOSAL / "receipt.json").read_bytes())
    activation = {
        "schemaVersion": "oba-sensor-profile-activation-v1",
        "profiles": {
            r["id"]: {
                "profileId": r["profileId"],
                "scientificCardSha256": r["scientificCardSha256"],
            }
            for r in receipt["profiles"]
        },
    }
    activation_bytes = canonical(activation)
    profiles = {}
    for row in receipt["profiles"]:
        selected = row["id"]
        slug = selected.removeprefix("openfdd.")
        card = json.loads(
            (PROPOSAL / "positive-variants/rules/openfdd" / slug / "card.yaml").read_bytes()
        )
        child = card["implementations"]["python"]["profiles"][row["profileId"]]
        membership = json.loads((PROPOSAL / "postimages" / row["membership"]["path"]).read_bytes())
        profiles[selected] = {
            "profileId": row["profileId"],
            "activeCapability": child,
            "activeImplementations": card["implementations"],
            "defaultImplementations": json.loads(
                (PROPOSAL / "postimages/rules/openfdd" / slug / "card.yaml").read_bytes()
            )["implementations"],
            "scientificCardSha256": row["scientificCardSha256"],
            "authorityId": child["authorityId"],
            "authorityIndex": receipt["authorityIndex"],
            "membershipManifest": row["membership"],
            "outputSchema": receipt["responseSchema"],
            "nativeSourceIndexSha256": sha(source_index),
            "caseIds": [r["caseId"] for r in membership["cases"]],
            "activationSha256": sha(activation_bytes),
            "activation": activation,
        }
    unregistered = {"schemaVersion": "oba-sensor-registration-v1", "ruleIds": []}
    registered = {"schemaVersion": "oba-sensor-registration-v1", "ruleIds": sorted(profiles)}
    registration_policy = dict(
        unregistered=unregistered,
        registered=registered,
        unregisteredSha256=sha(canonical(unregistered)),
        registeredSha256=sha(canonical(registered)),
        inactiveActivationSha256=sha((NATIVE / "_source/admission.json").read_bytes()),
        activeActivationSha256=sha(activation_bytes),
    )
    contracts = canonical(
        {
            "schemaVersion": "oba-sensor-profile-contracts-v1",
            "profiles": profiles,
            "registrationPolicy": registration_policy,
        }
    )
    (NATIVE / "_source/native-source-index.json").write_bytes(source_index)
    (NATIVE / "_source/profile-contracts.json").write_bytes(contracts)
    code = NATIVE / "admission.py"
    text = code.read_text()
    start = text.index("CONTRACTS_SHA = ")
    end = text.index("\n", start)
    code.write_text(text[:start] + 'CONTRACTS_SHA = "' + sha(contracts) + '"' + text[end:])
    out = PROPOSAL / "admission-proposal-registration-corrected1"
    out.mkdir(exist_ok=False)
    (out / "positive-activation.json").write_bytes(activation_bytes)
    (out / "registered.json").write_bytes(canonical(registered))
    (out / "unregistered.json").write_bytes(canonical(unregistered))
    (out / "profile-contracts.json").write_bytes(contracts)
    (out / "native-source-index.json").write_bytes(source_index)
    result = {
        "scope": "SOURCE_ONLY_NO_PUBLIC_OR_INSTALLED_CALLS",
        "contractsSha256": sha(contracts),
        "nativeSourceIndexSha256": sha(source_index),
        "nativeMembers": len(pins),
        "activationSha256": sha(activation_bytes),
        "defaultActivationRemainsEmpty": json.loads(
            (NATIVE / "_source/admission.json").read_bytes()
        )
        == {},
        "gateExcludedFromSelfPin": True,
        "gateSourceSha256": sha(code.read_bytes()),
        "allGlobalCapsNIM": True,
    }
    (out / "receipt.json").write_bytes(canonical(result))
    print(json.dumps(result))


if __name__ == "__main__":
    main()
