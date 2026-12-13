"""Assessment status precedence, independent of a rule's predicate."""


def assessment_status(has_rows, proofs, active, covered, fault, coverage_floor):
    if not has_rows:
        return "not_assessed", "no_data", fault
    if all(proof is False for proof in proofs):
        return "not_applicable", "equipment_off", fault
    if not active:
        return "not_assessed", "no_active_time", fault
    if not covered:
        return "not_assessed", "no_coverage", fault
    if covered / active < coverage_floor:
        return "not_assessed", "insufficient_coverage", 0.0
    return ("fault" if fault > 0 else "pass"), None, fault
