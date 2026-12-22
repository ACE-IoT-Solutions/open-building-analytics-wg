"""External installed-package acceptance; helpers contain no detector arithmetic."""

import argparse
import csv
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import re
import runpy
import sys
from typing import Any, cast
import zipfile

import pandas as pd
import open_building_analytics as oba
from open_building_analytics.cards import card_paths
from open_building_analytics.conformance import compare
from open_building_analytics.source_screening.comparison import compare_five_fields


def helper(root, name):
    spec = importlib.util.spec_from_file_location(name, root / f"conformance/{name}.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def number(value):
    if isinstance(value, str):
        value = value.strip()
        if not re.fullmatch(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?", value):
            return None
    if isinstance(value, bool):
        return None
    result = float(value)
    return result if math.isfinite(result) else None


def frame(path, source, loader):
    if loader == "stdlib":
        with path.open(newline="") as stream:
            reader = csv.DictReader(stream)
            names, rows = reader.fieldnames, list(reader)
        assert names is not None
        clock = [row["timestamp_utc"] for row in rows]
        columns = {
            name: [row[name] if name == "equipment_id" else number(row[name]) for row in rows]
            for name in names
            if name != "timestamp_utc"
        }
        table = pd.DataFrame(columns)
    else:
        # pandas supports this parser flag; its stubs omit the matching overload.
        # pyrefly: ignore [no-matching-overload]
        table = pd.read_csv(
            path,
            float_precision="round_trip",
            dtype={
                "timestamp_utc": str,
                "equipment_id": str,
            },
        )
        clock = table.pop("timestamp_utc").tolist()
        for name in table.columns:
            if name != "equipment_id":
                table[name] = table[name].map(number)
    table.index = (
        pd.Index(clock, dtype=object)
        if source
        else pd.DatetimeIndex(pd.to_datetime(clock, utc=True))
    )
    return table


class Poison:
    def __getattribute__(self, name):
        raise AssertionError(f"Caller data touched: {name}")

    def __iter__(self):
        raise AssertionError("Caller data iterated")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--wheel", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    root, prefix = args.root.resolve(), Path(sys.prefix).resolve()
    assert not Path.cwd().resolve().is_relative_to(root)
    assert not any(
        Path(p).resolve().is_relative_to(root / "packages/python/src") for p in sys.path if p
    )
    assert Path(oba.__file__).resolve().is_relative_to(prefix)
    econ, aircx = helper(root, "economizer"), helper(root, "aircx")
    vpacc = helper(root, "vpacc")
    reset_trim = helper(root, "reset_trim")
    schedule = helper(root, "schedule_runtime")
    cards = sorted((root / "rules").rglob("card.yaml"))
    bundled = {json.loads(p.read_text())["id"]: p for p in card_paths()}
    assert oba.list_rules() == sorted(bundled) and len(bundled) == len(cards)
    for path in cards:
        card = json.loads(path.read_text())
        assert bundled[card["id"]].read_bytes() == path.read_bytes()
        assert bundled[card["id"]].resolve().is_relative_to(prefix)
        assert oba.describe(card["id"]) == card
        if "economizerScreening" in card["pipeline"] and (
            card["implementations"]["python"]["status"] == "not_implemented"
        ):
            for evaluate in (oba.run, oba.evaluate_economizer):
                try:
                    evaluate(card["id"], cast(Any, Poison()), cast(Any, Poison()))
                except NotImplementedError:
                    pass
                else:
                    raise AssertionError("Unavailable economizer evaluated caller input")
    # The utility hook replaces development metadata with a checked resource closure.
    # Verify that whole closure against its source contracts, including its identity.
    utility = runpy.run_path(
        str(root / "packages/python/src/open_building_analytics/utility_si/build_resources.py")
    )["assemble"](root / "packages/python", root, True)
    generated = {"open_building_analytics/utility_si/" + name: raw for name, raw in utility.items()}
    with zipfile.ZipFile(args.wheel) as archive:
        for path in (root / "packages/python/src/open_building_analytics").rglob("*"):
            if path.is_file() and "__pycache__" not in path.parts and path.suffix != ".pyc":
                name = str(path.relative_to(root / "packages/python/src"))
                assert archive.read(name) == generated.get(name, path.read_bytes()), name
        for name, raw in generated.items():
            assert archive.read(name) == raw, name
        for name in ("LICENSE", "NOTICE"):
            entry = next(
                n
                for n in archive.namelist()
                if ".dist-info/licenses/" in n and n.endswith("/" + name)
            )
            assert archive.read(entry) == (root / "packages/python" / name).read_bytes()
    counts, parity, expected_digest = {}, hashlib.sha256(), hashlib.sha256()
    for card_path in cards:
        card = json.loads(card_path.read_text())
        if card["implementations"]["python"]["status"] not in {"implemented", "verified"}:
            continue
        pipeline, count = card["pipeline"], 0
        pattern = "request.json" if "scheduleRuntime" in pipeline else "case.json"
        for path in sorted(card_path.parent.glob(f"vectors/*/{pattern}")):
            # Refused raw JSON must reach the installed API without a parse/redump.
            case = {} if "scheduleRuntime" in pipeline else json.loads(path.read_text())
            literal: dict[str, Any] = {}
            if "scheduleRuntime" in pipeline:
                literal = schedule.decode_case(path, card["id"], root=root)
                expected_digest.update(path.with_name("expected.json").read_bytes())
                expected, case_id = literal["expected"], literal["id"]
            elif "resetTrim" in pipeline:
                literal = reset_trim.decode_case(path, card["id"], root=root)
                expected_digest.update(path.read_bytes())
                expected, case_id = literal["expected"], literal["case_id"]
            else:
                expected_path = path.with_name("expected.json")
                expected_digest.update(expected_path.read_bytes())
                expected, case_id = json.loads(expected_path.read_text()), case["id"]
            outputs = []
            for loader in ("stdlib", "pandas"):
                params = dict(case.get("params", {}))
                source = any(
                    name in pipeline
                    for name in (
                        "profile",
                        "sourceScreening",
                        "economizerScreening",
                    )
                )
                if source and case.get("pollSeconds") is not None:
                    params["pollSeconds"] = case["pollSeconds"]
                if "scheduleRuntime" in pipeline:
                    try:
                        actual = oba.evaluate_schedule_runtime(card["id"], literal["request"])
                    except oba.ScheduleRuntimeError as error:
                        actual = error.envelope()
                    errors = schedule.compare(actual, expected)
                elif "resetTrim" in pipeline:
                    from open_building_analytics.reset_trim import evaluate_request

                    # Both historical loader labels own the same untouched JSON ABI;
                    # this family has no pandas/CSV projection or scalar conversion.
                    literal = reset_trim.decode_case(path, card["id"], root=root)
                    actual = evaluate_request(literal["request"])
                    errors = reset_trim.compare(actual, expected)
                elif "vpacc" in pipeline:
                    request = vpacc.decode_case(path)
                    rows = request["frame"]
                    if loader == "pandas" and "typedInput" not in case:
                        literal = pd.read_csv(
                            path.with_name("input.csv"),
                            dtype=str,
                            keep_default_na=False,
                            na_filter=False,
                        )
                        times = literal.pop("timestamp_utc").tolist()
                        identities = literal.pop("equipment_id").tolist()
                        columns = {
                            name: [vpacc.cell(value) for value in literal[name]]
                            for name in literal.columns
                        }
                    else:
                        times, identities = rows["timestamps"], rows["equipment_ids"]
                        columns = rows["columns"]
                    table = pd.DataFrame(
                        {**columns, "equipment_id": identities},
                        index=pd.Index(times, dtype=object),
                        dtype=object,
                    )
                    try:
                        actual = oba.evaluate_vpacc(
                            card["id"],
                            table,
                            request["params"],
                            vpacc_binding=request["vpaccBinding"],
                        )
                    except oba.VPACCError as error:
                        from open_building_analytics.vpacc.admission import POLICY

                        actual = {
                            "policyId": POLICY,
                            "error": {"code": error.code, "path": error.path},
                        }
                    errors = vpacc.compare(actual, vpacc.rich_expected(root, path))
                elif "aircx" in pipeline:
                    table = aircx.decode_case(case)
                    actual = oba.evaluate_aircx(
                        card["id"],
                        table,
                        parameters=case["parameters"],
                        aircx_binding=case["binding"],
                    )
                    errors = aircx.compare(actual, aircx.decode_expected(expected, table))
                elif "economizerScreening" in pipeline:
                    request = econ.decode_case(path, card["id"])
                    assert request == json.loads(path.with_name("request.json").read_text())
                    table = frame(path.with_name("input.csv"), True, loader)
                    weather_path = path.with_name("weather.csv")
                    weather = frame(weather_path, True, loader) if weather_path.exists() else None
                    try:
                        actual = oba.evaluate_economizer(
                            card["id"],
                            table,
                            params,
                            economizer_binding=request["economizerBinding"],
                            weather=weather,
                        )
                    except oba.EconomizerError as error:
                        actual = {"error": {"code": error.code, "path": error.path}}
                        if error.sqlstate is not None:
                            actual["error"]["sqlstate"] = error.sqlstate
                    errors = econ.compare(actual, expected)
                else:
                    table = frame(path.with_name("input.csv"), source, loader)
                    kwargs = {}
                    if "apar" in pipeline:
                        kwargs["apar_binding"] = case["aparBinding"]
                    if "sourceScreening" in pipeline:
                        kwargs["screening_binding"] = case["screeningBinding"]
                    actual = oba.run(card["id"], table, params, **kwargs).as_dict()
                    errors = (
                        compare_five_fields(actual, expected)
                        if "sourceScreening" in pipeline
                        else compare(actual, expected, 0, strict="apar" in pipeline)
                    )
                assert not errors, (card["id"], case_id, loader, errors)
                outputs.append(actual)
            encoded = [json.dumps(item, sort_keys=True, allow_nan=False) for item in outputs]
            if "resetTrim" in pipeline or "scheduleRuntime" in pipeline:
                exact = schedule if "scheduleRuntime" in pipeline else reset_trim
                assert not exact.compare(outputs[0], outputs[1]), (
                    card["id"],
                    case_id,
                    "full parity",
                )
            else:
                assert encoded[0] == encoded[1], (card["id"], case_id, "full parity")
            parity.update(encoded[0].encode())
            count += 1
        assert count, (card["id"], "native card has no installed-package acceptance cases")
        counts[card["id"]] = count
    imported = {}
    for name, module in tuple(sys.modules.items()):
        if name.startswith("open_building_analytics") and getattr(module, "__file__", None):
            path = Path(module.__file__).resolve()
            assert path.is_relative_to(prefix), (name, path)
            imported[name] = str(path)
    receipt = {
        "python": sys.version,
        "executable": sys.executable,
        "cwd": str(Path.cwd()),
        "bundledCardsRawByteExact": len(cards),
        "casesPerLoader": sum(counts.values()),
        "perRule": counts,
        "fullOutputParitySha256": parity.hexdigest(),
        "expectedBytesSha256": expected_digest.hexdigest(),
        "installedModules": imported,
    }
    args.out.write_text(json.dumps(receipt, indent=2) + "\n")
    print(
        json.dumps({k: v for k, v in receipt.items() if k not in {"perRule", "installedModules"}})
    )


if __name__ == "__main__":
    main()
