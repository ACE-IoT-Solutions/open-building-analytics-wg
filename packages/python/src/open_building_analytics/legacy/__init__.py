"""
Open Building Analytics Working Group (OBA-WG)

This package provides a standard interface for building analytics rules,
with a focus on fault detection and diagnostics (FDD) for HVAC systems.

Key components:
- models: Pydantic models for configuration validation
- fault_hierarchy: Fault aggregation and rollup system
- rules.ahu: Air Handling Unit fault detection rules
- rules.vav: Variable Air Volume fault detection rules
"""

from .models import (
    ParameterDefinition,
    RuleInstance,
    RuleConfiguration,
    FaultCondition,
    FaultHierarchy,
    SystemFaultSummary,
)

__version__ = "0.1.0"

__all__ = [
    "ParameterDefinition",
    "RuleInstance",
    "RuleConfiguration",
    "FaultCondition",
    "FaultHierarchy",
    "SystemFaultSummary",
]


def main() -> None:
    """Main entry point for the CLI."""
    print("Open Building Analytics Working Group (OBA-WG)")
    print(f"Version: {__version__}")
    print()
    print("Available Analytics Rules:")
    print()
    print("AHU Rules:")
    print("  - Fan Belt Slippage Detection")
    print("  - Outdoor Air Damper Stuck Closed Detection")
    print("  - Leaking Cooling Coil Valve Detection")
    print("  - Leaking Heating Coil Valve Detection")
    print("  - Mixed Air Temperature Sensor Bias Detection")
    print()
    print("VAV Rules:")
    print("  - Stuck Damper Detection")
    print("  - Leaking Reheat Valve Detection")
    print("  - Zone Temperature Sensor Bias Detection")
    print()
    print("For usage examples, see the documentation in README.md")
