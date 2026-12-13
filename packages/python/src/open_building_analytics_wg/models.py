"""
Pydantic models for analytics rule configuration validation.

These models define the structure for analytics rule configurations,
supporting ontology-agnostic input mapping and parameter validation.
"""

from typing import Any, Optional
from pydantic import BaseModel, Field, ConfigDict


class ParameterDefinition(BaseModel):
    """Definition of a single parameter for an analytics rule."""

    model_config = ConfigDict(extra="forbid")

    name: str = Field(..., description="Human-readable parameter name")
    description: str = Field(
        ..., description="Description of what this parameter controls"
    )
    type: str = Field(..., description="Data type (float, int, bool, str)")
    default: Any = Field(..., description="Default value for this parameter")
    unit: Optional[str] = Field(
        None, description="Unit of measurement (e.g., 'degF', 'seconds')"
    )
    min_value: Optional[float] = Field(None, description="Minimum allowed value")
    max_value: Optional[float] = Field(None, description="Maximum allowed value")


class RuleInstance(BaseModel):
    """A single instance of a rule applied to specific equipment."""

    model_config = ConfigDict(extra="allow")

    output_col: str = Field(
        ..., description="Name of the output column for this instance"
    )
    params: dict[str, Any] = Field(
        default_factory=dict, description="Parameter overrides for this instance"
    )

    # Additional fields are allowed for input column mappings (ontology-agnostic)
    # e.g., "supply_air_temp": "uuid:12345" or "oat": "/path/to/sensor"


class RuleConfiguration(BaseModel):
    """Complete configuration for an analytics rule."""

    model_config = ConfigDict(extra="forbid")

    name: str = Field(..., description="Rule name")
    description: str = Field(..., description="Rule description")
    version: str = Field(..., description="Rule version (semantic versioning)")
    params: dict[str, ParameterDefinition] = Field(
        default_factory=dict, description="Parameter definitions with defaults"
    )
    instances: list[RuleInstance] = Field(
        default_factory=list, description="Rule instances for different equipment"
    )


class FaultCondition(BaseModel):
    """Represents a detected fault condition."""

    model_config = ConfigDict(extra="forbid")

    timestamp: str = Field(..., description="ISO timestamp when fault was detected")
    rule_name: str = Field(..., description="Name of the rule that detected this fault")
    output_col: str = Field(..., description="Output column name")
    severity: str = Field(
        ..., description="Fault severity (critical, high, medium, low)"
    )
    confidence: float = Field(
        ..., ge=0.0, le=1.0, description="Confidence score (0.0 to 1.0)"
    )
    message: str = Field(..., description="Human-readable fault description")
    equipment_type: Optional[str] = Field(
        None, description="Type of equipment (AHU, VAV, etc.)"
    )
    equipment_id: Optional[str] = Field(None, description="Equipment identifier")


class FaultHierarchy(BaseModel):
    """Hierarchical fault rollup structure."""

    model_config = ConfigDict(extra="forbid")

    equipment_type: str = Field(..., description="Equipment type (AHU, VAV, etc.)")
    equipment_id: str = Field(..., description="Equipment identifier")
    total_faults: int = Field(default=0, description="Total number of faults")
    critical_count: int = Field(default=0, description="Number of critical faults")
    high_count: int = Field(default=0, description="Number of high severity faults")
    medium_count: int = Field(default=0, description="Number of medium severity faults")
    low_count: int = Field(default=0, description="Number of low severity faults")
    faults: list[FaultCondition] = Field(
        default_factory=list, description="List of detected faults"
    )
    related_equipment: list[str] = Field(
        default_factory=list,
        description="IDs of related equipment (e.g., VAVs fed by this AHU)",
    )


class SystemFaultSummary(BaseModel):
    """System-level fault summary across all equipment."""

    model_config = ConfigDict(extra="forbid")

    total_equipment: int = Field(
        default=0, description="Total number of equipment monitored"
    )
    equipment_with_faults: int = Field(
        default=0, description="Number of equipment with active faults"
    )
    total_faults: int = Field(default=0, description="Total number of active faults")
    critical_count: int = Field(default=0, description="Number of critical faults")
    high_count: int = Field(default=0, description="Number of high severity faults")
    medium_count: int = Field(default=0, description="Number of medium severity faults")
    low_count: int = Field(default=0, description="Number of low severity faults")
    equipment_faults: list[FaultHierarchy] = Field(
        default_factory=list, description="Fault hierarchy for each piece of equipment"
    )
