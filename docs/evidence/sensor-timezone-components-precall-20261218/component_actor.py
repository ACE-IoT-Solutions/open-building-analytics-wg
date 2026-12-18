"""Approved ten timezone component observations; no FDD modules or calls."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import pickle
import sys
import traceback


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--context", type=Path, required=True)
    parser.add_argument("--controls", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(exist_ok=False)
    assert sys.flags.safe_path and sys.flags.no_site and sys.flags.dont_write_bytecode
    assert sys.flags.hash_randomization == 0
    sys.path.insert(0, str(args.context / "dependencies"))
    opened = []

    def audit(event, items):
        if event == "open" and isinstance(items[0], (str, bytes)):
            opened.append(os.fsdecode(items[0]))
        if event.startswith(("socket.", "subprocess.", "os.system")):
            raise RuntimeError("No network or child process in timezone component actor")

    sys.addaudithook(audit)
    import numpy as np
    import pandas as pd

    controls = json.loads(args.controls.read_bytes())["cases"]
    count = 0
    discovery = []
    with (args.out / "actual-first.jsonl").open("x") as ledger:
        for row in controls:
            selected = args.out / row["id"]
            selected.mkdir()
            start = len(opened)
            source = row["index"]
            values = np.asarray([int(tick) for tick in source["ticks"]], dtype="int64").view(
                "datetime64[" + source["unit"] + "]"
            )
            actual = dict(id=row["id"], callerIndex=source)
            try:
                index = pd.DatetimeIndex(values, tz=source["timezone"])
            except Exception as error:
                # Only the controlled resolver constructor is in this capture.
                # Unexpected I/O/setup/etc is recorded before being rejected below.
                actual["exception"] = dict(
                    type=type(error).__module__ + "." + type(error).__qualname__,
                    message=str(error),
                    traceback=traceback.format_exc(),
                )
            else:
                (selected / "index-original.pickle").write_bytes(pickle.dumps(index, protocol=5))
                provider = index.tz
                actual.update(
                    index=dict(
                        dtype=str(index.dtype),
                        unit=index.unit,
                        timezone=str(provider),
                        ticks=[str(int(t)) for t in index.asi8],
                    ),
                    provider=dict(
                        module=type(provider).__module__,
                        name=type(provider).__qualname__,
                        key=getattr(provider, "key", None),
                        zone=getattr(provider, "zone", None),
                    ),
                )
            actual["openAuditDuringConstructor"] = opened[start:]
            (selected / "actual.json").write_text(json.dumps(actual, indent=2) + "\n")
            ledger.write(json.dumps(actual) + "\n")
            ledger.flush()
            expected = row["expectedSemantic"]
            is_discovery = "discovery" in row["id"]
            if is_discovery:
                if "index" in actual:
                    matches = actual["index"]["ticks"] == expected["utcTicksIfAccepted"]
                    discovery.append(
                        dict(
                            id=row["id"],
                            outcome="ACCEPTED_EXPECTED_OFFSET"
                            if matches
                            else "DISCOVERY_DIFFERENCE_REVIEW_REQUIRED",
                        )
                    )
                    assert matches, row["id"]
                else:
                    discovery.append(
                        dict(
                            id=row["id"],
                            outcome="DISCOVERY_REFUSED_NOT_PASS",
                            exception=actual["exception"]["type"],
                        )
                    )
            elif "classification" in expected:
                assert "exception" in actual, row["id"]
                text = (actual["exception"]["type"] + " " + actual["exception"]["message"]).lower()
                token = "ambig" if expected["classification"] == "ambiguous-refusal" else "nonexist"
                assert token in text, row["id"]
            else:
                assert (
                    "index" in actual and actual["index"]["ticks"] == expected["utcTicksIfAccepted"]
                ), row["id"]
            count += 1
    assert not any(name.startswith(("open_fdd", "open_building_analytics")) for name in sys.modules)
    resources = []
    for name, module in sorted(sys.modules.items()):
        path = getattr(module, "__file__", None)
        if path and Path(path).is_file():
            body = Path(path).read_bytes()
            resources.append(
                dict(
                    module=name, path=path, bytes=len(body), sha256=hashlib.sha256(body).hexdigest()
                )
            )
    (args.out / "complete.json").write_text(
        json.dumps(
            dict(
                observations=count,
                conditionalDiscovery=discovery,
                detectorCalls=0,
                globalTimezoneMutation=False,
                importedModules=resources,
                allOpens=opened,
            ),
            indent=2,
        )
        + "\n"
    )
    print(json.dumps(dict(observations=count, discovery=discovery, detectorCalls=0)))


if __name__ == "__main__":
    main()
