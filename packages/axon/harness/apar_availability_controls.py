"""Actual physical NIM/selector-before-payload guards; zero scientific credit."""

import hashlib
import json
from pathlib import Path

from packages.axon.harness.apar_api import APARError, IDS, evaluate_apar, evaluate_apar_csv, invoke


class Poison(dict):
    touches = 0

    def trip(self, *args, **kwargs):
        type(self).touches += 1
        raise AssertionError("unavailable payload touched")

    __getitem__ = items = __iter__ = __len__ = trip


class PoisonPath:
    touches = 0

    def __fspath__(self):
        type(self).touches += 1
        raise AssertionError("unavailable file path touched")


class PoisonRepository:
    touches = 0

    def __truediv__(self, value):
        type(self).touches += 1
        raise AssertionError("invalid selector accessed repository")


def run_nim_controls(repository: Path, output: Path) -> dict:
    output.mkdir()
    before = {}
    for identity in IDS:
        name = f"rules/apar/r{identity[-2:]}/card.yaml"
        body = (repository / name).read_bytes()
        assert json.loads(body)["implementations"]["axon"]["status"] == "not_implemented"
        before[name] = hashlib.sha256(body).hexdigest()
    records = []

    def refusal(identity, lane, call):
        try:
            call()
        except APARError as error:
            assert error.code == "not_implemented" and error.path == "/ruleId", error.envelope()
            records.append({"id": identity, "lane": lane, "error": error.envelope()})
            (output / "progress.json").write_text(json.dumps(records, indent=2) + "\n")
        else:
            raise AssertionError("Unavailable call produced a response")

    for identity in IDS:
        refusal(
            identity,
            "actual-NIM-typed-poison",
            lambda: evaluate_apar(
                repository, identity, Poison(), Poison(), apar_binding=Poison(), streaming=True
            ),
        )
        refusal(
            identity,
            "actual-NIM-file-poison",
            lambda: evaluate_apar_csv(
                repository, identity, PoisonPath(), PoisonPath(), PoisonPath(), streaming=True
            ),
        )
        # The actual compiled physical NIM declaration must precede missing-field validation.
        refusal(
            identity,
            "actual-NIM-native-before-fields",
            lambda: invoke(repository, "obaAparEvaluate", {"ruleId": identity}),
        )
    invalid = [
        None,
        True,
        1,
        [],
        {},
        "apar.r1",
        "apar.r001",
        "apar.r+1",
        "apar.r00",
        "apar.r29",
        "APAR.r01",
        " apar.r01",
    ]
    for index, identity in enumerate(invalid):
        refusal(
            str(index),
            "invalid-selector-before-repository",
            lambda: evaluate_apar(
                PoisonRepository(), identity, Poison(), Poison(), apar_binding=Poison()
            ),
        )
    assert Poison.touches == PoisonPath.touches == PoisonRepository.touches == 0
    after = {name: hashlib.sha256((repository / name).read_bytes()).hexdigest() for name in before}
    assert before == after
    result = {
        "format": "oba-apar-axon-private-actual-NIM-guards-v1",
        "records": records,
        "cardsBeforeAfter": before,
        "payloadTouches": Poison.touches,
        "pathTouches": PoisonPath.touches,
        "selectorRepositoryTouches": PoisonRepository.touches,
        "scope": "28 actual physical NIM cards, typed/file/native priority plus12 invalid selectors; no available-card/scientific/positive fixture credit.",
    }
    (output / "receipt.json").write_text(json.dumps(result, indent=2) + "\n")
    return result
