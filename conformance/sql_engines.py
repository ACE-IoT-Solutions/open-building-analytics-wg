"""Database evidence required by the admitted SQL contracts; no rule evaluation."""


def required_engines(card):
    pipeline = card.get("pipeline", {})
    source = pipeline.get("profile", {}).get("id") == "openfdd-postgres-16b34032-v1"
    screening = pipeline.get("sourceScreening", {}).get(
        "id"
    ) == "openfdd-ahu-screening-postgres-16b34032-v1" and card["id"] in {
        "openfdd." + slug
        for slug in ("ahu-ducthi", "ahu-satdev", "ahu-simul", "cmd-1", "dmp-1", "vlv-1")
    }
    return {"postgres"} if source or screening else {"duckdb", "postgres"}


def supported(card, engine):
    if engine not in {"duckdb", "postgres"}:
        raise ValueError("Unknown SQL conformance engine")
    if engine in required_engines(card):
        return True
    # An excluded contract must still be valid. Unknown claims cannot silently skip
    # qualification, and the ordinary direct CLI retains its unsupported-engine refusal.
    from packages.sql.harness import source_profile, source_screening

    if source_profile.is_source(card):
        source_profile.validate(card)
    elif source_screening.matches(card):
        source_screening.validate(card)
    else:
        raise ValueError("Unrecognized engine-specific SQL contract")
    return False
