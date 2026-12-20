"""Keep complete named campaigns scoped to their own rule and authority inputs."""

import hashlib
import json

from conformance.evidence_inputs import digest_inputs, rule_digest


def scoped_profile_digest(root, language, profile, paths):
    from conformance.profiles import membership

    manifest, _ = membership(root, profile)
    ids = {r["ruleId"] for r in manifest["cases"]}
    cards = []
    own = []
    for path in (root / "rules").rglob("card.yaml"):
        card = json.loads(path.read_bytes())
        if card["id"] in ids:
            own.append((card["id"], rule_digest(root, path, language, profile)))
            cards.append(card)
    if {rule for rule, _ in own} != ids:
        raise ValueError("Named profile rule membership is missing")
    authority = digest_inputs(
        root,
        paths,
        language=language,
        profile=profile,
        cards=cards,
    )
    return hashlib.sha256(
        json.dumps([authority, sorted(own)], separators=(",", ":")).encode()
    ).hexdigest()
