"""Verification only: compare actual standalone pod outputs to the independent Python API."""

from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "packages/python/src"))
from packages.axon.fantom.runtime import BUILD, verify_driver  # noqa: E402
from packages.axon.fantom.guard import verify_pod  # noqa: E402
from packages.axon.harness.run import RULES  # noqa: E402
from packages.axon.fantom.transport import jobs  # noqa: E402
from packages.axon.fantom.output_cache import verify_output_cache  # noqa: E402
from conformance.provenance import corpus_digest  # noqa: E402
import pandas as pd  # noqa: E402
from open_building_analytics import run  # noqa: E402
from open_building_analytics.core.csv_ingress import read_numeric_csv  # noqa: E402


def main():
    verify_driver(__file__, "parity.py")
    before = verify_pod()
    corpus_before = corpus_digest(ROOT, "axon")
    _, expected_cases = jobs(ROOT)
    outputs = verify_output_cache(
        json.loads((BUILD / "canonical-outputs.json").read_text()),
        set(expected_cases),
        before["podSha256"],
        corpus_before,
    )
    results = []
    for record in outputs:
        rule_id, case_id = record["id"].split("/", 1)
        directory = ROOT / "rules" / RULES[rule_id][0] / "vectors" / case_id
        case = json.loads((directory / "case.json").read_text())
        frame = read_numeric_csv(directory / "input.csv")
        frame["timestamp_utc"] = pd.to_datetime(frame["timestamp_utc"], utc=True)
        expected = run(rule_id, frame.set_index("timestamp_utc"), case.get("params", {})).as_dict()
        fields = ["raw", "confirmed", "summary", "diagnostics", "timeline"]
        differences = [field for field in fields if record["output"][field] != expected[field]]
        results.append({"id": record["id"], "pass": not differences, "differences": differences})
    if verify_pod() != before or corpus_digest(ROOT, "axon") != corpus_before:
        raise ValueError("Pod/source identity changed during independent comparison")
    (BUILD / "python-parity.json").write_text(json.dumps({"results": results}, indent=2) + "\n")
    passed = sum(item["pass"] for item in results)
    print(f"Exact standalone-pod/Python full-output parity: {passed}/{len(results)}")
    if not results or passed != len(results):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
