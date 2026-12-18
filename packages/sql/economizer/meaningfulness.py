"""Proposed explicit binding clarification; canonical normative recut remains Root-owned."""

WHITE_SPACE_25 = frozenset(
    (
        9,
        10,
        11,
        12,
        13,
        32,
        133,
        160,
        5760,
        8192,
        8193,
        8194,
        8195,
        8196,
        8197,
        8198,
        8199,
        8200,
        8201,
        8202,
        8232,
        8233,
        8239,
        8287,
        12288,
    )
)


def meaningful(value):
    # Identity is untouched. Lone units, NUL and C0 separators are content, not whitespace.
    return type(value) is str and any(ord(point) not in WHITE_SPACE_25 for point in value)
