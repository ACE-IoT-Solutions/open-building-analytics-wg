"""Unexecuted once-only child launcher; Source40 requires separate Root GO."""

from pathlib import Path
import importlib.util
import json
import os
import subprocess
import sys
import traceback

ROOT = Path(__file__).resolve().parent


def main():
    assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    spec = importlib.util.spec_from_file_location(
        "oba_source40_custody", ROOT / "observer_custody.py"
    )
    custody = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(custody)
    launch = json.loads((ROOT / "launch-before.json").read_bytes())
    for name, pin in launch["pins"].items():
        assert custody.sha(ROOT / name) == pin, name
    before = json.loads((ROOT / "input-snapshots.json").read_bytes())
    assert custody.observe_all() == before
    assert list(os.uname()) == launch["platform"]
    first = ROOT / "first"
    assert not first.exists() and not first.is_symlink()
    tmp = ROOT / "tmp"
    assert tmp.is_dir() and not tmp.is_symlink() and not list(tmp.iterdir())
    expected = [
        str(custody.PYTHON_ROOT / "bin/python3.13"),
        "-P",
        "-S",
        "-B",
        str(ROOT / "actor.py"),
        "--go",
        "ROOT_REVIEWED_SOURCE_JSON_COMPONENT40_ONLY",
    ]
    assert launch["argv"] == expected
    assert "PYTHONINTMAXSTRDIGITS" not in launch["environment"]
    assert "PYTHONPATH" not in launch["environment"] and "PYTHONHOME" not in launch["environment"]
    first.mkdir(exist_ok=False)
    code = None
    try:
        with (first / "stdout").open("xb") as stdout, (first / "stderr").open("xb") as stderr:
            child = subprocess.Popen(
                expected, cwd=ROOT, env=launch["environment"], stdout=stdout, stderr=stderr
            )
            (first / "process.json").write_text(
                json.dumps({"pid": child.pid, "argv": expected}, indent=2) + "\n"
            )
            print(
                json.dumps(
                    {
                        "pid": child.pid,
                        "output": str(first),
                        "scope": "new Source40 component context only",
                    }
                ),
                flush=True,
            )
            code = child.wait()
        (first / "exit.json").write_text(json.dumps({"exitCode": code}) + "\n")
    except BaseException:
        (first / "launcher-error.txt").write_text(traceback.format_exc())
        raise
    finally:
        current = custody.observe_all()
        post = {name: current[name] == snapshot for name, snapshot in before.items()}
        post["frozenObserverInputsUnchanged"] = all(
            custody.sha(ROOT / name) == pin for name, pin in launch["pins"].items()
        )
        (first / "post-custody.json").write_text(json.dumps(post, indent=2) + "\n")
        print(json.dumps({"exitCode": code, "post": post}), flush=True)
    assert all(post.values()), post
    raise SystemExit(code)


if __name__ == "__main__":
    main()
