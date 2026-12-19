"""UNEXECUTED launcher. Root must authorize the exact manifest/command first."""

import json
import os
import subprocess
import sys
import traceback
from pathlib import Path
from capture import document
from inventory import inventory
from process_context import context

BASE = Path(__file__).parent


def collect(roots):
    files, errors = {}, []
    for root in roots:
        try:
            files.update(inventory([root], errors=errors))
        except BaseException:
            errors.append({"root": root, "traceback": traceback.format_exc()})
    return {"files": files, "errors": errors}


def main():
    out = Path(sys.argv[1])
    out.mkdir(exist_ok=False)  # An unavailable/existing output directory reports to caller stderr.
    config = None
    status = "SETUP_FAILURE"
    before = after = None
    try:
        config = json.loads((BASE / "ROOTS.json").read_text())
        command_recipe = json.loads((BASE / "COMMAND.json").read_text())
        assert str(out) == command_recipe["outputDirectory"]
        actual_context = context()
        document(out / "process-context.json", actual_context)
        assert actual_context == json.loads((BASE / "PROCESS-CONTEXT.json").read_text())
        before = collect(config["custodyRoots"])
        document(out / "custody-before.json", before)
        assert not before["errors"], "precall custody errors"
        assert before["files"] == json.loads((BASE / "PRECALL-INVENTORY.json").read_text())
        command = [
            config["interpreter"],
            "-I",
            "-B",
            "-c",
            "import sys; sys.path[:0]="
            + repr(config["importPaths"])
            + "; from worker import main; main()",
            str(out),
        ]
        assert command == command_recipe["childArgv"]
        document(out / "command.json", command)
        with (
            (out / "worker.stdout").open("xb") as stdout,
            (out / "worker.stderr").open("xb") as stderr,
        ):
            process = subprocess.run(
                command,
                stdout=stdout,
                stderr=stderr,
                check=False,
                env=dict(os.environ),
            )
            for stream in (stdout, stderr):
                stream.flush()
                os.fsync(stream.fileno())
        status = process.returncode
    except BaseException:
        document(out / "outer-error.json", {"traceback": traceback.format_exc()})
        raise
    finally:
        try:
            after = collect(config["custodyRoots"] if config else [BASE / "ROOTS.json"])
            document(out / "custody-after.json", after)
        finally:
            document(
                out / "outer-status.json", {"status": status, "configured": config is not None}
            )
    assert not after["errors"], "postcall custody errors"
    assert before["files"] == after["files"], "custody changed"
    assert status == 0, status


if __name__ == "__main__":
    main()
