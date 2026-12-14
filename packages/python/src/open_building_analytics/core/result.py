"""Portable rule result with series and duration summary."""

from dataclasses import asdict, dataclass, field


@dataclass
class RuleResult:
    raw: list[bool | None]
    confirmed: list[bool | None]
    summary: dict[str, str | float | None]
    diagnostics: dict[str, list[float | None]] = field(default_factory=dict)
    timeline: dict[str, list] = field(default_factory=dict)

    profileId: str | None = None
    sourceSummary: dict | None = None
    sourceExecution: dict | None = None

    def as_dict(self) -> dict:
        result = asdict(self)
        if self.profileId is None:
            for key in ("profileId", "sourceSummary", "sourceExecution"):
                result.pop(key)
        return result
