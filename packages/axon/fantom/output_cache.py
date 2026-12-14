"""Validate complete cached execution identities/provenance before independent comparison."""

from typing import Any


def verify_output_cache(cache: Any, expected: set[str], pod_sha256: str, corpus_digest: str):
    if not isinstance(cache, dict):
        raise ValueError("Missing source-bound pod output envelope")
    if cache.get("podSha256") != pod_sha256 or cache.get("corpusDigest") != corpus_digest:
        raise ValueError("Stale or unrelated pod output provenance")
    records = cache.get("results")
    if not isinstance(records, list) or any(
        not isinstance(r, dict) or not isinstance(r.get("id"), str) for r in records
    ):
        raise ValueError("Malformed cached pod outputs")
    identities = [record["id"] for record in records]
    if len(identities) != len(set(identities)):
        raise ValueError("Duplicate cached pod case IDs")
    if set(identities) != expected or len(identities) != len(expected):
        raise ValueError("Incomplete or unexpected cached pod cases")
    return records
