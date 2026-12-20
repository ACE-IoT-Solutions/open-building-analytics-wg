"""Actual source defaults: Level1 admission remains separate from global series."""

from pathlib import Path
from typing import cast

from pandas import DataFrame

import pytest

from open_building_analytics import chilled_water, run
from scripts.chilled_water.prepare_resources import EVIDENCE, PYTHON, ROOT, write_snapshots


class Poison:
    def __str__(self):
        raise AssertionError("payload touched")

    def __getitem__(self, key):
        raise AssertionError("payload touched")


def test_actual_default_qualified_selector_precedes_payload():
    chilled_water.preflight(chilled_water.RULE)
    with pytest.raises(chilled_water.ChilledWaterError) as caught:
        chilled_water.evaluate_exact("wrong", Poison())
    assert caught.value.code == "rule_identity"


def test_global_sample_series_remains_unavailable():
    with pytest.raises(NotImplementedError, match="not_implemented"):
        run(chilled_water.RULE, cast(DataFrame, Poison()))


def test_admitted_source_cannot_overwrite_original_recut_witness():
    paths = [
        ROOT / PYTHON / "source/_generated/contract.json",
        ROOT / PYTHON / "source/_generated/authority-index.json",
        ROOT / EVIDENCE / "recut-ledger.json",
    ]
    before = {Path(path): path.read_bytes() for path in paths}
    with pytest.raises(ValueError, match="cannot overwrite a registered authority"):
        write_snapshots(ROOT)
    assert {path: path.read_bytes() for path in paths} == before
