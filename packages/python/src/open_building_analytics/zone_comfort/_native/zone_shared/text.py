"""Source-profile metadata formatting; preserve ordinary Python errors/limits.

The primary sensor-sweep helpers own a broader integer formatter. This private
Source-unit adapter follows original16b str/repr call sites instead. No integer
digit limit, recursion policy or process-global setting is changed.
"""


def source_repr(value, active=None):
    """Source-native Python representation, including natural error behavior."""
    return repr(value)


def source_text(value):
    """Source-native Python string conversion, without normalization or fallback."""
    return str(value)
