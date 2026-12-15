"""Build read-only C6 teaching payloads; never evaluate completed windows."""

import json

from scripts.aircx_projection import fixture_records, readonly_vectors


def presentation(root, card_path):
    card = json.loads(card_path.read_text())
    condition = json.loads((root / "spec/aircx/conditions" / f"{card['id']}.json").read_text())
    annotations = json.loads((root / "spec/aircx/annotations.json").read_text())
    by_id = {row["caseId"]: row for row in annotations["cases"]}
    custody = {item["id"]: item for item in fixture_records(root, card["id"])}
    vectors = readonly_vectors(card_path)
    for item in vectors:
        identifier = item["case"]["id"]
        record = custody[identifier]
        if "inputCorrectionManifestSha256" in record:
            item["inputCorrection"] = {
                key: record[key] for key in ("originalCaseSha256", "inputCorrectionManifestSha256")
            }
        annotation = by_id.get(identifier)
        if annotation:
            item["editorialAnnotation"] = annotation
    return {
        "condition": condition,
        "policyId": card["pipeline"]["aircx"]["policyId"],
        "bindingSchema": "./schemas/aircx-binding.schema.json",
        "outputSchema": "./schemas/aircx-completed-output.schema.json",
        "parameterContract": "./spec/aircx/parameter-contract.json",
        "sourceScope": "PNNL completed-window screening interpreted by the named OBA policy; not commissioned controls or a code compliance determination.",
        "conversion": [
            "Absolute Fahrenheit = (canonical Celsius * 1.8) + 32, rounded after each primitive.",
            "Temperature differences: Kelvin * 1.8. Air pressure: Pa / 249.08891. HW pressure: Pa / 6894.757293168.",
            "Declared member order precedes chronological temporal aggregation. No member dropping, interpolation or implicit resampling.",
        ],
    }, vectors
