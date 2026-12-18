"""HELD corrected metadata preflight; literal reused installs, no scientific calls."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--go", required=True)
    args = parser.parse_args()
    assert args.go == "ROOT_REVIEWED_PREFLIGHT2_IMPORT_METADATA_ONLY"
    plan = json.loads((HERE / "_generated/plan.json").read_bytes())
    target = Path(plan["target"])
    runtime = Path(plan["runtimeRoot"])
    context = target / "context"
    site = context / ".installed/wheel"
    out = target / "preflight2-first"
    out.mkdir(exist_ok=False)
    expected_env = plan["environment"]
    startup = {
        "expectedValues": {key: os.environ.get(key) for key in expected_env},
        "extraKeyNames": sorted(set(os.environ) - set(expected_env)),
        "extraMetadata": {
            key: {
                "bytes": len(value.encode()),
                "sha256": hashlib.sha256(value.encode()).hexdigest(),
            }
            for key, value in os.environ.items()
            if key not in expected_env
        },
        "flags": repr(sys.flags),
        "executable": sys.executable,
    }
    (out / "environment-first.json").write_text(json.dumps(startup, indent=2) + "\n")
    assert all(os.environ.get(key) == value for key, value in expected_env.items())
    assert set(os.environ) - set(expected_env) <= {"LC_CTYPE", "__CF_USER_TEXT_ENCODING"}
    if "__CF_USER_TEXT_ENCODING" in os.environ:
        assert startup["extraMetadata"]["__CF_USER_TEXT_ENCODING"] == {
            "bytes": 13,
            "sha256": "bfea86ae0b123713ac5b1af20b2dd4ead4f0bb81822ed654e80347e6fa420f3b",
        }
    if "LC_CTYPE" in os.environ and "LC_CTYPE" not in expected_env:
        assert os.environ["LC_CTYPE"] == "UTF-8"
    assert sys.flags.safe_path and sys.flags.no_site and sys.flags.dont_write_bytecode
    assert sys.flags.hash_randomization == 0
    sys.path[:0] = [str(site), str(runtime / "dependencies"), str(context)]

    def audit(event, values):
        if event == "import":
            assert not str(values[0]).startswith("open_fdd")
        assert not event.startswith(("socket.", "subprocess.", "os.system"))

    sys.addaudithook(audit)
    import numpy as np
    import pandas as pd
    import dateutil
    import zoneinfo
    from dateutil.tz import _tzpath
    from open_building_analytics import cards
    from conformance.provenance import corpus_digest
    from conformance.profiles import profile_digest

    actual_root = cards.repository_root()
    actual = {
        "repositoryRoot": str(actual_root),
        "versions": {
            "numpy": np.__version__,
            "pandas": pd.__version__,
            "dateutil": dateutil.__version__,
        },
        "origins": {module.__name__: str(module.__file__) for module in [np, pd, dateutil, cards]},
        "sysPath": sys.path,
        "zoneinfoTZPATH": list(zoneinfo.TZPATH),
        "dateutilTZPATH": list(_tzpath.TZPATH),
        "integerLimit": sys.get_int_max_str_digits(),
        "numpyErrors": np.geterr(),
        "pandasStringStorage": pd.get_option("mode.string_storage"),
        "optionalDifference": {
            "originalSource": {name: False for name in plan["optional"]},
            "proposed": {},
        },
        "moduleOrigins": {},
    }
    from importlib.util import find_spec

    for name in plan["optional"]:
        spec = find_spec(name)
        actual["optionalDifference"]["proposed"][name] = spec is not None
        actual["moduleOrigins"][name] = None if spec is None else spec.origin
    (out / "actual-first.json").write_text(json.dumps(actual, indent=2) + "\n")
    assert actual["versions"] == {"numpy": "2.5.5", "pandas": "3.1.2", "dateutil": "4.0.0"}
    assert Path(cards.__file__).is_relative_to(site)
    assert actual_root == context.resolve()
    assert actual["zoneinfoTZPATH"] == actual["dateutilTZPATH"] == [str(runtime / "owned-tzif")]
    assert actual["optionalDifference"]["proposed"] == {
        "pytz": True,
        "pyarrow": False,
        "bottleneck": False,
        "numexpr": False,
        "numba": False,
    }
    digests = out / "digests"
    digests.mkdir()
    normal = corpus_digest(context, "python")
    (digests / "normal.json").write_text(json.dumps({"actual": normal}) + "\n")
    assert normal == plan["consumers"]["normal"]["priorDigest"]
    for key, row in plan["consumers"].items():
        if key != "normal":
            digest = profile_digest(context, "python", row["profileId"])
            (digests / (key + ".json")).write_text(json.dumps({"actual": digest}) + "\n")
            assert digest == row["priorDigest"]
    assert len(cards.list_rules()) == 121
    (out / "complete.json").write_text(
        json.dumps(
            {
                "scope": "IMPORT_METADATA_AND_DATA_CUSTODY_ONLY",
                "scientificEvaluations": 0,
                "optionalPytzDifferenceRetained": True,
                "currentDefaultDependencyAdoption": False,
            },
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    main()
