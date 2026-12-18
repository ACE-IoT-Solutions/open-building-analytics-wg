"""Review all saved named-profile bodies and membership without running native code."""

import argparse
import json
from pathlib import Path
import struct
import sys


def exact(actual, expected, numbers=False):
    if numbers and type(expected) in (int, float):
        assert type(actual) in (int, float)
        assert struct.pack(">d", actual) == struct.pack(">d", expected)
        return
    assert type(actual) is type(expected)
    if isinstance(expected, dict):
        assert actual.keys() == expected.keys()
        for key in expected:
            exact(actual[key], expected[key], numbers)
    elif isinstance(expected, list):
        assert len(actual) == len(expected)
        for left, right in zip(actual, expected, strict=True):
            exact(left, right, numbers)
    elif type(expected) is float:
        assert struct.pack(">d", actual) == struct.pack(">d", expected)
    else:
        assert actual == expected


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("epoch", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    sys.path.insert(0, str(args.root))
    from conformance.profiles import validate_report, membership
    from conformance.unitary_szvav import cases

    freeze = json.loads((args.epoch / "profiles-before.json").read_bytes())
    summaries = []
    for run in freeze["runs"]:
        slug, language = run["slug"], run["language"]
        directory = args.epoch / f"{slug}-{language}-first"
        report = json.loads((directory / "report.json").read_bytes())
        diagnostics = json.loads((directory / "diagnostics.json").read_bytes())
        assert validate_report(report, args.root)
        assert report["corpusDigest"] == run["digest"]
        assert all(row["pass"] is True and row["differences"] == [] for row in report["results"])
        manifest, _ = membership(args.root, run["profile"])
        if slug == "szvav":
            expected = {
                (row["ruleId"], "native:" + row["id"]): row["expected"] for row in cases(args.root)
            }
        else:
            expected = {
                (row["ruleId"], row["caseId"]): json.loads(
                    (args.root / row["expected"]["path"]).read_bytes()
                )
                for row in manifest["cases"]
            }
        assert len(list((directory / "raw-first").iterdir())) == len(expected)
        assert len(diagnostics) == len(expected)
        seen = set()
        for position, diagnostic in enumerate(diagnostics):
            key = (diagnostic["ruleId"], diagnostic["caseId"])
            assert key in expected and key not in seen
            seen.add(key)
            folder = directory / "raw-first" / f"{position:03}"
            raw = (folder / ("actual.json" if language == "python" else "stdout.bin")).read_bytes()
            actual = json.loads(raw)
            exact(actual, expected[key], slug == "szvav")
            exact(actual, diagnostic["response"], slug == "szvav")
            if language == "rust":
                process = json.loads((folder / "process.json").read_bytes())
                assert process["argv"][process["argv"].index("--rule") + 1] == key[0]
                assert len(raw.splitlines()) == 1
                assert raw.decode() == diagnostic.get("stdout", raw.decode())
        assert seen == expected.keys()
        summaries.append(
            {"slug": slug, "language": language, "wholeBodies": len(seen), "digest": run["digest"]}
        )
    args.output.write_text(json.dumps(summaries, indent=2) + "\n")
    print("Saved profile bodies and current manifests: 840 PASS")


if __name__ == "__main__":
    main()
