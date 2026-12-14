"""Capture candidate observations for independent cross-language review, never golden data."""

import hashlib
import json
from pathlib import Path
import sys

from open_building_analytics.apar import evaluate
from .test_apar_candidate_vectors import CASES, load_case


def capture(destination):
    rows = []
    for path in CASES:
        card, case, frame, expected = load_case(path)
        result = evaluate(card, frame, case["params"], apar_binding=case["aparBinding"])
        assert all(result[name] == expected[name] for name in ("raw", "confirmed", "summary"))
        rows.append(
            {
                "ruleId": card["id"],
                "caseId": case["id"],
                "output": result,
                "expectedSha256": hashlib.sha256(
                    path.with_name("expected.json").read_bytes()
                ).hexdigest(),
            }
        )
    payload = {
        "policyId": "oba-apar-table-v1",
        "candidateOnly": True,
        "scope": "351 frozen raw/confirmed/summary comparisons; remaining captured fields are observations, not independent golden expectations",
        "results": rows,
    }
    destination.write_text(json.dumps(payload, separators=(",", ":"), allow_nan=False) + "\n")
    print(
        f"{len(rows)} candidate outputs captured: {hashlib.sha256(destination.read_bytes()).hexdigest()}"
    )


if __name__ == "__main__":
    capture(Path(sys.argv[1]))
