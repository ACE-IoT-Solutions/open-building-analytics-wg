"""
Fault hierarchy and rollup system for building analytics.

This module provides utilities for aggregating and organizing fault detection
results across equipment hierarchies, enabling system-level analysis.
"""

import pandas as pd
from typing import Optional
from .models import FaultCondition, FaultHierarchy, SystemFaultSummary


class FaultAggregator:
    """Aggregates and organizes fault detection results."""

    def __init__(self):
        """Initialize the fault aggregator."""
        self.equipment_faults: dict[str, FaultHierarchy] = {}

    def add_fault(
        self,
        fault: FaultCondition,
        equipment_id: str,
        equipment_type: str,
        related_equipment: Optional[list[str]] = None,
    ) -> None:
        """
        Add a detected fault to the aggregation.

        Args:
            fault: The fault condition detected
            equipment_id: Identifier for the equipment with the fault
            equipment_type: Type of equipment (AHU, VAV, etc.)
            related_equipment: List of related equipment IDs (e.g., VAVs fed by an AHU)
        """
        key = f"{equipment_type}:{equipment_id}"

        if key not in self.equipment_faults:
            self.equipment_faults[key] = FaultHierarchy(
                equipment_type=equipment_type,
                equipment_id=equipment_id,
                related_equipment=related_equipment or [],
            )

        hierarchy = self.equipment_faults[key]
        hierarchy.faults.append(fault)
        hierarchy.total_faults += 1

        # Increment severity counters
        severity = fault.severity.lower()
        if severity == "critical":
            hierarchy.critical_count += 1
        elif severity == "high":
            hierarchy.high_count += 1
        elif severity == "medium":
            hierarchy.medium_count += 1
        elif severity == "low":
            hierarchy.low_count += 1

    def add_faults_from_dataframe(
        self,
        data_df: pd.DataFrame,
        fault_column: str,
        rule_name: str,
        equipment_id: str,
        equipment_type: str,
        severity: str,
        message_template: str,
        related_equipment: Optional[list[str]] = None,
        confidence: float = 1.0,
    ) -> None:
        """
        Add faults from a DataFrame output by a rule.

        Args:
            data_df: DataFrame with fault detection results
            fault_column: Name of the column containing fault flags (1 = fault, 0 = no fault)
            rule_name: Name of the rule that generated these results
            equipment_id: Identifier for the equipment
            equipment_type: Type of equipment
            severity: Severity level for detected faults
            message_template: Template for fault messages
            related_equipment: List of related equipment IDs
            confidence: Confidence score for the fault detection
        """
        if fault_column not in data_df.columns:
            return

        # Find all timestamps where a fault was detected
        fault_rows = data_df[data_df[fault_column] == 1]

        for idx, row in fault_rows.iterrows():
            # Create timestamp (assumes index is DatetimeIndex or has a timestamp column)
            if hasattr(idx, "isoformat"):
                timestamp = idx.isoformat()
            elif "timestamp" in row:
                timestamp = pd.to_datetime(row["timestamp"]).isoformat()
            else:
                timestamp = str(idx)

            fault = FaultCondition(
                timestamp=timestamp,
                rule_name=rule_name,
                output_col=fault_column,
                severity=severity,
                confidence=confidence,
                message=message_template,
                equipment_type=equipment_type,
                equipment_id=equipment_id,
            )

            self.add_fault(fault, equipment_id, equipment_type, related_equipment)

    def get_equipment_faults(
        self, equipment_id: str, equipment_type: str
    ) -> Optional[FaultHierarchy]:
        """
        Get fault hierarchy for a specific piece of equipment.

        Args:
            equipment_id: Equipment identifier
            equipment_type: Equipment type

        Returns:
            FaultHierarchy for the equipment, or None if no faults detected
        """
        key = f"{equipment_type}:{equipment_id}"
        return self.equipment_faults.get(key)

    def get_system_summary(self) -> SystemFaultSummary:
        """
        Get a system-level summary of all faults.

        Returns:
            SystemFaultSummary aggregating all equipment faults
        """
        summary = SystemFaultSummary(
            total_equipment=len(self.equipment_faults),
            equipment_with_faults=len(self.equipment_faults),
        )

        for hierarchy in self.equipment_faults.values():
            summary.total_faults += hierarchy.total_faults
            summary.critical_count += hierarchy.critical_count
            summary.high_count += hierarchy.high_count
            summary.medium_count += hierarchy.medium_count
            summary.low_count += hierarchy.low_count
            summary.equipment_faults.append(hierarchy)

        return summary

    def get_prioritized_faults(
        self, limit: Optional[int] = None
    ) -> list[FaultCondition]:
        """
        Get all faults sorted by priority (severity and confidence).

        Args:
            limit: Maximum number of faults to return

        Returns:
            List of faults sorted by priority
        """
        all_faults = []
        for hierarchy in self.equipment_faults.values():
            all_faults.extend(hierarchy.faults)

        # Define severity priority
        severity_priority = {"critical": 0, "high": 1, "medium": 2, "low": 3}

        # Sort by severity (ascending) then confidence (descending)
        sorted_faults = sorted(
            all_faults,
            key=lambda f: (severity_priority.get(f.severity.lower(), 4), -f.confidence),
        )

        if limit:
            return sorted_faults[:limit]
        return sorted_faults

    def clear(self) -> None:
        """Clear all fault data."""
        self.equipment_faults.clear()

    def get_faults_by_equipment_type(self, equipment_type: str) -> list[FaultHierarchy]:
        """
        Get all faults for a specific equipment type.

        Args:
            equipment_type: Equipment type to filter by

        Returns:
            List of FaultHierarchy objects for the equipment type
        """
        return [
            hierarchy
            for hierarchy in self.equipment_faults.values()
            if hierarchy.equipment_type == equipment_type
        ]

    def get_root_cause_candidates(
        self, equipment_id: str, equipment_type: str
    ) -> list[str]:
        """
        Identify potential root causes for faults in related equipment.

        For example, if multiple VAVs served by an AHU have faults, the AHU
        may be the root cause.

        Args:
            equipment_id: Equipment identifier
            equipment_type: Equipment type

        Returns:
            List of equipment IDs that may be root causes
        """
        candidates = []

        # Look for equipment that feeds this equipment (upstream causes)
        # This is a simplified implementation - a full version would use
        # Brick schema relationships to traverse the equipment graph
        if equipment_type == "VAV":
            # Check if the AHU serving this VAV has faults
            for hierarchy in self.equipment_faults.values():
                if hierarchy.equipment_type == "AHU":
                    if equipment_id in hierarchy.related_equipment:
                        candidates.append(
                            f"{hierarchy.equipment_type}:{hierarchy.equipment_id}"
                        )

        return candidates
