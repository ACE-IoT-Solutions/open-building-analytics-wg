"""UNEXECUTED cached build backend; rejects SDK/scientific imports."""

import argparse
import json
import os
from pathlib import Path
import sys


def main():
    parser = argparse.ArgumentParser()
    for name in ["tools", "package", "out"]:
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--kind", choices=["both", "wheel"], required=True)
    args = parser.parse_args()
    assert sys.flags.safe_path and sys.flags.no_site and sys.flags.dont_write_bytecode
    sys.path.insert(0, str(args.tools))

    def audit(event, values):
        if event == "import":
            assert not str(values[0]).startswith(
                ("open_building_analytics", "pandas", "numpy", "open_fdd")
            )
        assert not event.startswith(("socket.", "subprocess.", "os.system"))

    sys.addaudithook(audit)
    os.chdir(args.package)
    args.out.mkdir(exist_ok=False)
    from hatchling.build import build_sdist, build_wheel

    result = {}
    if args.kind == "both":
        result["sdist"] = build_sdist(str(args.out))
    result["wheel"] = build_wheel(str(args.out))
    (args.out / "complete.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
