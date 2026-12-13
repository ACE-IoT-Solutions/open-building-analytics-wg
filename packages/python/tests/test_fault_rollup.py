"""Tests for fault hierarchy rollup logic."""

from open_building_analytics_wg.models import FaultCondition, SystemFaultSummary
from open_building_analytics_wg.fault_rollup import (
    categorize_severity,
    create_fault_condition,
    rollup_equipment_faults,
    rollup_system_faults,
    identify_root_cause_faults,
    generate_fault_report,
)


class TestCategorizeSeverity:
    """Tests for severity categorization."""

    def test_no_fault_returns_low(self):
        """Test that no fault returns low severity."""
        severity = categorize_severity(0, "high")
        assert severity == "low"

    def test_fault_returns_rule_severity(self):
        """Test that detected fault returns rule severity."""
        assert categorize_severity(1, "critical") == "critical"
        assert categorize_severity(1, "high") == "high"
        assert categorize_severity(1, "medium") == "medium"


class TestCreateFaultCondition:
    """Tests for fault condition creation."""

    def test_create_fault_condition_with_fault(self):
        """Test creating fault condition when fault is detected."""
        fault = create_fault_condition(
            timestamp="2024-01-01T12:00:00Z",
            rule_name="Test Rule",
            output_col="test_output",
            fault_value=1,
            severity="high",
            equipment_type="AHU",
            equipment_id="AHU-01",
            confidence=0.95,
        )

        assert fault.rule_name == "Test Rule"
        assert fault.severity == "high"
        assert fault.confidence == 0.95
        assert fault.equipment_type == "AHU"
        assert fault.equipment_id == "AHU-01"
        assert "Fault detected" in fault.message

    def test_create_fault_condition_no_fault(self):
        """Test creating fault condition when no fault is detected."""
        fault = create_fault_condition(
            timestamp="2024-01-01T12:00:00Z",
            rule_name="Test Rule",
            output_col="test_output",
            fault_value=0,
            severity="high",
        )

        assert "No fault detected" in fault.message


class TestRollupEquipmentFaults:
    """Tests for equipment-level fault rollup."""

    def test_rollup_single_fault(self):
        """Test rolling up a single fault."""
        fault = FaultCondition(
            timestamp="2024-01-01T12:00:00Z",
            rule_name="Test Rule",
            output_col="test",
            severity="high",
            confidence=1.0,
            message="Test fault",
        )

        rollup = rollup_equipment_faults(
            faults=[fault], equipment_type="AHU", equipment_id="AHU-01"
        )

        assert rollup.equipment_type == "AHU"
        assert rollup.equipment_id == "AHU-01"
        assert rollup.total_faults == 1
        assert rollup.high_count == 1
        assert rollup.critical_count == 0

    def test_rollup_multiple_faults_different_severities(self):
        """Test rolling up multiple faults with different severities."""
        faults = [
            FaultCondition(
                timestamp="2024-01-01T12:00:00Z",
                rule_name="Rule 1",
                output_col="test1",
                severity="critical",
                confidence=1.0,
                message="Critical fault",
            ),
            FaultCondition(
                timestamp="2024-01-01T12:05:00Z",
                rule_name="Rule 2",
                output_col="test2",
                severity="high",
                confidence=0.9,
                message="High fault",
            ),
            FaultCondition(
                timestamp="2024-01-01T12:10:00Z",
                rule_name="Rule 3",
                output_col="test3",
                severity="medium",
                confidence=0.8,
                message="Medium fault",
            ),
            FaultCondition(
                timestamp="2024-01-01T12:15:00Z",
                rule_name="Rule 4",
                output_col="test4",
                severity="low",
                confidence=0.7,
                message="Low fault",
            ),
        ]

        rollup = rollup_equipment_faults(
            faults=faults, equipment_type="VAV", equipment_id="VAV-101"
        )

        assert rollup.total_faults == 4
        assert rollup.critical_count == 1
        assert rollup.high_count == 1
        assert rollup.medium_count == 1
        assert rollup.low_count == 1

    def test_rollup_with_related_equipment(self):
        """Test rollup includes related equipment."""
        fault = FaultCondition(
            timestamp="2024-01-01T12:00:00Z",
            rule_name="Test",
            output_col="test",
            severity="high",
            confidence=1.0,
            message="Test",
        )

        rollup = rollup_equipment_faults(
            faults=[fault],
            equipment_type="AHU",
            equipment_id="AHU-01",
            related_equipment=["VAV-101", "VAV-102", "VAV-103"],
        )

        assert len(rollup.related_equipment) == 3
        assert "VAV-101" in rollup.related_equipment

    def test_rollup_no_faults(self):
        """Test rollup with no faults."""
        rollup = rollup_equipment_faults(
            faults=[], equipment_type="AHU", equipment_id="AHU-01"
        )

        assert rollup.total_faults == 0
        assert rollup.critical_count == 0


