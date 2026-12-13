"""Mode-change suppression and a bounded commissioning test interval."""


def commissioning_active(now: float, started_at: float, duration: float) -> bool:
    """The test interval is left-closed and right-open; -1 disables it."""
    return started_at >= 0 and started_at <= now < started_at + duration


def mode_change_suppressed(now: float, changed_at: float, duration: float) -> bool:
    """Suppress until the configured duration after any served group's latest change."""
    return now - changed_at < duration
