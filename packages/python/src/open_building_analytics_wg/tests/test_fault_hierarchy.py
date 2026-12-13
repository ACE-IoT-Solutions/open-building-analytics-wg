"""Tests for fault hierarchy and aggregation."""

import pandas as pd
from open_building_analytics_wg.models import FaultCondition
from open_building_analytics_wg.fault_hierarchy import FaultAggregator


def test_fault_aggregator_add_fault():
    """Test adding faults to the aggregator."""
    aggregator = FaultAggregator()

    fault = FaultCondition(
        timestamp="2024-01-01T12:00:00",
        rule_name="Test Rule",
        output_col="test_fault",
        severity="high",
        confidence=0.95,
        message="Test fault message",
        equipment_type="AHU",
        equipment_id="AHU-01",
    )

    aggregator.add_fault(fault, "AHU-01", "AHU")

    hierarchy = aggregator.get_equipment_faults("AHU-01", "AHU")
    assert hierarchy is not None
    assert hierarchy.total_faults == 1
    assert hierarchy.high_count == 1
    assert len(hierarchy.faults) == 1


def test_system_summary():
    """Test system-level fault summary."""
    aggregator = FaultAggregator()

    # Add faults for multiple equipment
    fault1 = FaultCondition(
        timestamp="2024-01-01T12:00:00",
        rule_name="Rule 1",
        output_col="fault1",
        severity="critical",
        confidence=0.95,
        message="Critical fault",
        equipment_type="AHU",
        equipment_id="AHU-01",
    )

    fault2 = FaultCondition(
        timestamp="2024-01-01T12:05:00",
        rule_name="Rule 2",
        output_col="fault2",
        severity="medium",
        confidence=0.85,
        message="Medium fault",
        equipment_type="VAV",
        equipment_id="VAV-101",
    )

    aggregator.add_fault(fault1, "AHU-01", "AHU")
    aggregator.add_fault(fault2, "VAV-101", "VAV")

    summary = aggregator.get_system_summary()

    assert summary.total_equipment == 2
    assert summary.equipment_with_faults == 2
    assert summary.total_faults == 2
    assert summary.critical_count == 1
    assert summary.medium_count == 1


def test_prioritized_faults():
    """Test getting prioritized faults."""
    aggregator = FaultAggregator()

    # Add faults with different severities
    faults_data = [
        ("low", 0.8),
        ("critical", 0.95),
        ("medium", 0.9),
        ("high", 0.85),
    ]

    for i, (severity, confidence) in enumerate(faults_data):
        fault = FaultCondition(
            timestamp=f"2024-01-01T12:{i:02d}:00",
            rule_name=f"Rule {i}",
            output_col=f"fault{i}",
            severity=severity,
            confidence=confidence,
            message=f"{severity} fault",
            equipment_type="AHU",
            equipment_id="AHU-01",
        )
        aggregator.add_fault(fault, "AHU-01", "AHU")

    prioritized = aggregator.get_prioritized_faults()

    # Critical should be first
    assert prioritized[0].severity == "critical"
    # Low should be last
    assert prioritized[-1].severity == "low"


def test_faults_from_dataframe():
    """Test adding faults from a DataFrame."""
    aggregator = FaultAggregator()

    timestamps = pd.date_range(start="2024-01-01", periods=10, freq="5min")
    data = pd.DataFrame(
        {"fault_flag": [0, 0, 1, 1, 1, 0, 0, 1, 1, 0]}, index=timestamps
    )

    aggregator.add_faults_from_dataframe(
        data_df=data,
        fault_column="fault_flag",
        rule_name="Test Rule",
        equipment_id="AHU-01",
        equipment_type="AHU",
        severity="high",
        message_template="Test fault detected",
    )

    hierarchy = aggregator.get_equipment_faults("AHU-01", "AHU")
    assert hierarchy is not None
    assert hierarchy.total_faults == 5  # 5 timestamps with fault_flag == 1
