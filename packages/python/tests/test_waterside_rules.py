"""Tests for water-side fault detection rules."""

from open_building_analytics_wg.rules.waterside import (
    cooling_tower_fan_failure,
    chiller_condenser_fouling,
    pump_cavitation,
    boiler_short_cycling,
)


# ========== Cooling Tower Fan Failure Tests ==========


def test_cooling_tower_interface():
    """Test that cooling tower rule has required interface."""
    assert hasattr(cooling_tower_fan_failure, "run_analysis")
    assert hasattr(cooling_tower_fan_failure, "generate_sample_config")


def test_cooling_tower_sample_config():
    """Test cooling tower sample config generation."""
    config = cooling_tower_fan_failure.generate_sample_config()
    assert config["name"] == "Cooling Tower Fan Failure/Degradation"
    assert "params" in config
    assert "expected_fan_current" in config["params"]
    assert config["criticality"] == "high"


def test_cooling_tower_healthy(healthy_cooling_tower_data):
    """Test that healthy cooling tower shows no faults."""
    params = {}
    result_df = cooling_tower_fan_failure.run_analysis(
        healthy_cooling_tower_data, params, "fault_detected"
    )
    assert "fault_detected" in result_df.columns
    assert result_df["fault_detected"].sum() == 0


def test_cooling_tower_fan_failure_detection(cooling_tower_data_fan_failure):
    """Test detection of cooling tower fan failure."""
    params = {
        "expected_fan_current": 18.0,
        "current_deviation_threshold": 25.0,
        "design_approach_temp": 10.0,
        "approach_temp_threshold": 5.0,
        "persistence_threshold": 6,
    }
    result_df = cooling_tower_fan_failure.run_analysis(
        cooling_tower_data_fan_failure, params, "fault_detected"
    )
    # Should detect fault after persistence window
    fault_detected = result_df["fault_detected"].sum()
    assert fault_detected > 0


# ========== Chiller Condenser Fouling Tests ==========


def test_chiller_interface():
    """Test that chiller rule has required interface."""
    assert hasattr(chiller_condenser_fouling, "run_analysis")
    assert hasattr(chiller_condenser_fouling, "generate_sample_config")


def test_chiller_sample_config():
    """Test chiller sample config generation."""
    config = chiller_condenser_fouling.generate_sample_config()
    assert config["name"] == "Chiller Condenser Fouling"
    assert "params" in config
    assert "design_approach_temp" in config["params"]
    assert config["criticality"] == "high"


def test_chiller_healthy(healthy_chiller_data):
    """Test that healthy chiller shows no faults."""
    params = {"min_cooling_load": 100.0}
    result_df = chiller_condenser_fouling.run_analysis(
        healthy_chiller_data, params, "fault_detected"
    )
    assert "fault_detected" in result_df.columns
    assert result_df["fault_detected"].sum() == 0


def test_chiller_condenser_fouling_detection(chiller_data_condenser_fouling):
    """Test detection of chiller condenser fouling."""
    params = {
        "design_approach_temp": 2.0,
        "approach_degradation_threshold": 2.0,
        "design_kw_per_ton": 0.65,
        "efficiency_degradation_threshold": 15.0,
        "min_cooling_load": 100.0,
        "persistence_threshold": 12,
    }
    result_df = chiller_condenser_fouling.run_analysis(
        chiller_data_condenser_fouling, params, "fault_detected"
    )
    # Should detect fault after persistence window
    fault_detected = result_df["fault_detected"].sum()
    assert fault_detected > 0


# ========== Pump Cavitation Tests ==========


def test_pump_interface():
    """Test that pump rule has required interface."""
    assert hasattr(pump_cavitation, "run_analysis")
    assert hasattr(pump_cavitation, "generate_sample_config")


def test_pump_sample_config():
    """Test pump sample config generation."""
    config = pump_cavitation.generate_sample_config()
    assert config["name"] == "Pump Cavitation"
    assert "params" in config
    assert "vibration_threshold" in config["params"]
    assert config["criticality"] == "high"


def test_pump_healthy(healthy_pump_data):
    """Test that healthy pump shows no faults."""
    params = {}
    result_df = pump_cavitation.run_analysis(
        healthy_pump_data, params, "fault_detected"
    )
    assert "fault_detected" in result_df.columns
    assert result_df["fault_detected"].sum() == 0


