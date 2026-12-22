"""Build and install the four committed production SQL distributions for CI."""

import argparse
import hashlib
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def verify(root: Path, env_file: Path, change_plan: Path | None = None) -> None:
    values: dict[str, str] = {}
    for line in env_file.read_text().splitlines():
        key, value = line.split("=", 1)
        if key in values:
            raise ValueError("Duplicate SQL artifact environment key")
        values[key] = value
    expected = {"OBA_" + name + "_SQL_PYTHON" for name in ("APAR", "VPACC", "AIRCX", "SOURCE")}
    expected |= {"OBA_SOURCE_SQL_PROJECTION", "OBA_SOURCE_SQL_PROJECTION_SHA256"}
    if set(values) != expected or not all(values.values()):
        raise ValueError("Require the complete six-key SQL artifact environment")
    environment = dict(os.environ)
    environment.update(values)
    command = [sys.executable, "scripts/check_sql_portability.py"]
    if change_plan is not None:
        command += ["--change-plan", str(change_plan)]
    subprocess.run(
        command,
        cwd=root,
        env=environment,
        check=True,
    )


def prepare(root: Path, out: Path, source: str) -> dict[str, str]:
    out.mkdir(parents=True, exist_ok=False)

    def run(*argv):
        subprocess.run([str(value) for value in argv], cwd=root, check=True)

    def module(name, *argv):
        run(sys.executable, "-m", "packages.sql.tools." + name, *argv)

    projection = out / "source-projection.json"
    module("source_projection", "--root", root, "--source", source, "--out", projection)
    projection_sha = hashlib.sha256(projection.read_bytes()).hexdigest()
    module(
        "prepare_apar_artifact",
        "--repo",
        root,
        "--ref",
        source,
        "--out",
        out / "apar",
        "--production",
    )
    for family in ("vpacc", "aircx"):
        module(
            "prepare_" + family + "_artifact",
            "--root",
            root,
            "--source",
            source,
            "--out",
            out / family,
            "--phase",
            "production",
        )
    module(
        "produce_source_artifact",
        "--root",
        root,
        "--source",
        source,
        "--projection",
        projection,
        "--projection-sha256",
        projection_sha,
        "--phase",
        "production",
        "--out",
        out / "source-batch",
    )
    wheels = out / "wheels"
    for project in (out / "apar", out / "vpacc", out / "aircx/source", out / "source-batch"):
        run("uv", "build", "--project", project, "--out-dir", wheels)
    built = sorted(wheels.glob("*.whl"))
    if len(built) != 4:
        raise ValueError("Require exactly four production SQL wheels")
    requirements = out / "requirements.txt"
    run(
        "uv",
        "export",
        "--locked",
        "--no-emit-workspace",
        "--no-hashes",
        "--format",
        "requirements-txt",
        "--output-file",
        requirements,
    )
    environment = out / "installed"
    run("uv", "venv", "--python", sys.executable, environment)
    python = environment / "bin/python"
    run("uv", "pip", "install", "--python", python, "-r", requirements, *built)
    values = {
        "OBA_" + family + "_SQL_PYTHON": str(python)
        for family in ("APAR", "VPACC", "AIRCX", "SOURCE")
    }
    values.update(
        OBA_SOURCE_SQL_PROJECTION=str(projection),
        OBA_SOURCE_SQL_PROJECTION_SHA256=projection_sha,
    )
    return values


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--source", default="HEAD")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--verify-env", type=Path)
    parser.add_argument("--env-out", type=Path)
    parser.add_argument("--change-plan", type=Path)
    args = parser.parse_args()
    if args.verify_env:
        verify(args.root.resolve(), args.verify_env, change_plan=args.change_plan)
        return
    values = prepare(args.root.resolve(), args.out.resolve(), args.source)
    text = "".join(f"{key}={value}\n" for key, value in values.items())
    if args.env_out:
        with args.env_out.open("a") as stream:
            stream.write(text)
    else:
        print(text, end="")


if __name__ == "__main__":
    main()
