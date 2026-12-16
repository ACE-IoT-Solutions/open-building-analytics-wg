"""Peel only the exact reviewed schedule admission from older metadata proofs."""

from copy import deepcopy
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PREIMAGE = ROOT / "docs/evidence/openfdd-schedule-runtime-metadata-20261215/_generated"
PINS = {
    "roles": (
        "preimage-oba-roles.json",
        "c8aeb0fffcd18e6dd22062e1122627334c025ca556999e70fd71fd4549b4ef11",
        "7a63fe4a550b04eaaff6df2db73c76a193bec0ab6f6becc8fb6025dcf2a5c8f8",
    ),
    "sources": (
        "preimage-sources.json",
        "9d26f0ad13ca7b4f939961b67e6c3255950aace85d4ff9bd8d78810bc6ff9e78",
        "eaa45d07be76585690901769f392246f1667669885692e78e8724c90444fda5f",
    ),
    "schema": (
        "preimage-rule-card.schema.json",
        "3bc4ea0f69b27f9401e368806a88e7572a2348b381d83e480e516b154816c2f8",
        "4e856e60d856796e9b96e40e6ce3af1c99f12a0d70e072391285dcc2466509d7",
    ),
}
CARD_PINS = {
    "sched-1": "cc4dee50416354bbbf3eb8b026bc6b45a64917a4f51e762a01bd192c0a2bd6d9",
    "sched-247": "aaf66d810532df20546a515519b1c2abcff2bd114f6f39e24a4db7d144b42712",
    "sched-motor-offhrs": "eae96bbe2d5858ed09f54ecc5f92bc16e059a908627421d5dafb3e23d99561bc",
    "short-cycle": "c644dd1aafd428ada5fc562796adfbe1fe134d1319f4dd035b96eac1d58f81f1",
}
IDS = {"openfdd." + slug for slug in CARD_PINS}


def canonical_sha(document):
    body = json.dumps(document, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(body.encode()).hexdigest()


def before_schedule(document, kind):
    """Reject every unreviewed mutation before projecting a historical proof."""
    filename, prior, admitted = PINS[kind]
    actual = canonical_sha(document)
    if actual == prior:
        return deepcopy(document)
    assert actual == admitted, f"Unreviewed schedule {kind} projection"
    preimage = json.loads((PREIMAGE / filename).read_bytes())
    assert canonical_sha(preimage) == prior
    return preimage


def preceding_cards(root, cards):
    """Preserve the old 112-card proof; admit only four individually pinned cards."""
    additions = [path for path in cards if json.loads(path.read_bytes())["id"] in IDS]
    if not additions:
        return cards
    assert len(additions) == len(CARD_PINS)
    for slug, expected in CARD_PINS.items():
        path = root / f"rules/openfdd/{slug}/card.yaml"
        assert path in additions and hashlib.sha256(path.read_bytes()).hexdigest() == expected
    return [path for path in cards if path not in additions]
