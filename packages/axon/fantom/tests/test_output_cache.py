"""A comparison helper cannot turn a stale/partial execution cache into new success."""

from pathlib import Path
import sys
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from packages.axon.fantom.output_cache import verify_output_cache  # noqa: E402


def test_complete_cache_is_required_even_when_the_supplied_subset_is_nonempty():
    cache = {"podSha256": "pod", "corpusDigest": "corpus", "results": [{"id": "one"}]}
    with pytest.raises(ValueError, match="Incomplete"):
        verify_output_cache(cache, {"one", "two"}, "pod", "corpus")
    assert len(verify_output_cache(cache, {"one"}, "pod", "corpus")) == 1


def test_duplicate_and_unexpected_cache_identities_fail():
    for rows in [[{"id": "one"}, {"id": "one"}], [{"id": "other"}]]:
        with pytest.raises(ValueError):
            verify_output_cache(
                {"podSha256": "pod", "corpusDigest": "corpus", "results": rows},
                {"one"},
                "pod",
                "corpus",
            )


def test_stale_pod_or_corpus_cannot_reuse_previous_outputs():
    for key in ["podSha256", "corpusDigest"]:
        cache = {"podSha256": "pod", "corpusDigest": "corpus", "results": [{"id": "one"}]}
        cache[key] = "stale"
        with pytest.raises(ValueError, match="provenance"):
            verify_output_cache(cache, {"one"}, "pod", "corpus")
    with pytest.raises(ValueError, match="envelope"):
        verify_output_cache([{"id": "one"}], {"one"}, "pod", "corpus")
