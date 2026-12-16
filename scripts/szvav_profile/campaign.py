"""Freeze and exclusively launch FIRST f8add630. No build, tuning or automatic retry."""

import argparse
from datetime import UTC, datetime
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import urllib.request

ROOT = Path(__file__).resolve().parents[2]
POSITIVE = Path("/tmp/oba-szvav-browser-native-proof-20261216/positive")
WASM = "f8addf350c6b68aaad719297b7e96cc5a0c1db6c9738757b2dd8ab99a46ef3ce"


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def inventory(cohorts):
    paths = (
        subprocess.check_output(
            ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"], cwd=ROOT
        )
        .decode()
        .split("\0")
    )
    result = []
    for label, base, members in [
        ("source", ROOT, [ROOT / p for p in paths if p]),
        (
            "shipping",
            POSITIVE,
            list((POSITIVE / "pkg").rglob("*")) + list((POSITIVE / "dist").rglob("*")),
        ),
        ("cohorts", cohorts, list(cohorts.rglob("*"))),
    ]:
        for path in sorted(set(members)):
            if path.is_file() and not path.is_symlink():
                result.append(
                    dict(
                        path=label + "/" + path.relative_to(base).as_posix(),
                        bytes=path.stat().st_size,
                        sha256=digest(path),
                    )
                )
    return result


def http_receipt(base):
    records = []
    dist = POSITIVE / "dist"
    members = [
        dist / "index.html",
        *dist.glob("assets/unitarySZVAV.worker-*.js"),
        *dist.glob("assets/*.wasm"),
    ]
    assert any("unitarySZVAV.worker" in str(p) for p in members)
    assert any(digest(p) == WASM for p in members)
    for path in members:
        url = base.rstrip("/") + "/" + path.relative_to(dist).as_posix()
        body = urllib.request.urlopen(url).read()
        assert hashlib.sha256(body).hexdigest() == digest(path), url
        records.append(dict(url=url, bytes=len(body), sha256=digest(path)))
    return records


def command(args):
    return subprocess.check_output(args, text=True).strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["freeze", "run", "post"])
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--cohorts", type=Path, required=True)
    parser.add_argument("--base-url", default="http://127.0.0.1:4330")
    parser.add_argument("--go")
    args = parser.parse_args()
    out, cohorts = args.out.resolve(), args.cohorts.resolve()
    if args.action in {"freeze", "run"} and shutil.disk_usage(out.parent).free < 3 * 1024**3:
        raise RuntimeError("Stage paused below 3 GiB; no timing below 2 GiB")
    if args.action == "freeze":
        out.mkdir(exist_ok=False)
        assert digest(POSITIVE / "pkg/oba_wasm_bg.wasm") == WASM
        receipt = dict(
            utc=datetime.now(UTC).isoformat(),
            wasmSha256=WASM,
            sourceHead=command(["git", "-C", str(ROOT), "rev-parse", "HEAD"]),
            dirty=command(["git", "-C", str(ROOT), "status", "--short"]),
            HTTP=http_receipt(args.base_url),
            inventory=inventory(cohorts),
            hardware=dict(
                platform=platform.platform(),
                cpu=command(["sysctl", "-n", "machdep.cpu.brand_string"]),
                memory=command(["sysctl", "-n", "hw.memsize"]),
            ),
            runtimes=dict(
                node=command(["node", "--version"]),
                playwright=command([str(ROOT / "web/node_modules/.bin/playwright"), "--version"]),
            ),
            hostProcesses=command(["ps", "-axo", "pid,ppid,%cpu,%mem,comm"]),
            cohortIndexSha256=digest(cohorts / "index.json"),
        )
        (out / "before.json").write_text(json.dumps(receipt, indent=2) + "\n")
        return
    before = json.loads((out / "before.json").read_bytes())
    if args.action == "post":
        after = inventory(cohorts)
        expected = {r["path"]: r for r in before["inventory"]}
        actual = {r["path"]: r for r in after}
        changed = [
            name
            for name in expected.keys() | actual.keys()
            if expected.get(name) != actual.get(name)
        ]
        (out / "after.json").write_text(
            json.dumps(
                dict(changed=changed, filesChecked=len(after), HTTP=http_receipt(args.base_url)),
                indent=2,
            )
            + "\n"
        )
        assert not changed, changed
        return
    assert args.go == "FIRST_F8ADD630", "Separate explicit Root quiet GO required"
    assert inventory(cohorts) == before["inventory"], "Frozen source/request/artifact drift"
    assert http_receipt(args.base_url) == before["HTTP"]
    campaign = out / "first-campaign"
    campaign.mkdir(exist_ok=False)
    invocation = [
        str(ROOT / "web/node_modules/.bin/playwright"),
        "test",
        "-c",
        "playwright.unitary-szvav-first-profile.config.ts",
    ]
    (campaign / "CAMPAIGN_STARTED.json").write_text(
        json.dumps(
            dict(
                utc=datetime.now(UTC).isoformat(),
                command=invocation,
                beforeSha256=digest(out / "before.json"),
                warmups=0,
                workerSamples=25,
                uiSamples=20,
                rules=14,
                total=630,
                unchangedLimits=[5, 16.7],
            ),
            indent=2,
        )
        + "\n"
    )
    env = os.environ.copy()
    env.update(
        SZVAV_PROFILE_GO=args.go,
        SZVAV_PROFILE_OUT=str(campaign),
        SZVAV_PROFILE_FREEZE=str(out / "before.json"),
        SZVAV_PROFILE_INPUTS=str(cohorts),
        SZVAV_BASE_URL=args.base_url,
    )
    with (out / "first-campaign.log").open("w") as stream:
        completed = subprocess.run(
            invocation, cwd=ROOT / "web", env=env, stdout=stream, stderr=stream, check=False
        )
    (out / "first-exit.json").write_text(json.dumps(dict(exitCode=completed.returncode)) + "\n")
    raise SystemExit(completed.returncode)


if __name__ == "__main__":
    main()
