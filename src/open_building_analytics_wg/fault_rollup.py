"""
Fault hierarchy rollup logic to prevent alarm overwhelming.

Aggregates individual fault detections into equipment-level and system-level summaries.
Implements cross-system suppression for water-side → air-side fault cascades.
"""

from typing import List, Dict, Set
from .models import FaultCondition, FaultHierarchy, SystemFaultSummary


def categorize_severity(fault_value: int, rule_severity: str = "medium") -> str:
    """
    Categorize fault severity.

    Parameters:
    -----------
    fault_value : int
        Fault detection value (0 or 1)
    rule_severity : str
        Default severity from rule definition

    Returns:
    --------
    str
        Severity level (low, medium, high, critical)
    """
    if fault_value == 0:
        return "low"
    return rule_severity


def create_fault_condition(
    timestamp: str,
    rule_name: str,
    output_col: str,
    fault_value: int,
    severity: str,
    equipment_type: str = None,
    equipment_id: str = None,
    confidence: float = 1.0,
) -> FaultCondition:
    """
    Create a FaultCondition object from detection results.

    Parameters:
    -----------
    timestamp : str
        ISO timestamp when fault was detected
    rule_name : str
        Name of the rule that detected the fault
    output_col : str
        Output column name
    fault_value : int
        Fault detection value (0 or 1)
    severity : str
        Fault severity level
    equipment_type : str, optional
        Type of equipment
    equipment_id : str, optional
        Equipment identifier
    confidence : float, optional
        Confidence score (0.0 to 1.0)

    Returns:
    --------
    FaultCondition
        Structured fault condition object
    """
    message = (
        f"Fault detected by {rule_name}" if fault_value == 1 else "No fault detected"
    )

    return FaultCondition(
        timestamp=timestamp,
        rule_name=rule_name,
        output_col=output_col,
        severity=severity,
        confidence=confidence,
        message=message,
        equipment_type=equipment_type,
        equipment_id=equipment_id,
    )


def rollup_equipment_faults(
    faults: List[FaultCondition],
    equipment_type: str,
    equipment_id: str,
    related_equipment: List[str] = None,
) -> FaultHierarchy:
    """
    Roll up faults for a single piece of equipment.

    Parameters:
    -----------
    faults : List[FaultCondition]
        List of fault conditions for this equipment
    equipment_type : str
        Type of equipment (AHU, VAV, etc.)
    equipment_id : str
        Equipment identifier
    related_equipment : List[str], optional
        IDs of related equipment

    Returns:
    --------
    FaultHierarchy
        Aggregated fault hierarchy for the equipment
    """
    if related_equipment is None:
        related_equipment = []

    # Count faults by severity
    critical_count = sum(1 for f in faults if f.severity == "critical")
    high_count = sum(1 for f in faults if f.severity == "high")
    medium_count = sum(1 for f in faults if f.severity == "medium")
    low_count = sum(1 for f in faults if f.severity == "low")

    return FaultHierarchy(
        equipment_type=equipment_type,
        equipment_id=equipment_id,
        total_faults=len(faults),
        critical_count=critical_count,
        high_count=high_count,
        medium_count=medium_count,
        low_count=low_count,
        faults=faults,
        related_equipment=related_equipment,
    )


def rollup_system_faults(equipment_faults: List[FaultHierarchy]) -> SystemFaultSummary:
    """
    Roll up faults across all equipment in the system.

    Parameters:
    -----------
    equipment_faults : List[FaultHierarchy]
        List of fault hierarchies for all equipment

    Returns:
    --------
    SystemFaultSummary
        System-level fault summary
    """
    total_equipment = len(equipment_faults)
    equipment_with_faults = sum(1 for eq in equipment_faults if eq.total_faults > 0)

    total_faults = sum(eq.total_faults for eq in equipment_faults)
    critical_count = sum(eq.critical_count for eq in equipment_faults)
    high_count = sum(eq.high_count for eq in equipment_faults)
    medium_count = sum(eq.medium_count for eq in equipment_faults)
    low_count = sum(eq.low_count for eq in equipment_faults)

    return SystemFaultSummary(
        total_equipment=total_equipment,
        equipment_with_faults=equipment_with_faults,
        total_faults=total_faults,
        critical_count=critical_count,
        high_count=high_count,
        medium_count=medium_count,
        low_count=low_count,
        equipment_faults=equipment_faults,
    )


