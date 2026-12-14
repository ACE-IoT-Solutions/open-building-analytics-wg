"""Pre-authored completeness controls, with no numerical expected output."""

import pytest
from packages.cdl.generator.trace_contract import aligned

A = {"ruleId": "fixture.a", "caseId": "one"}
B = {"ruleId": "fixture.b", "caseId": "two"}


@pytest.mark.parametrize(
    "generated,native",
    [
        ([A], [A, B]),
        ([A, B], [A]),
        ([A, A], [A, B]),
        ([A, B], [A, A]),
        ([A, {"ruleId": "other", "caseId": "two"}], [A, B]),
    ],
)
def test_partial_duplicate_or_unknown_trace_cannot_claim_bundle_parity(generated, native):
    with pytest.raises(ValueError):
        aligned([A, B], generated, native)


def test_reordered_complete_traces_are_valid():
    aligned([A, B], [B, A], [A, B])


def test_empty_bundle_is_not_parity_evidence():
    with pytest.raises(ValueError):
        aligned([], [], [])
