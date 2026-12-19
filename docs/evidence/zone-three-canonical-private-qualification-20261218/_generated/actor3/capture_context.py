"""Read-only stdlib context observer; no scientific imports or execution."""

import sys
from pathlib import Path
from capture import document
from process_context import context


def main():
    base = Path(__file__).parent
    actual = context()
    document(base / "PROCESS-CONTEXT.json", actual)
    document(
        base / "CONTEXT-CAPTURE-OBSERVATION.json",
        dict(
            executable=sys.executable,
            resolvedExecutable=str(Path(sys.executable).resolve()),
            version=sys.version,
            flags=repr(sys.flags),
            argv=sys.argv,
            cwd=actual["cwd"],
            environmentKeys=list(actual["environment"]),
            requiredEnvironmentPresence={
                k: k in actual["environment"] for k in ("LANG", "LC_ALL", "LC_CTYPE", "PATH")
            },
            scienceImports=[
                n
                for n in sys.modules
                if n.split(".")[0]
                in ("pandas", "numpy", "canonical_zone3", "pandas_zone3_full", "open_fdd")
            ],
        ),
    )
