"""Source-profile vector duration conversion through its native pandas method.

Original16b base._eligible_hold_seconds and confirm_fault invoke the actual
Series.dt.total_seconds() intrinsic. The separate primary UNLINKED integer
replica/guards are not the Source-profile operation and are not used here.
"""


def series_seconds(values):
    """Preserve the Source method's rounding, dtype handling and natural errors."""
    return values.dt.total_seconds()
