"""Publish typed JSON and original SVGs; no CSV manufacture, data coercion or evaluation."""

import json
from typing import Any
import xml.etree.ElementTree as ET
from conformance.zone_comfort import membership, RULES


def presentation(root, card_path, public) -> dict[str, Any]:
    card = json.loads(card_path.read_bytes())
    if card["id"] not in RULES:
        raise ValueError("Wrong zone presentation identity")
    manifest, _ = membership(root)
    examples = []
    for item in manifest["cases"]:
        if item["ruleId"] != card["id"]:
            continue
        links = []
        for kind in ("case", "request", "expected"):
            ref = item[kind]
            raw = (root / ref["path"]).read_bytes()
            destination = f"{card['id']}/native/{item['caseId']}/{kind}.json"
            if destination in public and public[destination] != raw:
                raise ValueError("Conflicting zone download")
            public[destination] = raw
            links.append(
                dict(name=kind + ".json", url="./vectors/" + destination, sha256=ref["sha256"])
            )
        examples.append(dict(id=item["caseId"], kind=item["kind"], files=links))
    figures = []
    for item in card["figures"]:
        descriptor = json.loads((card_path.parent / item["path"]).read_bytes())
        raw = (card_path.parent / descriptor["svg"]).read_bytes()
        document = ET.fromstring(raw)
        description = document.findtext("{http://www.w3.org/2000/svg}desc")
        if not description:
            raise ValueError("Original zone SVG needs an accessible description")
        destination = f"{card['id']}/figures/{item['kind']}.svg"
        public[destination] = raw
        figures.append(
            dict(
                kind=item["kind"],
                title=descriptor["title"],
                alt=description,
                url="./vectors/" + destination,
            )
        )
    contract = json.loads((root / "spec/zone-comfort/v1/parameter-contract.json").read_bytes())
    return dict(
        profileId=manifest["profileId"],
        availability=manifest["availability"],
        examples=examples,
        figures=figures,
        numericDomain="Finite binary64; no invented operational bounds.",
        configuration=contract,
        parameters=card["parameters"],
        readiness="Headers alone do not establish commissioned bindings, carrier/units, occupancy/calendar or optional weather context. Browser examples remain unavailable pending separately qualified Rust worker support.",
    )


def catalog_cases(root, card_path):
    manifest, _ = membership(root)
    card = json.loads(card_path.read_bytes())
    return [
        dict(
            id=c["caseId"],
            kind=c["kind"],
            title=c["caseId"],
            basis=dict(kind="hand-derived", source="oba-original"),
            inputFormat="zone-comfort-dataframe-recipe-v1",
            links={
                k: "../vectors/" + card["id"] + "/native/" + c["caseId"] + "/" + k + ".json"
                for k in ("case", "request", "expected")
            },
        )
        for c in manifest["cases"]
        if c["ruleId"] == card["id"]
    ]