def identify_suppressible_faults_by_metadata(
    equipment_faults: List[FaultHierarchy],
    fault_metadata_registry: Dict[str, Dict] = None,
) -> Set[str]:
    """
    Identify which fault codes should be suppressed based on rule metadata.

    Uses the 'can_suppress' lists from fault metadata to determine which downstream
    faults should be hidden when upstream faults are active.

    Parameters:
    -----------
    equipment_faults : List[FaultHierarchy]
        List of fault hierarchies for all equipment
    fault_metadata_registry : Dict[str, Dict], optional
        Registry mapping rule names to their fault metadata
        e.g., {"Cooling Tower Fan Failure": {"fault_code": "COOLING_TOWER_FAN_FAILURE",
                                              "can_suppress": ["CHILLER_HIGH_CONDENSER_PRESSURE", ...]}}

    Returns:
    --------
    Set[str]
        Set of fault codes (rule names) that should be suppressed
    """
    if fault_metadata_registry is None:
        return set()

    suppressible_fault_codes = set()

    # Identify active faults that can suppress others
    for eq in equipment_faults:
        for fault in eq.faults:
            if fault.severity in ["critical", "high"]:
                # Look up this fault's metadata
                fault_meta = fault_metadata_registry.get(fault.rule_name)
                if fault_meta and "can_suppress" in fault_meta:
                    # Add all fault codes this fault can suppress
                    suppressible_fault_codes.update(fault_meta["can_suppress"])

    return suppressible_fault_codes


def identify_thermal_chain_suppressions(
    equipment_faults: List[FaultHierarchy],
    thermal_dependency_chains: Dict[str, List[str]] = None,
) -> Set[str]:
    """
    Identify equipment IDs that should be suppressed due to thermal dependency chains.

    Water-side faults create cascading failures through thermal chains:
    Cooling_Tower → Chiller → CHW_Pump → AHU_Cooling_Coil → VAV

    Parameters:
    -----------
    equipment_faults : List[FaultHierarchy]
        List of fault hierarchies for all equipment
    thermal_dependency_chains : Dict[str, List[str]], optional
        Dictionary mapping equipment IDs to their thermal dependency chain
        e.g., {"CT-1": ["CHILLER-1", "AHU-1", "AHU-2", "VAV-101", "VAV-102", ...]}

    Returns:
    --------
    Set[str]
        Set of equipment IDs that should be suppressed due to upstream thermal faults
    """
    if thermal_dependency_chains is None:
        return set()

    suppressed_equipment_ids = set()

    # Identify water-side equipment with critical/high faults
    waterside_equipment_types = {"Cooling_Tower", "Chiller", "Pump", "Boiler"}

    for eq in equipment_faults:
        # Check if this is water-side equipment with significant faults
        if eq.equipment_type in waterside_equipment_types and (
            eq.critical_count > 0 or eq.high_count > 0
        ):
            # Suppress all equipment in this thermal chain
            if eq.equipment_id in thermal_dependency_chains:
                suppressed_equipment_ids.update(
                    thermal_dependency_chains[eq.equipment_id]
                )

    return suppressed_equipment_ids


