"""Tests for Pydantic configuration models."""

import pytest
from pydantic import ValidationError
from open_building_analytics_wg.models import (
    ParameterDefinition,
    RuleInstance,
    RuleConfiguration,
    FaultCondition,
    FaultHierarchy,
    SystemFaultSummary,
)


class TestParameterDefinition:
    """Tests for ParameterDefinition model."""

    def test_valid_parameter_definition(self):
        """Test creating a valid parameter definition."""
        param = ParameterDefinition(
            name="Temperature Threshold",
            description="Maximum allowed temperature",
            type="float",
            default=75.0,
            unit="degF",
            min_value=50.0,
            max_value=100.0,
        )

        assert param.name == "Temperature Threshold"
        assert param.type == "float"
        assert param.default == 75.0
        assert param.unit == "degF"
        assert param.min_value == 50.0
        assert param.max_value == 100.0

    def test_parameter_definition_without_optional_fields(self):
        """Test parameter definition with only required fields."""
        param = ParameterDefinition(
            name="Simple Param",
            description="A simple parameter",
            type="int",
            default=10,
        )

        assert param.name == "Simple Param"
        assert param.unit is None
        assert param.min_value is None
        assert param.max_value is None

    def test_parameter_definition_missing_required_field(self):
        """Test that missing required fields raise ValidationError."""
        with pytest.raises(ValidationError):
            ParameterDefinition(
                name="Incomplete", description="Missing type and default"
            )


class TestRuleInstance:
    """Tests for RuleInstance model."""

    def test_valid_rule_instance(self):
        """Test creating a valid rule instance."""
        instance = RuleInstance(
            output_col="ahu_01_leaking_valve", params={"threshold": 2.0}
        )

        assert instance.output_col == "ahu_01_leaking_valve"
        assert instance.params == {"threshold": 2.0}

    def test_rule_instance_with_extra_fields(self):
        """Test that extra fields are allowed (for input mappings)."""
        instance = RuleInstance(
            output_col="ahu_01_fault",
            params={},
            cooling_valve_cmd="uuid:12345",
            supply_air_temp="uuid:67890",
        )

        assert instance.output_col == "ahu_01_fault"
        # Extra fields should be accessible
        assert hasattr(instance, "cooling_valve_cmd")

    def test_rule_instance_with_empty_params(self):
        """Test rule instance with empty params (use defaults)."""
        instance = RuleInstance(output_col="test_output")

        assert instance.params == {}


class TestRuleConfiguration:
    """Tests for RuleConfiguration model."""

    def test_valid_rule_configuration(self):
        """Test creating a valid rule configuration."""
        config = RuleConfiguration(
            name="Test Rule",
            description="A test rule for validation",
            version="1.0.0",
            params={
                "threshold": ParameterDefinition(
                    name="Threshold",
                    description="Test threshold",
                    type="float",
                    default=5.0,
                )
            },
            instances=[RuleInstance(output_col="output_1", params={"threshold": 7.0})],
        )

        assert config.name == "Test Rule"
        assert config.version == "1.0.0"
        assert len(config.params) == 1
        assert len(config.instances) == 1

    def test_rule_configuration_without_instances(self):
        """Test rule configuration with no instances."""
        config = RuleConfiguration(
            name="Unconfigured Rule",
            description="Rule with no instances",
            version="0.1.0",
            params={},
        )

        assert len(config.instances) == 0

    def test_rule_configuration_version_format(self):
        """Test that any version string is accepted."""
        config = RuleConfiguration(
            name="Test", description="Test", version="2.3.1-beta.1", params={}
        )

        assert config.version == "2.3.1-beta.1"


