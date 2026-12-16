"""Actual installed Python public guards, separately scoped from private replay controls."""

import argparse
import json
from pathlib import Path
import sys
from typing import Any, cast


class Poison:
    def __getattribute__(self, name):
        raise AssertionError("payload accessed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kind", choices=("actual-nim", "bad-card"), required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    import open_building_analytics as oba
    from open_building_analytics.cards import card_paths
    from open_building_analytics.unitary_fcu.public import IDS

    assert Path(oba.__file__).resolve().is_relative_to(Path(sys.prefix).resolve())
    results = []

    def expect(rule, code, path):
        try:
            oba.evaluate_unitary_fcu(rule, cast(Any, Poison()))
        except oba.UnitaryFCUError as error:
            assert error.code == code and error.path == path
            assert not any(name.endswith("unitary_fcu.private") for name in sys.modules)
            results.append({"ruleId": rule, "code": code, "path": path, "payloadUntouched": True})
        else:
            raise AssertionError("public guard accepted poison payload")

    if args.kind == "actual-nim":
        for rule in IDS:
            expect(rule, "not_implemented", "/ruleId")
        expect("g36.szvav.fc01", "unknown_rule", "/ruleId")
    else:
        path = next(p for p in card_paths() if json.loads(p.read_bytes())["id"] == IDS[0])
        body = path.read_bytes()
        try:
            card = json.loads(body)
            assert card["implementations"]["python"]["status"] == "implemented"
            card["pipeline"]["unitary"]["classifierId"] = "invalid-independent-negative"
            path.write_text(json.dumps(card))
            expect(IDS[0], "invalid_configuration", "/card")
        finally:
            path.write_bytes(body)
        assert path.read_bytes() == body
    args.out.write_text(
        json.dumps(
            {"scope": args.kind, "results": results, "privateReplayExpectationsRewritten": False},
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    main()
