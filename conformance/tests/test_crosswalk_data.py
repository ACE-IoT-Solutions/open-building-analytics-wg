"""Catalog presence must drive links independently of native or review status."""

from copy import deepcopy
import json

import pytest

from scripts.crosswalk_data import resolve_crosswalk


@pytest.fixture
def source(tmp_path):
    path = tmp_path / "rules/crosswalk.yaml"
    path.parent.mkdir()
    path.write_text(
        json.dumps(
            [
                {
                    "faultIdea": "A shared physical idea",
                    "cards": ["first", "second"],
                    "externalVariants": [
                        {
                            "id": "external",
                            "cardAvailable": False,
                            "differences": ["Distinct policies"],
                        }
                    ],
                    "notes": "Physical similarity does not establish numerical equivalence.",
                }
            ]
        )
    )
    return tmp_path


def test_editorial_draft_without_native_implementation_still_has_a_catalog_link(source):
    cards = [
        {"id": "first", "title": "First", "status": "reviewed"},
        {"id": "second", "title": "Second", "status": "draft"},
        {"id": "external", "title": "External", "status": "draft"},
    ]
    original = (source / "rules/crosswalk.yaml").read_bytes()
    row = resolve_crosswalk(source, cards)[0]
    assert row["cards"] == ["first", "second", "external"]
    assert row["cardDetails"] == cards
    assert row["externalVariants"][0] == {
        "id": "external",
        "cardAvailable": True,
        "cardStatus": "draft",
        "cardTitle": "External",
        "differences": ["Distinct policies"],
    }
    assert row["notes"] == "Physical similarity does not establish numerical equivalence."
    assert (source / "rules/crosswalk.yaml").read_bytes() == original


def test_unregistered_reference_remains_external_and_unknown_internal_links_refuse(source):
    cards = [
        {"id": "first", "title": "First", "status": "reviewed"},
        {"id": "second", "title": "Second", "status": "draft"},
    ]
    row = resolve_crosswalk(source, cards)[0]["externalVariants"][0]
    assert row["cardAvailable"] is False and row["cardStatus"] is None and row["cardTitle"] is None
    with pytest.raises(ValueError, match="unknown catalog cards"):
        resolve_crosswalk(source, cards[:1])
    with pytest.raises(ValueError, match="Duplicate catalog card"):
        resolve_crosswalk(source, cards + [deepcopy(cards[0])])