class TestFaultCondition:
    """Tests for FaultCondition model."""

    def test_valid_fault_condition(self):
        """Test creating a valid fault condition."""
        fault = FaultCondition(
            timestamp="2024-01-01T12:00:00Z",
            rule_name="Leaking Valve Rule",
            output_col="ahu_01_leak",
            severity="high",
            confidence=0.95,
            message="Cooling valve leak detected",
            equipment_type="AHU",
            equipment_id="AHU-01",
        )

        assert fault.severity == "high"
        assert fault.confidence == 0.95
        assert fault.equipment_type == "AHU"
        assert fault.equipment_id == "AHU-01"

    def test_fault_condition_confidence_range(self):
        """Test that confidence must be between 0 and 1."""
        # Valid confidence
        fault = FaultCondition(
            timestamp="2024-01-01T12:00:00Z",
            rule_name="Test",
            output_col="test",
            severity="low",
            confidence=0.5,
            message="Test",
        )
        assert fault.confidence == 0.5

        # Invalid confidence (too high)
        with pytest.raises(ValidationError):
            FaultCondition(
                timestamp="2024-01-01T12:00:00Z",
                rule_name="Test",
                output_col="test",
                severity="low",
                confidence=1.5,
                message="Test",
            )

        # Invalid confidence (negative)
        with pytest.raises(ValidationError):
            FaultCondition(
                timestamp="2024-01-01T12:00:00Z",
                rule_name="Test",
                output_col="test",
                severity="low",
                confidence=-0.1,
                message="Test",
            )


class TestFaultHierarchy:
    """Tests for FaultHierarchy model."""

    def test_valid_fault_hierarchy(self):
        """Test creating a valid fault hierarchy."""
        fault1 = FaultCondition(
            timestamp="2024-01-01T12:00:00Z",
            rule_name="Rule 1",
            output_col="test1",
            severity="high",
            confidence=1.0,
            message="Fault 1",
        )

        fault2 = FaultCondition(
            timestamp="2024-01-01T12:05:00Z",
            rule_name="Rule 2",
            output_col="test2",
            severity="medium",
            confidence=0.8,
            message="Fault 2",
        )

        hierarchy = FaultHierarchy(
            equipment_type="AHU",
            equipment_id="AHU-01",
            total_faults=2,
            critical_count=0,
            high_count=1,
            medium_count=1,
            low_count=0,
            faults=[fault1, fault2],
            related_equipment=["VAV-101", "VAV-102"],
        )

        assert hierarchy.total_faults == 2
        assert hierarchy.high_count == 1
        assert hierarchy.medium_count == 1
        assert len(hierarchy.related_equipment) == 2

    def test_fault_hierarchy_defaults(self):
        """Test fault hierarchy with default values."""
        hierarchy = FaultHierarchy(equipment_type="VAV", equipment_id="VAV-101")

        assert hierarchy.total_faults == 0
        assert hierarchy.critical_count == 0
        assert len(hierarchy.faults) == 0
        assert len(hierarchy.related_equipment) == 0


class TestSystemFaultSummary:
    """Tests for SystemFaultSummary model."""

    def test_valid_system_fault_summary(self):
        """Test creating a valid system fault summary."""
        hierarchy1 = FaultHierarchy(
            equipment_type="AHU", equipment_id="AHU-01", total_faults=2, high_count=2
        )

        hierarchy2 = FaultHierarchy(
            equipment_type="VAV", equipment_id="VAV-101", total_faults=1, medium_count=1
        )

        summary = SystemFaultSummary(
            total_equipment=10,
            equipment_with_faults=2,
            total_faults=3,
            critical_count=0,
            high_count=2,
            medium_count=1,
            low_count=0,
            equipment_faults=[hierarchy1, hierarchy2],
        )

        assert summary.total_equipment == 10
        assert summary.equipment_with_faults == 2
        assert summary.total_faults == 3
        assert len(summary.equipment_faults) == 2

    def test_system_fault_summary_empty(self):
        """Test system fault summary with no faults."""
        summary = SystemFaultSummary()

        assert summary.total_equipment == 0
        assert summary.total_faults == 0
        assert len(summary.equipment_faults) == 0
