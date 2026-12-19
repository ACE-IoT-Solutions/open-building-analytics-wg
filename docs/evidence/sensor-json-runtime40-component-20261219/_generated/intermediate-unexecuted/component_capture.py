"""Opaque first-return capture, then flat safe projections/live relations."""

from dataclasses import dataclass
from pathlib import Path
import json
import math
import pickle
import struct
import traceback
import warnings


@dataclass
class Returned:
    ok: bool
    value: object = None
    error: BaseException | None = None


class Capture:
    def __init__(self, root: Path, case_id: str):
        self.root = root
        self.case_id = case_id
        self.sequence = 0
        self.references = []
        self.labels = {}
        self.outcomes = []
        self.called_functions = []
        self.ledger = (root / "events.jsonl").open("x")

    def event(self, phase, value):
        self.ledger.write(
            json.dumps(
                {"caseId": self.case_id, "phase": phase, "actual": value},
                ensure_ascii=True,
                allow_nan=False,
            )
            + "\n"
        )
        self.ledger.flush()

    def anchor(self, value):
        address = id(value)
        if address not in self.labels:
            self.labels[address] = "object-" + str(len(self.references))
            self.references.append(value)  # Strong retention prevents address reuse.
        return self.labels[address]

    def graph(self, value):
        pending = [value]
        done = set()
        nodes = []
        while pending:
            item = pending.pop()
            label = self.anchor(item)
            if label in done:
                continue
            done.add(label)
            cls = type(item)
            node = {"object": label, "type": cls.__module__ + "." + cls.__qualname__}
            if item is None:
                node["kind"] = "None"
            elif cls is bool:
                node.update(kind="Boolean", value=item)
            elif cls is int:
                node.update(
                    kind="Integer",
                    hex=hex(item),
                    bitLength=item.bit_length(),
                    negative=item < 0,
                )
            elif cls is float:
                node.update(
                    kind="Float",
                    binary64Bits=struct.pack(">d", item).hex(),
                    isNaN=math.isnan(item),
                    isInfinite=math.isinf(item),
                )
            elif cls is str:
                node.update(kind="String", text=item, length=len(item))
            elif cls in (bytes, bytearray):
                node.update(kind="Bytes", hex=bytes(item).hex())
            elif cls in (list, tuple):
                node.update(kind="Sequence", items=[self.anchor(v) for v in item])
                pending.extend(reversed(item))
            elif cls is dict:
                pairs = list(item.items())
                node.update(
                    kind="Dictionary",
                    entries=[[self.anchor(k), self.anchor(v)] for k, v in pairs],
                )
                for k, v in reversed(pairs):
                    pending.extend((v, k))
            elif isinstance(item, BaseException):
                node.update(kind="Exception", args=self.anchor(item.args))
                pending.append(item.args)
            else:
                node["kind"] = "OpaqueTrustedObject"
            nodes.append(node)
        return {"root": self.anchor(value), "nodes": nodes}

    def opaque(self, stem, value):
        path = self.root / (stem + ".pickle")
        try:
            with path.open("xb") as stream:
                pickle.dump(value, stream, protocol=5)
                stream.flush()
        except BaseException as error:
            # No result projection/expectation has run. Stop: do not substitute
            # repr/JSON for a failed opaque capture or retry the target call.
            (self.root / "OPAQUE-CAPTURE-HOLD.txt").write_text(
                type(error).__module__ + "." + type(error).__name__
            )
            raise

    def call(self, stage, fn, *args, **kwargs):
        self.sequence += 1
        stem = f"{self.sequence:02}-{stage}"
        with warnings.catch_warnings(record=True) as observed:
            try:
                result = Returned(True, fn(*args, **kwargs))
            except BaseException as error:
                result = Returned(False, error=error)
        # No graph, identity, stringification or comparison precedes raw save.
        self.opaque(
            stem,
            {
                "ok": result.ok,
                "value": result.value if result.ok else result.error,
                "warnings": list(observed),
            },
        )
        if not result.ok:
            # Exception pickle preserves args, not the live traceback. Save the
            # original stack AFTER opaque capture and BEFORE projections. Frame
            # formatting has no locals or exception value/decimal conversion.
            # A diagnostic failure propagates; never retry the target or use repr.
            with (self.root / (stem + ".traceback.txt")).open("x") as stream:
                stream.write(
                    "Original target traceback (frames and class; args in opaque capture):\n"
                )
                stream.writelines(traceback.format_tb(result.error.__traceback__))
                stream.write(
                    type(result.error).__module__
                    + "."
                    + type(result.error).__qualname__
                    + "\n"
                )
                stream.flush()
        self.outcomes.append((stage, result))
        function = {
            "module": getattr(fn, "__module__", None),
            "name": getattr(fn, "__name__", None),
        }
        self.called_functions.append(function)
        projected = {
            "ok": result.ok,
            "opaque": stem + ".pickle",
            "function": function,
            "objectGraph": self.graph(result.value if result.ok else result.error),
            "warnings": [
                {
                    "category": w.category.__module__ + "." + w.category.__name__,
                    "message": str(w.message),
                    "filename": w.filename,
                    "lineno": w.lineno,
                }
                for w in observed
            ],
        }
        if not result.ok:
            projected["exception"] = {
                "sourceType": type(result.error).__module__
                + "."
                + type(result.error).__name__,
                "message": str(result.error),
            }
            for name in ("msg", "pos", "lineno", "colno", "start", "end", "reason"):
                if hasattr(result.error, name):
                    projected["exception"][name] = getattr(result.error, name)
        self.event(stage, projected)
        return result

    def relations(self, stage, fn):
        # Direct live `is`/equality predicates, AFTER opaque return capture.
        # Pickle float memoization is never treated as identity evidence.
        try:
            value = fn()
        except BaseException as error:
            self.opaque(stage + "-observation-error", error)
            raise
        self.event(stage, value)
        return value

    def close(self):
        self.ledger.close()
