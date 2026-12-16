"""Full installed-artifact large hand replay; compressed bodies, no timing metrics."""

import argparse
import gc
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixture", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--core", type=Path, required=True)
    parser.add_argument("--cli", type=Path, required=True)
    args = parser.parse_args()
    root = args.fixture.resolve()
    out = args.out.resolve()
    out.mkdir(exist_ok=False)
    import open_building_analytics as oba
    from open_building_analytics.unitary_szvav.public import evaluate_request

    assert Path(oba.__file__).resolve().is_relative_to(Path(sys.prefix).resolve())
    assert not Path(oba.__file__).resolve().is_relative_to(root)
    sys.path.insert(0, str(root))
    from conformance.unitary_fcu import compare
    from conformance.profile_runner import strict_response

    authority = root / "docs/evidence/szvav-large-hand-authority-20261216"
    for ledger in ["freeze.json", "source-pins.json"]:
        for pin in json.loads((authority / ledger).read_bytes())["files"]:
            assert hashlib.sha256((root / pin["path"]).read_bytes()).hexdigest() == pin["sha256"], (
                pin
            )
    spec = importlib.util.spec_from_file_location(
        "independent_large_expansion", authority / "expand.py"
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    recipes = json.loads((authority / "recipes.json").read_bytes())["recipes"]
    assert len(recipes) == 18
    receipts = []

    def save(path, value):
        with gzip.open(path, "wt", encoding="utf-8", compresslevel=3) as f:
            json.dump(value, f, separators=(",", ":"), allow_nan=False)

    def capture(command, payload, path):
        process = subprocess.Popen(
            command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE
        )
        assert (
            process.stdin is not None and process.stdout is not None and process.stderr is not None
        )
        process.stdin.write(payload.encode())
        process.stdin.close()
        digest = hashlib.sha256()
        size = 0
        with gzip.open(path, "wb", compresslevel=3) as f:
            while True:
                chunk = process.stdout.read(1024 * 1024)
                if not chunk:
                    break
                digest.update(chunk)
                size += len(chunk)
                f.write(chunk)
        error = process.stderr.read()
        code = process.wait()
        path.with_suffix(".stderr").write_bytes(error)
        assert code in (0, 1), (code, error)
        return dict(rawSha256=digest.hexdigest(), rawBytes=size)

    for recipe in recipes:
        for n in [2000, 100000]:
            if shutil.disk_usage(out).free < 3 * 1024**3:
                raise RuntimeError("Large replay paused below3GiB disk headroom")
            folder = out / (recipe["id"] + "-" + str(n))
            folder.mkdir()
            request, expected = module.expand(recipe, n, 0)
            raw = json.dumps(request, separators=(",", ":"))
            id = recipe["ruleId"]
            save(folder / "request.json.gz", request)
            save(folder / "expected.json.gz", expected)
            del request
            gc.collect()
            actual = evaluate_request(id, raw)
            save(folder / "python-api.json.gz", actual)
            errors = compare(actual, expected)
            assert not errors, errors[:10]
            del actual
            gc.collect()
            records = {}
            core_sha = None
            for label, command, payload in [
                (
                    "python-jsonl",
                    [sys.executable, "-I", "-m", "open_building_analytics.unitary_szvav", id],
                    raw + "\n",
                ),
                ("rust-core", [str(args.core)], json.dumps(dict(ruleId=id, request=raw)) + "\n"),
                ("rust-cli", [str(args.cli), "unitary-szvav", "--rule", id], raw + "\n"),
            ]:
                path = folder / (label + ".json.gz")
                records[label] = capture(command, payload, path)
                with gzip.open(path, "rt", encoding="utf-8") as f:
                    text = f.read()
                if label == "rust-core":
                    envelope = json.loads(text)
                    assert envelope["request"] == raw and envelope["globalUnavailable"]
                    core_body = envelope["nativeJson"]
                    core_sha = hashlib.sha256(core_body.encode()).hexdigest()
                    text = core_body
                    del envelope
                elif label == "rust-cli":
                    assert hashlib.sha256(text.rstrip("\n").encode()).hexdigest() == core_sha
                actual = strict_response(text)
                errors = compare(actual, expected)
                assert not errors, (label, errors[:10])
                del actual, text
                gc.collect()
            receipts.append(
                dict(
                    recipe=recipe["id"],
                    ruleId=id,
                    rows=n,
                    fullFields=True,
                    sourceExpected=True,
                    paths=records,
                )
            )
            (out / "progress.json").write_text(json.dumps(receipts, indent=2) + "\n")
            del raw, expected
            gc.collect()
    assert len(receipts) == 36
    (out / "receipt.json").write_text(
        json.dumps(
            dict(
                scope="installed36; separate from profile253", records=receipts, timingClaim=False
            ),
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    main()
