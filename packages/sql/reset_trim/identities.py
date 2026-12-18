"""Lossless interning AFTER complete admission; equality only, no scientific ordering."""

from dataclasses import dataclass
from collections.abc import Iterable
from typing import Any, cast


@dataclass(frozen=True)
class Identities:
    originals: tuple[str, ...]
    partition_ids: tuple[int, ...]

    def restore(self, partition_id):
        if type(partition_id) is not int or not 0 <= partition_id < len(self.originals):
            raise ValueError("Unknown native partition identity")
        return self.originals[partition_id]


def intern(equipment_labels):
    """Assign integer IDs in first appearance order; never strip, encode, or normalize."""
    lookup = {}
    originals = []
    ids = []
    for label in equipment_labels:
        # This is a post-admission invariant, not a new public policy/priority gate.
        if type(label) is not str or not label:
            raise ValueError("Interning requires admitted exact nonempty string identities")
        if label not in lookup:
            lookup[label] = len(originals)
            originals.append(label)
        ids.append(lookup[label])
    return Identities(tuple(originals), tuple(ids))


def restore_timeline(
    native_rows: Iterable[dict[str, Any]], original_count: int
) -> list[dict[str, Any]]:
    """Native row_id must be a permutation. Restoring input order is transport only."""
    if type(original_count) is not int or original_count < 0:
        raise ValueError("Invalid original row count")
    result: list[dict[str, Any] | None] = [None] * original_count
    for row in native_rows:
        row_id = row["row_id"]
        if type(row_id) is not int or not 0 <= row_id < original_count:
            raise ValueError("Native row identity outside original input")
        if result[row_id] is not None:
            raise ValueError("Duplicate native row identity")
        result[row_id] = row
    if any(row is None for row in result):
        raise ValueError("Missing native row identity")
    return cast(list[dict[str, Any]], result)
