"""Scalar witnesses for the explicitly pinned PostgreSQL 17.12 profile.

Algorithmic source witness: PostgreSQL float.c 380..507 (PostgreSQL License).
No database, renderer, or rule evaluator is invoked.
"""

import ctypes
import errno
import locale
import math
from typing import cast

# Darwin and Linux expose POSIX locale_t and strtod_l. Each parser call uses a
# private C LC_NUMERIC object; neither the process nor caller thread locale changes.
LIBC = ctypes.CDLL(None, use_errno=True)
NEWLOCALE = LIBC.newlocale
NEWLOCALE.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_void_p]
NEWLOCALE.restype = ctypes.c_void_p
C_LOCALE = NEWLOCALE(1 << locale.LC_NUMERIC, b"C", None)
if not C_LOCALE:
    raise RuntimeError("Cannot allocate private C numeric locale")
STRTOD = LIBC.strtod_l
STRTOD.argtypes = [ctypes.c_char_p, ctypes.POINTER(ctypes.c_char_p), ctypes.c_void_p]
STRTOD.restype = ctypes.c_double
ASCII_SPACE = b" \t\r\n\v\f"


def try_double(text):
    data = text.encode("utf-8")
    if b"\x00" in data:
        return None
    buf = ctypes.create_string_buffer(data)
    end = ctypes.c_char_p()
    ctypes.set_errno(0)
    v = STRTOD(ctypes.cast(buf, ctypes.c_char_p), ctypes.byref(end), C_LOCALE)
    code = ctypes.get_errno()
    offset = cast(int, ctypes.cast(end, ctypes.c_void_p).value) - ctypes.addressof(buf)
    if offset == 0 or code:
        s = data.lstrip(ASCII_SPACE)
        lower = s.lower()
        named = [
            (b"nan", math.nan),
            (b"infinity", math.inf),
            (b"+infinity", math.inf),
            (b"-infinity", -math.inf),
            (b"inf", math.inf),
            (b"+inf", math.inf),
            (b"-inf", -math.inf),
        ]
        for prefix, value in named:
            if lower.startswith(prefix):
                v = value
                offset = len(data) - len(s) + len(prefix)
                break
        else:
            if code != errno.ERANGE or v == 0 or math.isinf(v):
                return None
    if data[offset:].strip(ASCII_SPACE):
        return None
    return v
