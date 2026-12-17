"""Strict historical projections for the explicitly reviewed VPACC admission overlay."""

import json

PATHS = {
    "python": "packages/python/src/open_building_analytics/vpacc/public.py",
    "rust": "packages/rust/crates/oba-rules/src/vpacc/mod.rs",
}
NOTES = (
    "Explicit commissioned binding and calibration; original-order 60-second batch only, "
    "exact UTC microsecond admission and complete signed CUSUM diagnostics. "
    "Educational reference screening; no generic streaming projection."
)


def historical_bytes(root, path):
    """Restore only three capability preimages and the single typed-input discriminator."""
    relative = path.relative_to(root).as_posix()
    current = path.read_bytes()
    if relative.startswith("rules/") and path.name == "card.yaml":
        from conformance.tests.reset_trim_admission_support import preceding_card_bytes

        prior = preceding_card_bytes(root, path)
        current = prior
        if prior != path.read_bytes() and not relative.startswith("rules/vpacc/"):
            return prior
    if relative.startswith("rules/vpacc/") and path.name == "card.yaml":
        before = (
            root
            / "docs/evidence/vpacc-native-admission/_generated/pre-admission"
            / (path.parent.name + ".card.json")
        ).read_bytes()
        expected = json.loads(before)
        for language, target in PATHS.items():
            expected["implementations"][language].update(
                path=target, status="implemented", notes=NOTES
            )
        assert json.loads(current) == expected, relative
        return before
    if relative == "rules/vpacc/reheat-differential/vectors/invalid-command-0/case.json":
        before = (
            root
            / "docs/evidence/vpacc-native-contract-corrections"
            / "original-invalid-command-0.case.json"
        ).read_bytes()
        expected = json.loads(before)
        expected["typedInput"] = {"format": "vpacc-typed-rows-v1", "path": "input.typed.json"}
        assert json.loads(path.read_bytes()) == expected
        return before
    return path.read_bytes()


def prior_science_paths(root, paths):
    """Exclude exactly four separately reviewed additive files from an older inventory."""
    prefix = "rules/vpacc/reheat-differential/vectors/"
    additions = {
        prefix + "invalid-command-0/input.typed.json",
        *(
            prefix + "open-reset-nonzero-mean-discriminator/" + name
            for name in ("case.json", "input.csv", "expected.json")
        ),
    }
    return [path for path in paths if path.relative_to(root).as_posix() not in additions]


def historical_schema(document):
    """Prove the full new scope before projecting its one additional VPACC clause."""
    from scripts.firstsix_sql_custody import before_sql

    result = before_sql(document)
    found = 0

    def walk(value):
        nonlocal found
        if isinstance(value, dict):
            selector = value.get("if", {}).get("properties", {}).get("pipeline", {})
            if selector.get("required") == ["vpacc"]:
                expected = {}
                for language in ("python", "rust", "sql", "r", "axon", "cdl"):
                    absent = {
                        "properties": {
                            "status": {"const": "not_implemented"},
                            "path": {"type": "null"},
                        }
                    }
                    expected[language] = (
                        {
                            "anyOf": [
                                absent,
                                {
                                    "properties": {
                                        "status": {"const": "implemented"},
                                        "path": {"const": PATHS[language]},
                                    }
                                },
                            ]
                        }
                        if language in PATHS
                        else absent
                    )
                assert value["then"]["properties"].pop("implementations") == {
                    "properties": expected
                }
                found += 1
            for child in value.values():
                walk(child)
        elif isinstance(value, list):
            for child in value:
                walk(child)

    walk(result)
    assert found == 1
    return result
