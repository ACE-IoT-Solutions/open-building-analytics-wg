"""Package and execute an extracted real browser binding with unpublished local core."""

import json
from pathlib import Path
import shutil

from conformance.economizer import compare, decode_case
from conformance.schedule_runtime import compare as compare_schedule
from conformance.schedule_runtime import decode_case as decode_schedule
from scripts.release.common import ROOT, archive, extract, run, sha, write
from scripts.release.native import crate_sources


def binding(out: Path, core: Path) -> list[Path]:
    metadata = json.loads((out / "release.json").read_text())
    version = metadata["versions"]["rust"]["version"]
    workspace = out / "wasm-workspace"
    (workspace / "packages/rust").mkdir(parents=True)
    shutil.copytree(
        ROOT / "packages/rust/crates",
        workspace / "packages/rust/crates",
        ignore=shutil.ignore_patterns("target", "__pycache__"),
    )
    for name in ("Cargo.toml", "Cargo.lock"):
        shutil.copy2(ROOT / name, workspace / name)
    patch = f'patch.crates-io.oba-rules.path="{core}"'
    run(
        ["cargo", "package", "-p", "oba-wasm", "--no-verify", "--allow-dirty", "--config", patch],
        workspace,
        out / "logs",
        "wasm-package",
    )
    artifact = workspace / f"target/package/oba-wasm-{version}.crate"
    # Unpack both crates; the browser build never resolves a checkout core dependency.
    extracted = extract(artifact, out / "wasm-extracted")
    crate_sources(artifact, "oba-wasm")
    config = extracted / ".cargo/config.toml"
    config.parent.mkdir()
    config.write_text("[patch.crates-io]\noba-rules = { path = " + json.dumps(str(core)) + " }\n")
    web = out / "browser"
    run(["wasm-pack", "--version"], extracted, out / "logs", "wasm-pack-version")
    if (out / "logs/wasm-pack-version.log").read_text().strip() != "wasm-pack 0.15.1":
        raise ValueError("Release requires pinned wasm-pack0.15.1")
    run(
        [
            "env",
            "RUSTUP_TOOLCHAIN=1.85.0",
            "wasm-pack",
            "build",
            ".",
            "--target",
            "web",
            "--out-dir",
            str(web),
            "--",
            "--locked",
        ],
        extracted,
        out / "logs",
        "wasm-extracted-build",
    )
    for name in ("LICENSE", "NOTICE"):
        shutil.copy2(ROOT / "packages/rust/crates/oba-wasm" / name, web / name)
    cards = [json.loads(p.read_text()) for p in sorted((ROOT / "rules").glob("*/*/card.yaml"))]
    requests, expected = [], []
    for card in cards:
        if "economizerScreening" not in card["pipeline"]:
            continue
        if card["implementations"]["rust"]["status"] not in ("implemented", "verified"):
            continue
        folder = ROOT / "rules/openfdd" / card["id"].removeprefix("openfdd.") / "vectors"
        for case in sorted(folder.iterdir()):
            request = decode_case(case / "case.json", card["id"])
            requests.append(
                {
                    "id": card["id"],
                    "requestRaw": json.dumps(request, separators=(",", ":"), allow_nan=False),
                    "paramsRaw": json.dumps(
                        request["params"], separators=(",", ":"), allow_nan=False
                    ),
                }
            )
            expected.append(json.loads((case / "expected.json").read_text()))
    schedule_requests, schedule_expected = [], []
    for card in cards:
        if "scheduleRuntime" not in card["pipeline"] or card["implementations"]["rust"][
            "status"
        ] not in ("implemented", "verified"):
            continue
        folder = ROOT / "rules/openfdd" / card["id"].removeprefix("openfdd.") / "vectors"
        paths = sorted(folder.glob("*/request.json"))
        if not paths:
            raise ValueError("Native schedule card has no extracted-binding acceptance cases")
        for path in paths:
            case = decode_schedule(path, card["id"], root=ROOT)
            schedule_requests.append({"id": card["id"], "requestRaw": case["request"]})
            schedule_expected.append(case["expected"])
    write(
        out / "wasm-inputs.json",
        {"cards": cards, "requests": requests, "scheduleRequests": schedule_requests},
    )
    run(
        [
            "node",
            str(ROOT / "scripts/release/wasm_consumer.mjs"),
            str(web),
            str(out / "wasm-inputs.json"),
            str(out / "wasm-actual.json"),
        ],
        out,
        out / "logs",
        "wasm-browser-native",
    )
    consumer_result = json.loads((out / "wasm-actual.json").read_text())
    actuals = consumer_result["results"]
    if len(actuals) != len(expected) or not expected:
        raise ValueError("Incomplete extracted browser fixture output")
    for actual, oracle in zip(actuals, expected, strict=True):
        if differences := compare(actual, oracle):
            raise ValueError(differences)
    schedule_actual = consumer_result["scheduleResults"]
    if len(schedule_actual) != len(schedule_expected):
        raise ValueError("Incomplete extracted schedule binding output")
    for actual, oracle in zip(schedule_actual, schedule_expected, strict=True):
        if differences := compare_schedule(actual, oracle):
            raise ValueError(differences)
    bundle = out / f"oba-wasm-browser-{version}.tar.gz"
    archive(web, list(web.iterdir()), bundle, f"oba-wasm-browser-{version}")
    shutil.copy2(ROOT / "scripts/release/wasm_consumer.mjs", out / "evidence/wasm_consumer.mjs")
    write(
        out / "evidence/wasm.json",
        {
            "consumerSha256": sha(ROOT / "scripts/release/wasm_consumer.mjs"),
            "crateSha256": sha(artifact),
            "wasmSha256": sha(web / "oba_wasm_bg.wasm"),
            "catalogCardsChecked": len(cards),
            "independentCasesPassed": len(expected),
            "directAndRetainedRawResultsEqual": True,
            "freshParameterComparisons": consumer_result["freshParameterComparisons"],
            "typedPriorityComparisons": consumer_result["typedPriorityComparisons"],
            "scheduleRuntimeSourceCasesPassed": len(schedule_expected),
            "scheduleRuntimePreflightChecks": consumer_result["schedulePreflightChecks"],
            "coreSource": str(core),
            "scope": "Actual browser JS and WASM from extracted binding crate; no checkout kernels",
        },
    )
    return [artifact, bundle]
