"""Prepare only independently expanded literal 2k cohorts; never invoke a detector."""

import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[2]
TRACE = [
    "timestampUtc",
    "state",
    "transitionCount",
    "rawReason",
    "operatorSuppression",
    "heldSeconds",
]
TRUTH = ["raw", "unsuppressedConfirmed", "confirmed"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    out = args.out.resolve()
    if shutil.disk_usage(out.parent).free < 3 * 1024**3:
        raise RuntimeError("Preparation paused below 3 GiB headroom")
    out.mkdir(exist_ok=False)
    authority = ROOT / "docs/evidence/szvav-large-hand-authority-20261216"
    pins = []
    for ledger in ["freeze.json", "source-pins.json"]:
        body = (authority / ledger).read_bytes()
        for pin in json.loads(body)["files"]:
            assert hashlib.sha256((ROOT / pin["path"]).read_bytes()).hexdigest() == pin["sha256"]
        pins.append(
            dict(
                path=str((authority / ledger).relative_to(ROOT)),
                sha256=hashlib.sha256(body).hexdigest(),
            )
        )
    spec = importlib.util.spec_from_file_location("independent_cohorts", authority / "expand.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    recipes = json.loads((authority / "recipes.json").read_bytes())["recipes"]
    files = []

    def save(name, value):
        raw = json.dumps(value, separators=(",", ":"), allow_nan=False).encode()
        path = out / name
        with gzip.open(path, "wb", compresslevel=3) as stream:
            stream.write(raw)
        files.append(
            dict(
                path=name,
                sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                rawSha256=hashlib.sha256(raw).hexdigest(),
                rawBytes=len(raw),
            )
        )
        return name

    rules = []
    for number in range(2, 16):
        if shutil.disk_usage(out).free < 3 * 1024**3:
            raise RuntimeError("Preparation paused below 3 GiB headroom")
        recipe = next(r for r in recipes if r["id"] == f"fc{number:02}-default-healthy")
        assert not recipe["cuts"]
        rule = dict(ruleId=recipe["ruleId"], recipe=recipe["id"], ui=[], worker=[])
        for sample in range(1, 46):
            request, expected = module.expand(recipe, 2000, sample)
            trace, result = expected["trace"], expected["result"]
            assert len(trace["timestampUtc"]) == 2000 and len(trace["segments"]) == 1999
            fields = (
                TRACE + TRUTH + ["processedMeans." + k for k in sorted(trace["processedMeans"])]
            )
            rows = [
                {
                    **{k: trace[k][i] for k in TRACE},
                    **{k: result[k][i] for k in TRUTH},
                    **{
                        "processedMeans." + k: trace["processedMeans"][k][i]
                        for k in sorted(trace["processedMeans"])
                    },
                }
                for i in range(200)
            ]
            presentation = dict(
                metadata={
                    **{
                        k: expected[k] for k in ["transportId", "policyId", "ruleId", "equipmentId"]
                    },
                    "result.policyId": result["policyId"],
                },
                summary=result["summary"],
                rowCount=2000,
                segmentCount=1999,
                rowFields=fields,
                segmentFields=sorted({k for s in trace["segments"] for k in s}),
                rows=dict(start=0, rows=rows),
                segments=dict(start=0, rows=trace["segments"][:200]),
            )
            prefix = f"fc{number:02}-{sample:02}"
            item = dict(
                sample=sample,
                request=save(prefix + "-request.json.gz", request),
                expected=save(prefix + "-expected.json.gz", expected),
                presentation=save(prefix + "-presentation.json.gz", presentation),
            )
            rule["ui" if sample <= 20 else "worker"].append(item)
        assert len(rule["ui"]) == 20 and len(rule["worker"]) == 25
        rules.append(rule)
    assert len(rules) == 14 and len(files) == 1890
    (out / "index.json").write_text(
        json.dumps(
            dict(
                authorityPins=pins,
                source="pure frozen hand expand.py; no detector",
                rows=2000,
                rules=rules,
                files=files,
                warmups=0,
                measurements=630,
            ),
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    main()
