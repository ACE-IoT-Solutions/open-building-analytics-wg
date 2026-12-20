"""Exact twelve-rule SQL schema images; unknown mutations remain visible."""

from copy import deepcopy
import gzip
import hashlib
import json
from pathlib import Path

from scripts.source_sql_custody import PLAN, safe_file

BEFORE = "2fb1e38212ea69d99fdfe5e312a523f64f680b97f80378c30b8efefb36f457b3"
AFTER = "25ca48174a28174119f32d3b2dd92f4ecbab9455c641617cbddc526776390567"
IMAGES = {
    "before": ("68128d8be0b3fc657cc6134ce4356b71947055e232deea51422f4b65db3d4eac", BEFORE),
    "proposed": ("117410a0b8ba6901890b4bc1b134dde8cd98245c3d48bc1536dde120d6facb08", AFTER),
}


def canonical(document):
    return hashlib.sha256(
        json.dumps(document, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()
    ).hexdigest()


def image(root, name):
    expected, semantic = IMAGES[name]
    raw = safe_file(root, PLAN / ("schema-" + name + ".json.gz"))
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError("Source SQL complete schema witness differs")
    document = json.loads(gzip.decompress(raw))
    if canonical(document) != semantic:
        raise ValueError("Source SQL schema image identity differs")
    return document


def proposed_schema(document, root=None):
    if canonical(document) != BEFORE:
        raise ValueError("Source SQL requires its exact complete pre-schema")
    repository = Path(root) if root is not None else Path(__file__).resolve().parents[1]
    return image(repository, "proposed")


def before_source_sql_schema(document, root=None):
    """Peel only the exact reviewed whole schema; no partial-pattern matching."""
    if canonical(document) != AFTER:
        return deepcopy(document)
    repository = Path(root) if root is not None else Path(__file__).resolve().parents[1]
    return image(repository, "before")


def metadata_phase(root):
    """The twelve exact card bodies and complete schema must change together."""
    from scripts.source_sql_custody import card_phase
    from scripts.utility_si_schema import before_utility_si_schema

    phase = card_phase(root)
    current = json.loads(safe_file(root, "spec/rule-card.schema.json"))
    current = before_utility_si_schema(current)
    wanted = BEFORE if phase == "before" else AFTER
    if canonical(current) != wanted:
        raise ValueError("Source SQL card/schema admission phases differ")
    return phase