class TestRollupSystemFaults:
    """Tests for system-level fault rollup."""

    def test_rollup_multiple_equipment(self):
        """Test rolling up faults from multiple equipment."""
        fault1 = FaultCondition(
            timestamp="2024-01-01T12:00:00Z",
            rule_name="Rule 1",
            output_col="test1",
            severity="critical",
            confidence=1.0,
            message="Fault 1",
        )

        fault2 = FaultCondition(
            timestamp="2024-01-01T12:00:00Z",
            rule_name="Rule 2",
            output_col="test2",
            severity="high",
            confidence=1.0,
            message="Fault 2",
        )

        eq1 = rollup_equipment_faults([fault1], "AHU", "AHU-01")
        eq2 = rollup_equipment_faults([fault2], "VAV", "VAV-101")
        eq3 = rollup_equipment_faults([], "VAV", "VAV-102")  # No faults

        system_summary = rollup_system_faults([eq1, eq2, eq3])

        assert system_summary.total_equipment == 3
        assert system_summary.equipment_with_faults == 2
        assert system_summary.total_faults == 2
        assert system_summary.critical_count == 1
        assert system_summary.high_count == 1

    def test_rollup_empty_system(self):
        """Test rollup with no equipment."""
        system_summary = rollup_system_faults([])

        assert system_summary.total_equipment == 0
        assert system_summary.total_faults == 0

    def test_rollup_all_healthy(self):
        """Test rollup when all equipment is healthy."""
        eq1 = rollup_equipment_faults([], "AHU", "AHU-01")
        eq2 = rollup_equipment_faults([], "VAV", "VAV-101")

        system_summary = rollup_system_faults([eq1, eq2])

        assert system_summary.total_equipment == 2
        assert system_summary.equipment_with_faults == 0
        assert system_summary.total_faults == 0


