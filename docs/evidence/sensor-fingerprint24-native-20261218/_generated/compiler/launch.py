"""Reviewed once-only compiler launcher. Never runs or lists native tests."""

import argparse
from importlib import util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import traceback


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--packet", type=Path, required=True)
    args = parser.parse_args()
    assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    common = Path(__file__).resolve().parent
    packet = args.packet.resolve()
    assert packet.parent == common and packet.name in ("lib-check", "test-no-run")
    freeze = json.loads((packet / "launch-before.json").read_bytes())
    assert freeze["phase"] == packet.name
    import os

    assert list(os.uname()) == freeze["platform"]
    spec = util.spec_from_file_location("oba_fingerprint24_custody", common / "custody.py")
    custody = util.module_from_spec(spec)
    spec.loader.exec_module(custody)
    for name, pin in freeze["pins"].items():
        assert custody.sha(common / name) == pin, name
    for path in freeze["newOutputPaths"]:
        path = Path(path)
        assert not path.exists() and not path.is_symlink(), str(path)
    tmp = Path(freeze["environment"]["TMPDIR"])
    assert tmp.parent == packet and tmp.is_dir() and not tmp.is_symlink()
    assert not list(tmp.iterdir()), "Owned TMPDIR must remain empty before Cargo"
    snapshots = {
        "sourceUnchanged": ("source-inputs.json", custody.source),
        "dependenciesUnchanged": ("dependency-inputs.json", custody.dependencies),
        "runtimeUnchanged": (
            "runtime-inputs.json",
            lambda: custody.runtime_inventory(freeze["runtimeDescription"]),
        ),
        "protectedUntrackedUnchanged": ("protected-inputs.json", custody.protected),
        "independentInputsUnchanged": ("independent-inputs.json", custody.independent_inputs),
        "historicalArtifactsUnchanged": ("historical-artifacts.json", custody.historical_artifacts),
    }
    before = {key: json.loads((packet / name).read_bytes()) for key, (name, _) in snapshots.items()}
    assert all(fn() == before[key] for key, (_, fn) in snapshots.items())
    assert custody.TARGET.is_dir() and shutil.disk_usage(custody.ROOT).free >= 3 * 1024**3
    expected = [
        "/opt/homebrew/opt/rustup/bin/cargo",
        "+1.85.0",
        "check" if packet.name == "lib-check" else "test",
        "--locked",
        "--offline",
        "-p",
        "oba-rules",
        "--lib",
        "--features",
        "sensor-sweeps-private",
        "--message-format=json",
    ]
    if packet.name == "test-no-run":
        expected.append("--no-run")
        prior = common / "lib-check/first"
        assert json.loads((prior / "exit.json").read_bytes())["exitCode"] == 0
        assert all(json.loads((prior / "post-custody.json").read_bytes()).values())
        messages = [
            json.loads(line) for line in (prior / "stdout").read_text().splitlines() if line.strip()
        ]
        assert any(
            m.get("reason") == "build-finished" and m.get("success") is True for m in messages
        )
        assert not any(
            m.get("reason") == "compiler-message" and m.get("message", {}).get("level") == "error"
            for m in messages
        )
    assert freeze["argv"] == expected
    first = packet / "first"
    first.mkdir(exist_ok=False)
    code = None
    try:
        with (first / "stdout").open("xb") as stdout, (first / "stderr").open("xb") as stderr:
            process = subprocess.Popen(
                expected, cwd=custody.ROOT, env=freeze["environment"], stdout=stdout, stderr=stderr
            )
            (first / "process.json").write_text(
                json.dumps({"pid": process.pid, "argv": expected}, indent=2) + "\n"
            )
            print(
                json.dumps({"pid": process.pid, "phase": packet.name, "output": str(first)}),
                flush=True,
            )
            code = process.wait()
        (first / "exit.json").write_text(json.dumps({"exitCode": code}) + "\n")
    except Exception:
        (first / "launcher-error.txt").write_text(traceback.format_exc())
        raise
    finally:
        post = {key: fn() == before[key] for key, (_, fn) in snapshots.items()}
        post["frozenInputsUnchanged"] = all(
            custody.sha(common / name) == pin for name, pin in freeze["pins"].items()
        )
        (first / "post-custody.json").write_text(json.dumps(post, indent=2) + "\n")
        print(json.dumps({"phase": packet.name, "exitCode": code, "post": post}), flush=True)
    assert all(post.values()), post
    raise SystemExit(code)


if __name__ == "__main__":
    main()
