"""Exact old/new CHW metadata fixture support; no evaluator or expected-data rewrite."""

from pathlib import Path
import shutil

import jsonschema
import pytest

from conformance.chilled_water import CARD, authority_paths
from conformance.tests.schedule_runtime_admission_support import preceding_cards
from scripts.chilled_water.admission import PREIMAGES, unavailable_bytes
from scripts.chilled_water.validate import metadata_paths

ROOT = Path(__file__).resolve().parents[2]
REFUSALS: tuple[type[Exception], ...] = (
    AssertionError,
    ValueError,
    OSError,
    jsonschema.ValidationError,
)


@pytest.fixture
def context(tmp_path):
    paths = set(authority_paths(ROOT)) | set(metadata_paths(ROOT))
    paths.update(ROOT / PREIMAGES / name for name in unavailable_bytes(ROOT))
    for path in paths:
        target = tmp_path / path.relative_to(ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)
    return tmp_path


def test_exact_qualified_and_preserved_unavailable_states_both_keep_old_assertions(context):
    assert preceding_cards(context, [context / CARD]) == []
    for name, body in unavailable_bytes(ROOT).items():
        (context / name).write_bytes(body)
    assert preceding_cards(context, [context / CARD]) == []


@pytest.mark.parametrize(
    "name",
    [
        CARD,
        "spec/evaluation-profiles/registry.json",
        "spec/evaluation-profiles/_generated/chw1-aggregate-v1.json",
    ],
)
def test_same_value_qualified_metadata_lexical_change_is_not_a_custody_exception(context, name):
    path = context / name
    path.write_bytes(path.read_bytes() + b"\n")
    with pytest.raises(REFUSALS):
        preceding_cards(context, [context / CARD])


def test_unrelated_authority_change_is_not_excused_by_exact_qualified_card(context):
    path = context / "rules/openfdd/chw-1/native-vectors/healthy/request.json"
    path.write_bytes(path.read_bytes() + b"\n")
    with pytest.raises(REFUSALS):
        preceding_cards(context, [context / CARD])
