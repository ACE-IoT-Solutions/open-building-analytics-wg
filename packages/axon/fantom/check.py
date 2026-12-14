"""Execute the actual installed pod, then compare independent golden output."""

from pathlib import Path
import json
import shutil
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from packages.axon.fantom.runtime import BUILD, run, verify_driver  # noqa: E402
from packages.axon.fantom.guard import ARTIFACT, verify_pod  # noqa: E402
from packages.axon.fantom.metadata import digest  # noqa: E402
from packages.axon.fantom.transport import jobs  # noqa: E402
from packages.axon.harness.run import canonical, compare  # noqa: E402
from packages.axon.harness.metadata import diagnostics  # noqa: E402
from conformance.provenance import corpus_digest  # noqa: E402


def install(directory: Path):
    record = verify_pod()
    if directory.exists():
        shutil.rmtree(directory)
    (directory / "lib/fan").mkdir(parents=True)
    (directory / "fan.props").write_text("")
    target = directory / "lib/fan/aceiotOba.pod"
    shutil.copy2(ARTIFACT, target)
    if digest(target) != record["podSha256"]:
        raise ValueError("Installed pod copy differs")
    return record, target


def main():
    verify_driver(__file__, "check.py")
    corpus_before = corpus_digest(ROOT, "axon")
    directory = BUILD / "standalone"
    witness, installed = install(directory)
    contracts = run(directory, ["aceiotOba::ObaPodTest"], "contracts", launcher="fant")
    if "All tests passed" not in contracts.stdout:
        raise ValueError("Pinned Fantom test runner did not confirm contracts")
    requests, expected = jobs(ROOT)
    (directory / "jobs.json").write_text(json.dumps(requests))
    process = run(directory, ["aceiotOba", "--batch", "/work/jobs.json"], "standalone")
    if (
        digest(installed) != witness["podSha256"]
        or verify_pod() != witness
        or digest(directory / "lib/xeto/aceiot.oba.xetolib") != witness["librarySha256"]
    ):
        raise ValueError("Executed pod or source changed during validation")
    actuals = json.loads(process.stdout.split("OBA_POD_BEGIN\n")[1].split("\nOBA_POD_END")[0])
    if len(actuals) != len(expected) or {r["id"] for r in actuals} != set(expected):
        raise ValueError("Incomplete or duplicate pod case results")
    if len({r["id"] for r in actuals}) != len(actuals):
        raise ValueError("Duplicate emitted pod case IDs")
    results, canonical_outputs = [], []
    for record in actuals:
        card, case, oracle = expected[record["id"]]
        record["diagnosticNames"] = diagnostics(card)
        actual = canonical(record)
        differences = compare(actual, oracle, case["tolerance"]["absoluteSeconds"])
        results.append({"id": record["id"], "pass": not differences, "differences": differences})
        canonical_outputs.append({"id": record["id"], "output": actual})
    receipt = {
        "results": results,
        "podSha256": witness["podSha256"],
        "sourceBeforeAfterVerified": True,
        "sourceMountedInRuntime": False,
    }
    if corpus_digest(ROOT, "axon") != corpus_before:
        raise ValueError("Corpus changed during pod execution")
    cached = {
        "podSha256": witness["podSha256"],
        "corpusDigest": corpus_before,
        "results": canonical_outputs,
    }
    (BUILD / "canonical-outputs.json").write_text(json.dumps(cached) + "\n")
    (BUILD / "results.json").write_text(json.dumps(receipt, indent=2) + "\n")
    passed = sum(r["pass"] for r in results)
    print(f"Standalone typed Fantom pod: {passed}/{len(results)} literal cases")
    if not results or passed != len(results):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
