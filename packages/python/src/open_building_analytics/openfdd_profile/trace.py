"""Execution-local operand provenance; never a second evaluator."""


class TraceRow(dict[str, float | None]):
    def __init__(self, row: dict[str, float | None]):
        super().__init__(row)
        self.operands: dict[str, tuple[float, str]] = {}

    def source_coalesce(self, name: str, value: float | None) -> float:
        effective = 0.0 if value is None else value
        self.operands[name] = (effective, "source_fallback" if value is None else "admitted")
        return effective
