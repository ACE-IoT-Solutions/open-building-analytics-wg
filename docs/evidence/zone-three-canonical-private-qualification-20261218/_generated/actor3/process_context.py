"""Relevant inherited process context; never record unrelated secret environment values."""

import os

PREFIXES = (
    "OMP_",
    "OPENBLAS_",
    "MKL_",
    "BLIS_",
    "VECLIB_",
    "NUMEXPR_",
    "NPY_",
    "PANDAS_",
    "ARROW_",
    "LC_",
    "DYLD_",
    "LD_",
    "MALLOC_",
)
KEYS = frozenset(
    (
        "TZ",
        "PYTHONTZPATH",
        "LANG",
        "PATH",
        "PYTHONPATH",
        "PYTHONHOME",
        "PYTHONUSERBASE",
        "PYTHONNOUSERSITE",
        "PYTHONSAFEPATH",
        "PYTHONPYCACHEPREFIX",
        "PYTHONDONTWRITEBYTECODE",
    )
)


def context():
    return dict(
        cwd=os.getcwd(),
        environment={
            k: v for k, v in sorted(os.environ.items()) if k in KEYS or k.startswith(PREFIXES)
        },
        scope="Other inherited environment values deliberately unrecorded; no secret values requested.",
    )
