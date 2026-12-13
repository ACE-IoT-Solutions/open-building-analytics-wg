"""Tests for VAV fault detection rules."""

import pandas as pd
from open_building_analytics_wg.rules import vav_leaking_reheat_valve


class TestVAVLeakingReheatValve:
    """Tests for VAV Leaking Reheat Valve detection rule."""

    def test_rule_interface(self):
        """Test that rule implements required interface."""
        assert hasattr(vav_leaking_reheat_valve, "run_analysis")
        assert hasattr(vav_leaking_reheat_valve, "generate_sample_config")
        assert callable(vav_leaking_reheat_valve.run_analysis)
        assert callable(vav_leaking_reheat_valve.generate_sample_config)

    def test_generate_sample_config(self):
        """Test that sample config has required structure."""
        config = vav_leaking_reheat_valve.generate_sample_config()

        assert "name" in config
        assert "description" in config
        assert "version" in config
        assert "params" in config
        assert "required_inputs" in config
        assert config["equipment_type"] == "VAV"
        assert config["component"] == "Reheat Coil"

    def test_healthy_vav_no_fault(self, healthy_vav_data):
        """Test that healthy VAV data produces no fault."""
        params = {
            "valve_closed_threshold": 5.0,
            "temp_rise_threshold": 3.0,
            "min_airflow": 100.0,
            "persistence_threshold": 6,
        }

        result = vav_leaking_reheat_valve.run_analysis(
            healthy_vav_data, params, "fault_detected"
        )

        assert "fault_detected" in result.columns
        assert result["fault_detected"].sum() == 0

    def test_leaking_reheat_valve_detected(self, vav_data_leaking_reheat_valve):
        """Test that leaking reheat valve is detected."""
        params = {
            "valve_closed_threshold": 5.0,
            "temp_rise_threshold": 3.0,
            "min_airflow": 100.0,
            "persistence_threshold": 6,
        }

        result = vav_leaking_reheat_valve.run_analysis(
            vav_data_leaking_reheat_valve, params, "fault_detected"
        )

        assert "fault_detected" in result.columns
        # Should detect fault after persistence threshold
        assert result["fault_detected"].sum() > 0

    def test_min_airflow_check(self):
        """Test that fault is not detected when airflow is too low."""
        # Create data with leak but low airflow
        data = pd.DataFrame(
            {
                "reheat_valve_cmd": [0.0] * 10,
                "discharge_air_temp": [18.0] * 10,
                "supply_air_temp": [13.0] * 10,
                "vav_airflow": [50.0] * 10,  # Below min_airflow
            }
        )

        params = {
            "valve_closed_threshold": 5.0,
            "temp_rise_threshold": 3.0,
            "min_airflow": 100.0,
            "persistence_threshold": 1,
        }

        result = vav_leaking_reheat_valve.run_analysis(data, params, "fault")

        # Should not detect fault due to low airflow
        assert result["fault"].sum() == 0

    def test_valve_position_threshold(self):
        """Test that fault is detected only when valve is closed."""
        # Create data with temp rise but valve open
        data = pd.DataFrame(
            {
                "reheat_valve_cmd": [50.0] * 10,  # Valve significantly open
                "discharge_air_temp": [18.0] * 10,
                "supply_air_temp": [13.0] * 10,
                "vav_airflow": [500.0] * 10,
            }
        )

        params = {
            "valve_closed_threshold": 5.0,
            "temp_rise_threshold": 3.0,
            "min_airflow": 100.0,
            "persistence_threshold": 1,
        }

        result = vav_leaking_reheat_valve.run_analysis(data, params, "fault")

        # Should not detect fault because valve is commanded open
        assert result["fault"].sum() == 0

    def test_temperature_rise_threshold(self):
        """Test that temperature rise threshold works correctly."""
        # Create data with small temp rise
        data = pd.DataFrame(
            {
                "reheat_valve_cmd": [0.0] * 10,
                "discharge_air_temp": [14.0] * 10,  # Small rise
                "supply_air_temp": [13.0] * 10,
                "vav_airflow": [500.0] * 10,
            }
        )

        # Strict threshold - should not detect
        strict_params = {
            "valve_closed_threshold": 5.0,
            "temp_rise_threshold": 2.0,  # Higher than actual rise
            "min_airflow": 100.0,
            "persistence_threshold": 1,
        }

        strict_result = vav_leaking_reheat_valve.run_analysis(
            data, strict_params, "fault"
        )

        # Lenient threshold - should detect
        lenient_params = {
            "valve_closed_threshold": 5.0,
            "temp_rise_threshold": 0.5,  # Lower than actual rise
            "min_airflow": 100.0,
            "persistence_threshold": 1,
        }

        lenient_result = vav_leaking_reheat_valve.run_analysis(
            data, lenient_params, "fault"
        )

        assert strict_result["fault"].sum() == 0
        assert lenient_result["fault"].sum() > 0

    def test_persistence_requirement(self):
        """Test that fault must persist to be detected."""
        # Create data with intermittent fault
        data = pd.DataFrame(
            {
                "reheat_valve_cmd": [0.0] * 10,
                "discharge_air_temp": [
                    18.0,
                    18.0,
                    13.0,
                    18.0,
                    18.0,
                    13.0,
                    18.0,
                    18.0,
                    18.0,
                    18.0,
                ],
                "supply_air_temp": [13.0] * 10,
                "vav_airflow": [500.0] * 10,
            }
        )

        params = {
            "valve_closed_threshold": 5.0,
            "temp_rise_threshold": 3.0,
            "min_airflow": 100.0,
            "persistence_threshold": 5,
        }

        result = vav_leaking_reheat_valve.run_analysis(data, params, "fault")

        # Should not detect fault because it doesn't persist
        assert result["fault"].sum() < len(data)

    def test_output_preserves_input_columns(self, healthy_vav_data):
        """Test that analysis preserves all input columns."""
        original_columns = set(healthy_vav_data.columns)

        result = vav_leaking_reheat_valve.run_analysis(
            healthy_vav_data, {}, "new_fault_col"
        )

        # All original columns should be preserved
        for col in original_columns:
            assert col in result.columns

        # New column should be added
        assert "new_fault_col" in result.columns


