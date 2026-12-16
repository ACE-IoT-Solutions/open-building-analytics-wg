"""Actual noneditable Python/extracted Rust profile consumers; no expected projections."""

import argparse
import json
from pathlib import Path
import subprocess
import sys
import zipfile
from typing import Any, cast


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--kind", choices=["positive", "unavailable", "malformed"], required=True)
    parser.add_argument("--mode", choices=["python", "rust"], required=True)
    parser.add_argument("--core", type=Path)
    parser.add_argument("--cli", type=Path)
    parser.add_argument("--wheel", type=Path)
    args = parser.parse_args()
    root, out = args.root.resolve(), args.out.resolve()
    out.mkdir(exist_ok=False, parents=True)
    sys.path.insert(0, str(root))  # Authority only, never packages/python/src.
    from conformance.unitary_szvav import cases, compare, IDS
    from conformance.profile_runner import compact_json, strict_response

    corpus = list(cases(root)) if args.kind == "positive" else []
    assert args.kind != "positive" or len(corpus) == 253
    records, guards = [], []
    python_api: Any = None
    generic_api: Any = None
    if args.mode == "python":
        import open_building_analytics as oba
        from open_building_analytics.cards import card_paths
        from open_building_analytics.unitary_szvav.public import evaluate_request

        python_api = evaluate_request
        generic_api = oba.run
        assert Path(oba.__file__).resolve().is_relative_to(Path(sys.prefix).resolve())
        assert not Path(oba.__file__).resolve().is_relative_to(root)
        bundled = {json.loads(p.read_bytes())["id"]: p for p in card_paths()}
        for p in root.glob("rules/*/*/card.yaml"):
            assert bundled[json.loads(p.read_bytes())["id"]].read_bytes() == p.read_bytes()
        with zipfile.ZipFile(args.wheel) as archive:
            for p in (root / "packages/python/src/open_building_analytics").rglob("*"):
                if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc":
                    assert (
                        archive.read(p.relative_to(root / "packages/python/src").as_posix())
                        == p.read_bytes()
                    )
    else:
        assert args.core and args.cli

    def execute(command, payload, name):
        r = subprocess.run(command, input=payload, text=True, capture_output=True, cwd=out)
        (out / (name + ".stdout")).write_text(r.stdout)
        (out / (name + ".stderr")).write_text(r.stderr)
        return r

    if args.kind == "positive":
        for id in IDS:
            subset = [c for c in corpus if c["ruleId"] == id]
            payload = "".join(compact_json(c["request"]) + "\n" for c in subset)
            command = (
                [sys.executable, "-I", "-m", "open_building_analytics.unitary_szvav", id]
                if args.mode == "python"
                else [str(args.cli), "unitary-szvav", "--rule", id]
            )
            r = execute(command, payload, id + "-jsonl")
            assert r.returncode in (0, 1)
            lines = r.stdout.splitlines()
            assert len(lines) == len(subset)
            direct = []
            if args.mode == "rust":
                r = execute(
                    [str(args.core)],
                    "".join(
                        json.dumps(dict(ruleId=id, request=c["request"])) + "\n" for c in subset
                    ),
                    id + "-core",
                )
                assert r.returncode == 0
                direct = [json.loads(line) for line in r.stdout.splitlines()]
            for i, c in enumerate(subset):
                actual = strict_response(lines[i])
                assert not compare(actual, c["expected"]), c["id"]
                if args.mode == "python":
                    assert not compare(python_api(id, c["request"]), c["expected"]), c["id"]
                else:
                    assert direct[i]["request"] == c["request"] and direct[i]["globalUnavailable"]
                    assert direct[i]["nativeJson"] == lines[i]
                records.append(dict(id=c["id"], ruleId=id, fullEnvelope=True, literalAPI=True))

    class Poison:
        def __getattribute__(self, name):
            raise AssertionError("Payload touched")

    for i, id in enumerate(IDS):
        card = json.loads((root / f"rules/g36.szvav/fc{i + 2:02}/card.yaml").read_bytes())
        assert all(
            card["implementations"][language]["status"] == "not_implemented"
            and card["implementations"][language]["path"] is None
            for language in ["python", "rust"]
        )
        if args.mode == "python":
            try:
                generic_api(id, cast(Any, Poison()))
            except NotImplementedError:
                pass
            else:
                raise AssertionError("Generic route admitted")
        if args.kind == "positive":
            continue
        code = (
            "not_implemented" if args.kind == "unavailable" or i >= 11 else "invalid_configuration"
        )
        path = "/ruleId" if code == "not_implemented" else "/card"
        if args.mode == "python":
            response = python_api(id, cast(Any, Poison()))
        else:
            r = execute(
                [
                    str(args.cli),
                    "unitary-szvav",
                    "--rule",
                    id,
                    "--request",
                    "/nonexistent-profile-input.jsonl",
                ],
                "",
                id + "-guard",
            )
            assert r.returncode == 1 and not r.stdout
            response = json.loads(r.stderr)
            direct = execute(
                [str(args.core)],
                json.dumps(dict(ruleId=id, request="{poison")) + "\n",
                id + "-core-guard",
            )
            assert direct.returncode == 0
            core_response = json.loads(direct.stdout)
            assert (
                core_response["globalUnavailable"]
                and json.loads(core_response["nativeJson"]) == response
            )
        assert (response["error"]["code"], response["error"]["path"]) == (code, path), (
            id,
            response,
        )
        guards.append(dict(ruleId=id, code=code, path=path, payloadUntouched=True))
    for alias in [
        "g36.szvav.fc2",
        "g36.szvav.fc002",
        "g36.szvav.fc+2",
        "g36.szvav.fc01",
        "missing",
    ]:
        if args.mode == "python":
            response = python_api(alias, cast(Any, Poison()))
        else:
            r = execute(
                [
                    str(args.cli),
                    "unitary-szvav",
                    "--rule",
                    alias,
                    "--request",
                    "/nonexistent-profile-input.jsonl",
                ],
                "",
                "alias-" + alias,
            )
            assert r.returncode == 1 and not r.stdout
            response = json.loads(r.stderr)
        assert response["error"]["code"] == "unknown_rule" and response["ruleId"] is None
    if args.mode == "python" and args.kind != "positive":
        assert not any(n.endswith("unitary_szvav.private") for n in sys.modules)
    if args.mode == "python" and args.kind == "positive":
        for value in [None, False, 2, [], {}]:
            error = python_api(IDS[0], cast(Any, value))["error"]
            assert error == dict(
                code="request_shape", path="", message="Request must be strict JSON."
            )
    (out / "receipt.json").write_text(
        json.dumps(
            dict(
                kind=args.kind,
                mode=args.mode,
                records=records,
                guards=guards,
                globalNIM=True,
                sourceOnlyExpected=True,
                implementationPrefix=sys.prefix,
            ),
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    main()
