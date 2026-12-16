"""Regression for actual float-kind negative-fixture omission."""

from scripts.szvav_package.recut import metadata_changed


def test_integral_float_mutation_is_not_skipped():
    original = {"pipeline": {"unitary": {"condition": 12}}}
    mutation = {"pipeline": {"unitary": {"condition": 12.0}}}
    assert original == mutation  # Why ordinary equality previously skipped the physical write.
    assert metadata_changed(original, mutation)


def test_boolean_kind_mutation_is_not_skipped():
    original, mutation = {"value": 1}, {"value": True}
    assert original == mutation
    assert metadata_changed(original, mutation)


def test_unchanged_metadata_is_not_rewritten():
    assert not metadata_changed({"condition": 12}, {"condition": 12})