def test_pump_cavitation_detection(pump_data_cavitation):
    """Test detection of pump cavitation."""
    params = {
        "vibration_threshold": 0.3,
        "pressure_std_threshold": 2.0,
        "flow_std_threshold": 50.0,
        "rolling_window": 6,
        "persistence_threshold": 6,
    }
    result_df = pump_cavitation.run_analysis(
        pump_data_cavitation, params, "fault_detected"
    )
    # Should detect fault after persistence window
    fault_detected = result_df["fault_detected"].sum()
    assert fault_detected > 0


# ========== Boiler Short Cycling Tests ==========


def test_boiler_interface():
    """Test that boiler rule has required interface."""
    assert hasattr(boiler_short_cycling, "run_analysis")
    assert hasattr(boiler_short_cycling, "generate_sample_config")


def test_boiler_sample_config():
    """Test boiler sample config generation."""
    config = boiler_short_cycling.generate_sample_config()
    assert config["name"] == "Boiler Short Cycling"
    assert "params" in config
    assert "max_cycles_per_hour" in config["params"]
    assert config["criticality"] == "high"


def test_boiler_healthy(healthy_boiler_data):
    """Test that healthy boiler shows no faults."""
    params = {}
    result_df = boiler_short_cycling.run_analysis(
        healthy_boiler_data, params, "fault_detected"
    )
    assert "fault_detected" in result_df.columns
    assert result_df["fault_detected"].sum() == 0


def test_boiler_short_cycling_detection(boiler_data_short_cycling):
    """Test detection of boiler short cycling."""
    params = {
        "max_cycles_per_hour": 5,  # Lower threshold to catch pattern
        "min_run_time_minutes": 12.0,  # Higher threshold so 10-min runs are considered short
        "evaluation_window_hours": 1.0,
        "sample_interval_minutes": 5.0,
        "persistence_threshold": 3,
    }
    result_df = boiler_short_cycling.run_analysis(
        boiler_data_short_cycling, params, "fault_detected"
    )
    # Should detect fault after persistence window
    fault_detected = result_df["fault_detected"].sum()
    assert fault_detected > 0


# ========== Cross-System Tests ==========


def test_waterside_cross_system_metadata():
    """Test that water-side rules have cross-system suppression metadata."""
    # Cooling tower should suppress many downstream faults
    ct_config = cooling_tower_fan_failure.generate_sample_config()
    assert "fault_metadata" in ct_config
    assert "can_suppress" in ct_config["fault_metadata"]
    assert len(ct_config["fault_metadata"]["can_suppress"]) > 5  # Should suppress many faults

    # Should have thermal dependency chain documented
    assert "thermal_dependency_chain" in ct_config["fault_metadata"]
    chain = ct_config["fault_metadata"]["thermal_dependency_chain"]
    assert "Cooling_Tower" in chain
    assert "Chiller" in chain
    assert "AHU_Cooling_Coil" in chain


def test_all_waterside_rules_have_brick_schema():
    """Test that all water-side rules include Brick schema mappings."""
    rules = [
        cooling_tower_fan_failure,
        chiller_condenser_fouling,
        pump_cavitation,
        boiler_short_cycling,
    ]

    for rule in rules:
        config = rule.generate_sample_config()
        assert "brick_schema" in config
        assert "equipment_class" in config["brick_schema"]
        assert "required_points" in config["brick_schema"]


def test_waterside_economic_impact_documented():
    """Test that water-side rules document economic impact."""
    rules = [
        cooling_tower_fan_failure,
        chiller_condenser_fouling,
        pump_cavitation,
        boiler_short_cycling,
    ]

    for rule in rules:
        config = rule.generate_sample_config()
        assert "fault_metadata" in config
        assert "estimated_energy_impact" in config["fault_metadata"]
        # Should have dollar value in estimated_energy_impact OR economic_impact field
        has_economic_data = (
            "$" in config["fault_metadata"]["estimated_energy_impact"]
            or ("economic_impact" in config["fault_metadata"]
                and "$" in config["fault_metadata"]["economic_impact"])
        )
        assert has_economic_data, f"{rule.__name__} missing economic impact data"
