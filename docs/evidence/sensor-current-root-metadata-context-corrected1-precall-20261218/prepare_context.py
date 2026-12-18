"""HELD literal context copy plus declared Git witnesses; no build/install/import."""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import sys

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "sensor-current-root-runtime-qualification-precall-20261218"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--go", required=True)
    args = parser.parse_args()
    assert args.go == "ROOT_REVIEWED_CORRECTED_CONTEXT_PREPARATION_ONLY"
    plan = json.loads((HERE / "_generated/plan.json").read_bytes())
    target, runtime = Path(plan["target"]), Path(plan["runtimeRoot"])
    assert not target.exists()
    target.mkdir()
    context = target / "context"
    sys.path.insert(0, str(OLD))
    from custody import collect, tree
    from inventory import Git

    baseline = json.loads((runtime / "physical-baseline.json").read_bytes())
    assert collect(runtime) == baseline
    for name, row in baseline["context"]["entries"].items():
        source = runtime / "context" / name
        raw = source.read_bytes()
        assert not source.is_symlink() and hashlib.sha256(raw).hexdigest() == row["sha256"]
        assert source.stat().st_mode & 0o777 == row["mode"]
        path = context / name
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, path)
        path.chmod(row["mode"])
    expected = dict(baseline["context"]["entries"])
    git = Git()
    assert git.head == plan["rootHead"]
    for name, row in json.loads((HERE / "_generated/additions.json").read_bytes()).items():
        resolved, raw = git.read(name)
        assert resolved == row["resolvedGitPath"]
        assert len(raw) == row["bytes"] and hashlib.sha256(raw).hexdigest() == row["sha256"]
        assert name not in expected
        path = context / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
        path.chmod(row["mode"])
        expected[name] = {key: row[key] for key in ["bytes", "sha256", "mode"]}
    git.close()
    actual = tree(context)
    (target / "context-after.json").write_text(json.dumps(actual, indent=2) + "\n")
    assert not actual["errors"] and actual["entries"] == expected
    assert collect(runtime) == baseline
    (target / "context-complete.json").write_text(
        json.dumps(
            {
                "contextFiles": len(expected),
                "addedWitnesses": 17,
                "originalInstalledFilesCopiedLiterally": True,
                "originalInstallAttribution": str(runtime),
                "buildInstallImportEvaluationCalls": 0,
            },
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    main()
