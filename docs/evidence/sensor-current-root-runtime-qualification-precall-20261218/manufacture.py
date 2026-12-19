"""UNEXECUTED isolated source copy, offline build/install; no SDK evaluation."""

import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import shutil
import subprocess
import sys
import tarfile
import zipfile


HERE = Path(__file__).resolve().parent


def load(path):
    return json.loads(path.read_bytes())


def pin(path):
    raw = path.read_bytes()
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def exact(path, expected):
    assert path.is_file() and not path.is_symlink(), str(path)
    assert pin(path) == {key: expected[key] for key in ("bytes", "sha256")}, str(path)


def run(target, label, argv, env, cwd):
    (target / (label + "-command.json")).write_text(
        json.dumps({"argv": argv, "environment": env, "cwd": str(cwd)}, indent=2) + "\n"
    )
    with (
        (target / (label + ".stdout")).open("xb") as stdout,
        (target / (label + ".stderr")).open("xb") as stderr,
    ):
        result = subprocess.run(argv, env=env, cwd=cwd, stdout=stdout, stderr=stderr)
    (target / (label + "-exit.json")).write_text(json.dumps({"exit": result.returncode}) + "\n")
    if result.returncode:
        raise SystemExit(result.returncode)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--go", required=True)
    args = parser.parse_args()
    assert args.go == "ROOT_REVIEWED_CURRENT_ROOT_BUILD_INSTALL_ONLY"
    plan = load(HERE / "_generated/plan.json")
    for filename, expected in plan["inputs"].items():
        exact(Path(filename), expected)
    target = Path(plan["target"])
    assert not target.exists()
    target.mkdir()
    (target / "plan-used.json").write_bytes((HERE / "_generated/plan.json").read_bytes())
    context = target / "context"
    context.mkdir()
    sys.path.insert(0, str(HERE))
    from inventory import Git

    git = Git()
    assert git.head == plan["rootHead"]
    manifest = load(HERE / "_generated/source-files.json")
    for name, expected in manifest.items():
        resolved, raw = git.read(name)
        assert resolved == expected["resolvedGitPath"]
        assert (
            len(raw) == expected["bytes"] and hashlib.sha256(raw).hexdigest() == expected["sha256"]
        )
        path = context / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
        path.chmod(expected["mode"])
    git.close()
    for name, row in load(Path(plan["runtimeFiles"])).items():
        if row["distribution"] not in plan["native15"]:
            continue
        exact(Path(row["origin"]), row)
        path = target / "dependencies" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(row["origin"], path)
        path.chmod(row["mode"])
    for name, row in load(Path(plan["toolsManifest"])).items():
        source = Path(plan["tools"]) / name
        exact(source, row)
        assert source.stat().st_mode & 0o777 == row["mode"], str(source)
        path = target / "tools" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, path)
        path.chmod(row["mode"])
    for name, row in load(Path(plan["dataManifest"])).items():
        source = Path(plan["data"]) / name
        exact(source, row)
        path = target / "owned-tzif" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, path)
        path.chmod(0o444)
    env = plan["environment"]
    (target / "tmp").mkdir()
    uv = plan["uv"]
    python = plan["python"]
    run(
        target,
        "install-source4",
        [
            uv,
            "pip",
            "install",
            "--offline",
            "--no-index",
            "--no-deps",
            "--python",
            python,
            "--target",
            str(target / "dependencies"),
            *[row["path"] for row in plan["wheels"]],
        ],
        env,
        context,
    )
    backend = str(HERE / "backend.py")
    run(
        target,
        "build-source",
        [
            python,
            "-P",
            "-S",
            "-B",
            backend,
            "--tools",
            str(target / "tools"),
            "--package",
            str(context / "packages/python"),
            "--out",
            str(target / "build-source"),
            "--kind",
            "both",
        ],
        env,
        context,
    )
    source = next((target / "build-source").glob("*.tar.gz"))
    extracted = target / "sdist"
    extracted.mkdir()
    seen = set()
    with tarfile.open(source) as archive:
        for member in archive:
            name = PurePosixPath(member.name)
            assert not name.is_absolute() and ".." not in name.parts and member.name not in seen
            seen.add(member.name)
            destination = extracted / member.name
            if member.isdir():
                destination.mkdir(parents=True, exist_ok=True)
                continue
            assert member.isfile()
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(archive.extractfile(member).read())
            destination.chmod(member.mode)
    package = next(extracted.iterdir())
    run(
        target,
        "build-sdist",
        [
            python,
            "-P",
            "-S",
            "-B",
            backend,
            "--tools",
            str(target / "tools"),
            "--package",
            str(package),
            "--out",
            str(target / "build-sdist"),
            "--kind",
            "wheel",
        ],
        env,
        context,
    )
    wheels = [next((target / name).glob("*.whl")) for name in ["build-source", "build-sdist"]]
    payloads = []
    for label, wheel in zip(["wheel", "sdist"], wheels, strict=True):
        site = context / ".installed" / label
        run(
            target,
            "install-" + label,
            [
                uv,
                "pip",
                "install",
                "--offline",
                "--no-index",
                "--no-deps",
                "--python",
                python,
                "--target",
                str(site),
                str(wheel),
            ],
            env,
            context,
        )
        payload = {}
        with zipfile.ZipFile(wheel) as archive:
            for member in archive.infolist():
                name = PurePosixPath(member.filename)
                assert not name.is_absolute() and ".." not in name.parts
                if (
                    member.filename.startswith(
                        ("open_building_analytics/", "open_building_analytics_wg/")
                    )
                    and not member.is_dir()
                ):
                    raw = archive.read(member)
                    expected = {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
                    exact(site / member.filename, expected)
                    payload[member.filename] = expected
        actual_members = {
            str(path.relative_to(site))
            for package_name in ["open_building_analytics", "open_building_analytics_wg"]
            for path in (site / package_name).rglob("*")
            if path.is_file()
        }
        assert actual_members == set(payload)
        payloads.append(payload)
        (target / (label + "-payload.json")).write_text(json.dumps(payload, indent=2) + "\n")
    assert payloads[0] == payloads[1]
    for name, expected in manifest.items():
        exact(context / name, expected)
    for filename, expected in plan["inputs"].items():
        exact(Path(filename), expected)
    from custody import collect

    baseline = collect(target)
    (target / "physical-baseline.json").write_text(json.dumps(baseline, indent=2) + "\n")
    assert not any(row["errors"] for row in baseline.values())
    (target / "manufacture-complete.json").write_text(
        json.dumps(
            {
                "rootHead": plan["rootHead"],
                "sourceFiles": len(manifest),
                "packageMembers": len(payloads[0]),
                "wheelAndSdistPayloadsEqual": True,
                "noneditableSitesInsideFrozenContext": True,
                "sdkEvaluation": False,
                "runtimeScientificImports": False,
                "canonicalOrDependencyAdoption": False,
            },
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    main()