class TestIdentifyRootCauseFaults:
    """Tests for root cause fault identification."""

    def test_without_relationships_returns_all(self):
        """Test that without relationships, all faults are returned."""
        fault1 = FaultCondition(
            timestamp="2024-01-01T12:00:00Z",
            rule_name="Rule 1",
            output_col="test1",
            severity="high",
            confidence=1.0,
            message="Fault 1",
        )

        fault2 = FaultCondition(
            timestamp="2024-01-01T12:00:00Z",
            rule_name="Rule 2",
            output_col="test2",
            severity="medium",
            confidence=1.0,
            message="Fault 2",
        )

        eq1 = rollup_equipment_faults([fault1], "AHU", "AHU-01")
        eq2 = rollup_equipment_faults([fault2], "VAV", "VAV-101")

        root_causes = identify_root_cause_faults([eq1, eq2])

        assert len(root_causes) == 2

    def test_with_relationships_suppresses_downstream(self):
        """Test that downstream faults are suppressed when upstream has faults."""
        # AHU has high severity fault
        ahu_fault = FaultCondition(
            timestamp="2024-01-01T12:00:00Z",
            rule_name="AHU Rule",
            output_col="ahu_fault",
            severity="high",
            confidence=1.0,
            message="AHU fault",
            equipment_id="AHU-01",
        )

        # VAVs have medium severity faults
        vav1_fault = FaultCondition(
            timestamp="2024-01-01T12:00:00Z",
            rule_name="VAV Rule",
            output_col="vav_fault",
            severity="medium",
            confidence=1.0,
            message="VAV fault",
            equipment_id="VAV-101",
        )

        vav2_fault = FaultCondition(
            timestamp="2024-01-01T12:00:00Z",
            rule_name="VAV Rule",
            output_col="vav_fault",
            severity="medium",
            confidence=1.0,
            message="VAV fault",
            equipment_id="VAV-102",
        )

        ahu_rollup = rollup_equipment_faults([ahu_fault], "AHU", "AHU-01")
        vav1_rollup = rollup_equipment_faults([vav1_fault], "VAV", "VAV-101")
        vav2_rollup = rollup_equipment_faults([vav2_fault], "VAV", "VAV-102")

        # Define relationships: AHU feeds both VAVs
        relationships = {"AHU-01": ["VAV-101", "VAV-102"]}

        root_causes = identify_root_cause_faults(
            [ahu_rollup, vav1_rollup, vav2_rollup], relationships
        )

        # Should only return AHU fault, VAV faults are suppressed
        assert len(root_causes) == 1
        assert root_causes[0].equipment_id == "AHU-01"

    def test_independent_equipment_not_suppressed(self):
        """Test that faults in independent equipment are not suppressed."""
        ahu1_fault = FaultCondition(
            timestamp="2024-01-01T12:00:00Z",
            rule_name="AHU Rule",
            output_col="ahu1_fault",
            severity="high",
            confidence=1.0,
            message="AHU 1 fault",
            equipment_id="AHU-01",
        )

        ahu2_fault = FaultCondition(
            timestamp="2024-01-01T12:00:00Z",
            rule_name="AHU Rule",
            output_col="ahu2_fault",
            severity="high",
            confidence=1.0,
            message="AHU 2 fault",
            equipment_id="AHU-02",
        )

        ahu1_rollup = rollup_equipment_faults([ahu1_fault], "AHU", "AHU-01")
        ahu2_rollup = rollup_equipment_faults([ahu2_fault], "AHU", "AHU-02")

        relationships = {
            "AHU-01": ["VAV-101", "VAV-102"],
            "AHU-02": ["VAV-201", "VAV-202"],
        }

        root_causes = identify_root_cause_faults(
            [ahu1_rollup, ahu2_rollup], relationships
        )

        # Both AHU faults should be returned (independent systems)
        assert len(root_causes) == 2


class TestGenerateFaultReport:
    """Tests for fault report generation."""

    def test_report_no_faults(self):
        """Test report generation with no faults."""
        summary = SystemFaultSummary(total_equipment=10)

        report = generate_fault_report(summary)

        assert "No active faults detected" in report
        assert "Total Equipment Monitored: 10" in report

    def test_report_with_faults(self):
        """Test report generation with faults."""
        fault = FaultCondition(
            timestamp="2024-01-01T12:00:00Z",
            rule_name="Test Rule",
            output_col="test",
            severity="high",
            confidence=0.95,
            message="Test fault",
        )

        eq_rollup = rollup_equipment_faults([fault], "AHU", "AHU-01")
        summary = rollup_system_faults([eq_rollup])

        report = generate_fault_report(summary)

        assert "AHU: AHU-01" in report
        assert "Total Faults: 1" in report
        assert "High:     1" in report

    def test_report_include_all_faults(self):
        """Test report with all fault details included."""
        fault = FaultCondition(
            timestamp="2024-01-01T12:00:00Z",
            rule_name="Leaking Valve",
            output_col="test",
            severity="high",
            confidence=0.95,
            message="Cooling valve leak detected",
        )

        eq_rollup = rollup_equipment_faults([fault], "AHU", "AHU-01")
        summary = rollup_system_faults([eq_rollup])

        report = generate_fault_report(summary, include_all_faults=True)

        assert "Leaking Valve" in report
        assert "Cooling valve leak detected" in report
        assert "Confidence: 95.00%" in report

    def test_report_formatting(self):
        """Test that report is properly formatted."""
        summary = SystemFaultSummary(total_equipment=5)

        report = generate_fault_report(summary)

        # Check for proper formatting markers
        assert "=" * 80 in report
        assert "BUILDING FAULT DETECTION SUMMARY" in report