class TestVAVEdgeCases:
    """Tests for VAV rule edge cases."""

    def test_empty_dataframe(self):
        """Test handling of empty dataframe."""
        empty_df = pd.DataFrame(
            columns=[
                "reheat_valve_cmd",
                "discharge_air_temp",
                "supply_air_temp",
                "vav_airflow",
            ]
        )

        result = vav_leaking_reheat_valve.run_analysis(empty_df, {}, "fault")

        assert len(result) == 0
        assert "fault" in result.columns

    def test_missing_values(self, vav_data_with_missing_values):
        """Test handling of missing values."""
        params = {
            "valve_closed_threshold": 5.0,
            "temp_rise_threshold": 3.0,
            "min_airflow": 100.0,
            "persistence_threshold": 6,
        }

        result = vav_leaking_reheat_valve.run_analysis(
            vav_data_with_missing_values, params, "fault_detected"
        )

        # Should handle NaN values gracefully
        assert "fault_detected" in result.columns
        assert len(result) == len(vav_data_with_missing_values)

    def test_all_nan_column(self):
        """Test handling of column with all NaN values."""
        data = pd.DataFrame(
            {
                "reheat_valve_cmd": [float("nan")] * 10,
                "discharge_air_temp": [18.0] * 10,
                "supply_air_temp": [13.0] * 10,
                "vav_airflow": [500.0] * 10,
            }
        )

        result = vav_leaking_reheat_valve.run_analysis(data, {}, "fault")

        # Should not crash, should handle gracefully
        assert "fault" in result.columns
        assert len(result) == 10
