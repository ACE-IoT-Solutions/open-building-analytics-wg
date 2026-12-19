"""UNEXECUTED. Observe options/origins unconditionally, including import/setup failures."""

import json
import sys
import traceback
from pathlib import Path
from capture import document, observe
from inventory import options, origins


def main():
    out = Path(sys.argv[1])
    status = "SETUP_FAILURE"
    try:
        document(out / "origins-before-import.json", origins())

        def setup():
            import pandas  # noqa: F401
            import numpy  # noqa: F401

        observe(
            out,
            "scientific-setup",
            {"operation": "import existing pandas and numpy; return None"},
            setup,
        )
        document(
            out / "actual-interpreter.json",
            dict(
                executable=sys.executable,
                version=sys.version,
                flags=repr(sys.flags),
                base_prefix=sys.base_prefix,
                prefix=sys.prefix,
            ),
        )

        document(out / "options-before.json", options())
        document(out / "origins-before-calls.json", origins())
        from actor import run

        canonical_results = run(out)
        source = json.loads((Path(__file__).parent / "ROOTS.json").read_text())["sourceRoot"]
        from stages import run as stages

        stages(out, source)
        from signal_controls import run as signals

        signals(out)
        from absence_controls import run as absence

        absence(out, canonical_results)
        from transport import run as transport

        transport(out)
        from weather_vectors import run as weather

        weather(out)
        pinned = json.loads((Path(__file__).parent / "PRECALL-INVENTORY.json").read_text())
        allowed = {str(Path(path).resolve()) for path in pinned}
        for module, origin in origins().items():
            if origin["file"]:
                assert str(Path(origin["file"]).resolve()) in allowed, (module, origin)
        assert options() == json.loads((out / "options-before.json").read_text())
        status = "PASS"
    except BaseException:
        document(out / "worker-error.json", {"traceback": traceback.format_exc()})
        raise
    finally:
        # Separate attempts ensure option-observer failure cannot suppress origins/status.
        try:
            document(out / "options-after.json", options())
        finally:
            try:
                document(out / "origins-after.json", origins())
            finally:
                document(out / "worker-status.json", {"status": status})
