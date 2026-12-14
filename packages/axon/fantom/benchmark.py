"""Reproduce bounded native-Axon stage profiles; no Fantom numerical kernel is selected."""

from pathlib import Path
import argparse
from datetime import datetime, timedelta, timezone
import json
import shutil
import sys
import time

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from packages.axon.fantom.runtime import PACKAGE, BUILD, run, verify_driver  # noqa: E402
from packages.axon.fantom.metadata import digest  # noqa: E402
from packages.axon.harness.library_guard import verify_library  # noqa: E402

CASES = {
    "legacy-mean-300": ("mean", 300, True),
    "independent-mean-300": ("mean", 300, False),
    "independent-mean-3600": ("mean", 3600, False),
    "confirmation-1800": ("confirmation", 1800, False),
}


def main():
    verify_driver(__file__, "benchmark.py")
    parser = argparse.ArgumentParser()
    parser.add_argument("--case", choices=["all", *CASES], default="all")
    parser.add_argument("--smoke", action="store_true", help="1000 intervals; not annual evidence")
    args = parser.parse_args()
    count = 1000 if args.smoke else 525600
    work = BUILD / "benchmark"
    work.mkdir(parents=True, exist_ok=True)
    (work / "fan.props").write_text("")
    (work / "lib/xeto").mkdir(parents=True, exist_ok=True)
    shutil.copy2(PACKAGE / "lib/xeto/aceiot.oba.xetolib", work / "lib/xeto/aceiot.oba.xetolib")
    for source in (PACKAGE / "fantom/benchmarks").iterdir():
        shutil.copy2(source, work / source.name)
    reports = []
    for name, (kind, width, legacy) in CASES.items():
        if args.case not in {"all", name}:
            continue
        before = verify_library(PACKAGE, ROOT)
        started = time.perf_counter()
        process = run(
            work,
            [
                "/work/StageBenchmark.fan",
                f"/work/{kind}.axon",
                str(count),
                str(width),
                str(legacy).lower(),
            ],
            "benchmark",
        )
        wall = time.perf_counter() - started
        if verify_library(PACKAGE, ROOT) != before:
            raise ValueError("Library/runtime changed during benchmark")
        result = json.loads(process.stdout.split("OBA_AX3_BEGIN\n")[1].split("\nOBA_AX3_END")[0])
        # Closed-form hand checks for this fixed one-minute profile, not generated rule oracles.
        expected_known = count + 1 - width // 60
        if result["known"] != expected_known or result["last"] != (
            True if kind == "confirmation" else 2
        ):
            raise ValueError("Benchmark endpoint/count differs from hand profile")
        if result["retained"] != (0 if kind == "confirmation" else width // 60 + 1):
            raise ValueError("Benchmark retained bank differs from expected bound")
        result.update(
            case=name,
            wallSeconds=wall,
            imageId=before["imageId"],
            librarySha256=digest(PACKAGE / "lib/xeto/aceiot.oba.xetolib"),
            sourceBeforeAfterVerified=True,
            cpuLimit=1,
            memoryLimitMiB=768,
            elapsedScope="Axon row construction, bounded pruning, stage calls and endpoint aggregation; excludes JVM/bootstrap, expression parsing and serialization",
        )
        reports.append(result)
        print(json.dumps(result), flush=True)
    origin = datetime(2026, 1, 1, tzinfo=timezone.utc)
    receipt = {
        "calendar": "Non-leap2026, UTC, endpoint included",
        "origin": origin.isoformat(),
        "end": (origin + timedelta(seconds=count * 60)).isoformat(),
        "annualEvidence": not args.smoke,
        "results": reports,
    }
    path = BUILD / ("benchmark-smoke.json" if args.smoke else "benchmark-year.json")
    path.write_text(json.dumps(receipt, indent=2) + "\n")


if __name__ == "__main__":
    main()
