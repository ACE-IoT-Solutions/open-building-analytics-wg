"""NEW prospective state observation, never a historical124 policy restamp."""

from pathlib import Path
import os
import struct
import sys
import json
import hashlib


def callable_descriptor(value):
    cls = type(value)
    return {
        "type": cls.__module__ + "." + cls.__qualname__,
        "module": getattr(value, "__module__", None),
        "name": getattr(value, "__name__", None),
        "qualname": getattr(value, "__qualname__", None),
    }


def state():
    return {
        "integerLimit": sys.get_int_max_str_digits(),
        "recursionLimit": sys.getrecursionlimit(),
        "integerInfo": {
            "bitsPerDigit": sys.int_info.bits_per_digit,
            "sizeofDigit": sys.int_info.sizeof_digit,
            "defaultMaxStrDigits": sys.int_info.default_max_str_digits,
            "strDigitsCheckThreshold": sys.int_info.str_digits_check_threshold,
        },
    }


def observe(cap, modules):
    current = state()
    cap.opaque("post-import-raw-runtime-state", current)
    decoder = json._default_decoder
    table = json.decoder._CONSTANTS
    cap.opaque("post-import-raw-default-constants", table)
    # Live relationships are measured directly; cached floats in the pickle do
    # not independently prove object identity after reload.
    hooks = cap.relations(
        "post-import-live-hooks",
        lambda: {
            "parseIntBuiltin": decoder.parse_int is int,
            "parseFloatBuiltin": decoder.parse_float is float,
            "objectHookNone": decoder.object_hook is None,
            "objectPairsHookNone": decoder.object_pairs_hook is None,
            "constantHookName": getattr(decoder.parse_constant, "__name__", None),
            "constantHookBoundToModuleTable": getattr(decoder.parse_constant, "__self__", None)
            is table,
            "tableNaNIsModuleNaN": table["NaN"] is json.decoder.NaN,
            "strict": decoder.strict,
        },
    )
    value = {
        **current,
        "epoch": "NEW_PROSPECTIVE_SOURCE_JSON_COMPONENT40",
        "original124ActivePolicyObserved": False,
        "noPolicyBindingUntilRootReview": True,
        "defaultConstantsGraph": cap.graph(table),
        "constantBits": {k: struct.pack(">d", v).hex() for k, v in table.items()},
        "hooks": hooks,
        "factory": callable_descriptor(decoder.scan_once),
        "makeScanner": callable_descriptor(json.scanner.make_scanner),
        "parseConstant": callable_descriptor(decoder.parse_constant),
        "parseString": callable_descriptor(decoder.parse_string),
        "builtinModuleNames": list(sys.builtin_module_names),
        "versions": {
            "python": sys.version,
            "pandas": modules["pd"].__version__,
            "numpy": modules["np"].__version__,
        },
        "flags": repr(sys.flags),
        "xoptions": dict(sys._xoptions),
        "executable": sys.executable,
        "environment": {
            "expectedKeysActualValues": {k: os.environ.get(k) for k in modules["expectedEnv"]},
            "unexpectedValuesHashOnly": {
                k: {"bytes": len(v.encode()), "sha256": hashlib.sha256(v.encode()).hexdigest()}
                for k, v in os.environ.items()
                if k not in modules["expectedEnv"]
            },
        },
        "sysPath": list(sys.path),
        "numpyErrors": modules["np"].geterr(),
        "moduleOrigins": {
            k: str(Path(v.__file__).resolve())
            for k, v in modules.items()
            if getattr(v, "__file__", None)
        },
    }
    cap.event("post-import-context", value)
    required = {
        "parseIntBuiltin": True,
        "parseFloatBuiltin": True,
        "objectHookNone": True,
        "objectPairsHookNone": True,
        "constantHookName": "__getitem__",
        "constantHookBoundToModuleTable": True,
        "tableNaNIsModuleNaN": True,
        "strict": True,
    }
    if hooks != required:
        raise RuntimeError("HOLD: actual hook context differs from frozen conditional premise")
    return value