def identify_root_cause_faults(
    equipment_faults: List[FaultHierarchy],
    equipment_relationships: Dict[str, List[str]] = None,
    thermal_dependency_chains: Dict[str, List[str]] = None,
    fault_metadata_registry: Dict[str, Dict] = None,
) -> List[FaultCondition]:
    """
    Identify root cause faults to prevent alarm overwhelming.

    Implements three suppression strategies:
    1. Direct equipment relationships (AHU → VAVs)
    2. Thermal dependency chains (Cooling Tower → Chiller → AHUs → VAVs)
    3. Metadata-driven suppression (fault-specific can_suppress lists)

    For example, if an AHU has low static pressure and all downstream VAVs
    report low airflow, only report the AHU fault (root cause).

    More critically, if a cooling tower fan fails, this can suppress 200+
    downstream air-side alarms (chiller, AHUs, VAVs).

    Parameters:
    -----------
    equipment_faults : List[FaultHierarchy]
        List of fault hierarchies for all equipment
    equipment_relationships : Dict[str, List[str]], optional
        Dictionary mapping equipment IDs to their downstream equipment
        e.g., {"AHU-1": ["VAV-101", "VAV-102", "VAV-103"]}
    thermal_dependency_chains : Dict[str, List[str]], optional
        Dictionary mapping equipment IDs to thermal dependency chains
        e.g., {"CT-1": ["CHILLER-1", "AHU-1", "VAV-101", ...]}
    fault_metadata_registry : Dict[str, Dict], optional
        Registry of fault metadata with can_suppress lists

    Returns:
    --------
    List[FaultCondition]
        Filtered list of root cause faults
    """
    if (
        equipment_relationships is None
        and thermal_dependency_chains is None
        and fault_metadata_registry is None
    ):
        # Without any suppression data, return all faults
        all_faults = []
        for eq in equipment_faults:
            all_faults.extend(eq.faults)
        return all_faults

    root_cause_faults = []
    suppressed_equipment = set()
    suppressed_fault_codes = set()

    # Strategy 1: Thermal chain suppression (water-side → air-side)
    # This is the HIGHEST priority suppression (prevents 200+ cascading alarms)
    if thermal_dependency_chains:
        thermal_suppressed = identify_thermal_chain_suppressions(
            equipment_faults, thermal_dependency_chains
        )
        suppressed_equipment.update(thermal_suppressed)

    # Strategy 2: Metadata-driven suppression (fault-specific can_suppress lists)
    if fault_metadata_registry:
        code_suppressed = identify_suppressible_faults_by_metadata(
            equipment_faults, fault_metadata_registry
        )
        suppressed_fault_codes.update(code_suppressed)

    # Strategy 3: Direct equipment relationship suppression (classic hierarchy)
    if equipment_relationships:
        # First pass: identify equipment with critical/high severity faults
        upstream_equipment_with_faults = {}
        for eq in equipment_faults:
            if eq.critical_count > 0 or eq.high_count > 0:
                upstream_equipment_with_faults[eq.equipment_id] = eq

        # Second pass: suppress downstream faults if upstream has faults
        for eq_id, downstream_list in equipment_relationships.items():
            if eq_id in upstream_equipment_with_faults:
                # This equipment has faults, suppress its downstream equipment
                suppressed_equipment.update(downstream_list)

    # Build final list of root cause faults
    for eq in equipment_faults:
        # Skip if equipment is suppressed by thermal chain or direct relationship
        if eq.equipment_id in suppressed_equipment:
            continue

        # Add faults, but filter out those suppressed by metadata
        for fault in eq.faults:
            # Check if this specific fault code is suppressed
            if fault.rule_name not in suppressed_fault_codes:
                root_cause_faults.append(fault)

    return root_cause_faults


def generate_fault_report(
    system_summary: SystemFaultSummary, include_all_faults: bool = False
) -> str:
    """
    Generate a human-readable fault report.

    Parameters:
    -----------
    system_summary : SystemFaultSummary
        System-level fault summary
    include_all_faults : bool, optional
        Whether to include all individual faults in the report

    Returns:
    --------
    str
        Formatted fault report
    """
    report = []
    report.append("=" * 80)
    report.append("BUILDING FAULT DETECTION SUMMARY")
    report.append("=" * 80)
    report.append("")
    report.append(f"Total Equipment Monitored: {system_summary.total_equipment}")
    report.append(
        f"Equipment with Active Faults: {system_summary.equipment_with_faults}"
    )
    report.append(f"Total Active Faults: {system_summary.total_faults}")
    report.append("")
    report.append("Fault Severity Breakdown:")
    report.append(f"  Critical: {system_summary.critical_count}")
    report.append(f"  High:     {system_summary.high_count}")
    report.append(f"  Medium:   {system_summary.medium_count}")
    report.append(f"  Low:      {system_summary.low_count}")
    report.append("")

    if system_summary.total_faults == 0:
        report.append("No active faults detected. System operating normally.")
        report.append("=" * 80)
        return "\n".join(report)

    report.append("Equipment Fault Summary:")
    report.append("-" * 80)

    for eq_faults in system_summary.equipment_faults:
        if eq_faults.total_faults > 0:
            report.append(f"\n{eq_faults.equipment_type}: {eq_faults.equipment_id}")
            report.append(f"  Total Faults: {eq_faults.total_faults}")
            report.append(
                f"  Severity: Critical={eq_faults.critical_count}, "
                f"High={eq_faults.high_count}, "
                f"Medium={eq_faults.medium_count}, "
                f"Low={eq_faults.low_count}"
            )

            if include_all_faults:
                for fault in eq_faults.faults:
                    report.append(f"    - [{fault.severity.upper()}] {fault.rule_name}")
                    report.append(f"      {fault.message}")
                    report.append(f"      Confidence: {fault.confidence:.2%}")

    report.append("")
    report.append("=" * 80)

    return "\n".join(report)
