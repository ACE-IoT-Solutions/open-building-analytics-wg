"""Durable opaque observations; never imports the scientific stack."""

import hashlib
import json
import os
import pickle
import traceback
import warnings
from pathlib import Path


def durable(path, data):
    with Path(path).open("xb") as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())
    directory = os.open(str(Path(path).parent), os.O_RDONLY)
    try:
        os.fsync(directory)
    finally:
        os.close(directory)


def document(path, value):
    durable(path, (json.dumps(value, indent=2, ensure_ascii=True) + "\n").encode())


def observe(out, name, primitive, call):
    """Capture args before constructors, then full opaque actual/error before projection."""
    document(out / (name + ".constructor-arguments.json"), primitive)
    actual = None
    error = None
    with warnings.catch_warnings(record=True) as recorded:
        warnings.simplefilter("always")
        try:
            actual = call()
        except BaseException as exc:
            error = exc
            trace = traceback.format_exc()
        payload = dict(actual=actual, error=error, warnings=list(recorded))
        durable(out / (name + ".opaque.pickle"), pickle.dumps(payload, protocol=5))
        document(
            out / (name + ".error-warnings.json"),
            dict(
                error=None
                if error is None
                else dict(type=type(error).__qualname__, text=str(error), traceback=trace),
                warnings=[
                    dict(
                        category=w.category.__qualname__,
                        message=str(w.message),
                        filename=w.filename,
                        lineno=w.lineno,
                    )
                    for w in recorded
                ],
            ),
        )
    if error is not None:
        raise error
    return actual


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()
