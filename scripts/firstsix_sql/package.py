"""Build isolated local wheel/sdist/source variants; no publication or admission."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tarfile
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "packages/sql/source_screening"
SLUGS = ("ahu-ducthi", "ahu-satdev", "ahu-simul", "cmd-1", "dmp-1", "vlv-1")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(command, cwd, env, output):
    with output.open("w") as stream:
        subprocess.run(command, cwd=cwd, env=env, stdout=stream, stderr=stream, check=True)


def prepare_data(out):
    data = out / "data"
    data.mkdir()
    pins, cases = {}, []

    def copy(relative):
        source = ROOT / relative
        target = data / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        pins[relative] = sha(source)

    for slug in SLUGS:
        for path in sorted((ROOT / "rules/openfdd" / slug / "vectors").glob("*/case.json")):
            case = json.loads(path.read_bytes())
            folder = path.parent.relative_to(ROOT)
            for name in ["case.json", "input.csv", "expected.json"]:
                copy((folder / name).as_posix())
            cases.append(
                dict(lane="public", ruleId="openfdd." + slug, caseId=case["id"], path=str(folder))
            )
    index = json.loads(
        (ROOT / "docs/evidence/source-screening-native-admission/fixture-custody.json").read_bytes()
    )
    for item in index["fixtures"]:
        for name in item["files"]:
            relative = item["path"] + "/" + name
            copy(relative)
            assert pins[relative] == item["files"][name]
        cases.append(
            dict(
                lane="private:" + item["category"],
                ruleId=item["ruleId"],
                caseId=item["caseId"],
                path=item["path"],
            )
        )
    admission = ROOT / "docs/evidence/openfdd-ahu-screening-admission"
    for path in (admission / "parameter-admission-controls").glob("*.json"):
        copy(path.relative_to(ROOT).as_posix())
    for relative in [
        "docs/evidence/openfdd-ahu-screening-admission/column-admission-controls.json",
        "docs/evidence/source-screening-rust-config-overlay/hand-controls-v2.jsonl",
    ]:
        copy(relative)
    (data / "index.json").write_text(json.dumps(dict(cases=cases, pins=pins), indent=2) + "\n")
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--dsn", required=True)
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    data = prepare_data(out)
    for name in ["consumer.py", "guards.py"]:
        shutil.copyfile(Path(__file__).with_name(name), out / name)
    receipt: dict[str, Any] = dict(
        sourceCommit=subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        dataIndexSha256=sha(data / "index.json"),
        variants=[],
    )
    for variant in ["positive", "nim", "bad"]:
        stage = out / variant
        package = stage / "source"
        shutil.copytree(
            SOURCE,
            package,
            ignore=shutil.ignore_patterns("__pycache__", "*.egg-info", "build", "dist"),
        )
        for slug in SLUGS:
            path = package / "catalog" / (slug + ".json")
            card = json.loads(path.read_bytes())
            if variant != "nim":
                definition = json.loads((package / "bindings" / (slug + ".json")).read_bytes())
                card["implementations"]["sql"].update(
                    status="implemented",
                    path="packages/sql/source_screening/upstream/"
                    + definition["source"]["template"],
                )
                if variant == "bad":
                    card["pipeline"]["sourceScreening"]["sourceRuleId"] = "FC1"
            path.write_text(json.dumps(card, indent=2) + "\n")
        # Exact source data outside catalog may never vary between physical variants.
        checked = []
        for original in sorted(SOURCE.rglob("*")):
            if (
                original.is_file()
                and "__pycache__" not in original.parts
                and "catalog" not in original.parts
            ):
                relative = original.relative_to(SOURCE)
                assert (package / relative).read_bytes() == original.read_bytes(), relative
                checked.append(str(relative))
        env = dict(os.environ, UV_PROJECT_ENVIRONMENT=str(stage / "build-env"))
        run(["uv", "build", "--out-dir", str(stage / "dist")], package, env, stage / "build.log")
        wheel = next((stage / "dist").glob("*.whl"))
        sdist = next((stage / "dist").glob("*.tar.gz"))
        with tarfile.open(sdist) as archive:
            archive.extractall(stage / "sdist", filter="data")
        extracted = next((stage / "sdist").iterdir())
        run(
            ["uv", "build", "--wheel", "--out-dir", str(stage / "sdist-wheel")],
            extracted,
            env,
            stage / "sdist-build.log",
        )
        for kind, artifact in [
            ("wheel", wheel),
            ("sdist", next((stage / "sdist-wheel").glob("*.whl"))),
        ]:
            venv = stage / (kind + "-env")
            run(
                ["uv", "venv", "--python", "3.13", str(venv)],
                out,
                env,
                stage / (kind + "-venv.log"),
            )
            python = str(venv / "bin/python")
            run(
                ["uv", "pip", "install", "--python", python, str(artifact)],
                out,
                env,
                stage / (kind + "-install.log"),
            )
            run(
                [
                    python,
                    "-I",
                    str(out / "guards.py"),
                    variant,
                    str(stage / (kind + "-guards.json")),
                ],
                out,
                env,
                stage / (kind + "-guards.log"),
            )
            if variant == "positive":
                run(
                    [
                        python,
                        "-I",
                        str(out / "consumer.py"),
                        str(data),
                        args.dsn,
                        str(stage / (kind + "-actual.json")),
                    ],
                    out,
                    env,
                    stage / (kind + "-consumer.log"),
                )
        # The extracted standalone source archive also runs in its own environment.
        venv = stage / "archive-env"
        run(["uv", "venv", "--python", "3.13", str(venv)], out, env, stage / "archive-venv.log")
        python = str(venv / "bin/python")
        run(
            ["uv", "pip", "install", "--python", python, "psycopg[binary]>=3.2"],
            out,
            env,
            stage / "archive-install.log",
        )
        home = stage / "archive-runtime"
        home.mkdir()
        shutil.copytree(
            extracted,
            home / "oba_ahu_screening_sql",
            ignore=shutil.ignore_patterns("__pycache__", "*.egg-info", "build", "dist"),
        )
        archive_env = dict(env, OBA_SCREENING_ARCHIVE_HOME=str(home))
        # -I removes caller path; the explicit isolated archive home supplies only this SQL target.
        launcher = "import runpy,sys;sys.path.insert(0,sys.argv.pop(1));runpy.run_path(sys.argv.pop(1),run_name='__main__')"
        run(
            [
                python,
                "-I",
                "-c",
                launcher,
                str(home),
                str(out / "guards.py"),
                variant,
                str(stage / "archive-guards.json"),
            ],
            out,
            archive_env,
            stage / "archive-guards.log",
        )
        if variant == "positive":
            run(
                [
                    python,
                    "-I",
                    "-c",
                    launcher,
                    str(home),
                    str(out / "consumer.py"),
                    str(data),
                    args.dsn,
                    str(stage / "archive-actual.json"),
                ],
                out,
                archive_env,
                stage / "archive-consumer.log",
            )
        receipt["variants"].append(
            dict(
                variant=variant,
                wheelSha256=sha(wheel),
                sdistSha256=sha(sdist),
                immutablePackageMembers=len(checked),
            )
        )
        (out / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
        print(variant, "local wheel/sdist/archive PASS", flush=True)


if __name__ == "__main__":
    main()
