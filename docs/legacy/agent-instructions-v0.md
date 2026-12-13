# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository Overview

This is the **Open Building Analytics Working Group (OBA-WG)** repository, focused on developing open standards for building analytics. The repository is primarily a **specification and documentation project** rather than a code implementation.

### Project Goals

1. Define a common interface for building analytics rules across platforms
2. Enable interoperability between tools and services for building performance
3. Initial focus on fault detection and diagnostics (FDD) algorithms for HVAC systems
4. Reference implementation: [Open-FDD Repo](https://github.com/bbartling/open-fdd) (ASHRAE Guideline 36 based)

## Core Specification: Analytics Rule Interface

The working group defines a **standard Python module interface** for analytics:

### Required Functions

Each analytic module must implement:

```python
def run_analysis(data_df: pd.DataFrame, params: dict, output_col: str) -> pd.DataFrame:
    """
    Execute the analytic rule on input data.
    - data_df: pandas DataFrame with time-series building data
    - params: dictionary of rule parameters (thresholds, coefficients, etc.)
    - output_col: name of the column to add with analysis results
    Returns: DataFrame with output_col added
    """
    pass

def generate_sample_config() -> dict:
    """
    Generate a sample configuration showing expected inputs and parameters.
    Returns: dict with name, description, version, input column mappings, and params
    """
    pass
```

### Configuration Structure

Configurations are ontology-agnostic and support:
- **Input mapping**: Map column names to datapoint paths/UUIDs from any data model
- **Parameter defaults**: Define tunable thresholds with types and defaults
- **Multiple instances**: Apply same rule to different equipment with different parameters
- **Version tracking**: Track rule versions independently

### Key Design Principles

1. **No ontology assumptions**: Works with any building data model (Brick, Haystack, etc.)
2. **Streaming vs batch agnostic**: Platform decides data delivery method
3. **Python-first**: Leverages rich data science ecosystem, widely supported in edge/cloud
4. **Portability**: Rules developed once, deployed across diverse building portfolios

## Domain Context: HVAC Fault Detection

The repository includes comprehensive documentation on **air-side HVAC fault detection**:

### Equipment Scope

- **Air Handling Units (AHUs)**: Supply/return fans, dampers, heating/cooling coils, sensors, filters
- **Variable Air Volume (VAV) boxes**: Dampers, airflow control, reheat systems

### Common Fault Categories

1. **Mechanical faults**: Stuck dampers, leaking valves, belt slippage, motor failures
2. **Sensor faults**: Bias/drift, calibration errors, complete failures
3. **Control faults**: Improper sequencing, unstable control loops, setpoint errors
4. **System-level faults**: Static pressure issues, simultaneous heating/cooling, VAV starvation

### Data Requirements

FDD algorithms require specific time-series points and metadata:
- **Sensor readings**: Temperatures, pressures, flow rates, humidity
- **Command signals**: Valve positions, damper positions, fan speeds, setpoints
- **Status points**: Equipment on/off, alarm states, operating modes
- **Design parameters**: Equipment capacities, design airflows, min/max limits

### Brick Schema Integration

The repository emphasizes **Brick schema** as the metadata framework:
- Standardized ontology for building equipment and points
- Enables portable, scalable FDD across buildings
- Semantic graph queries replace manual point mapping
- Key relationships: `hasPoint`, `feeds`, `isFedBy`, `hasPart`

## Development Workflow

### When Implementing Analytics Rules

1. **Study the interface specification** in README.md (lines 13-30)
2. **Review configuration patterns** (lines 32-84) for parameter design
3. **Consult fault dictionary** in "Air-Side HVAC Fault Detection Report.md" (table starting line 95)
4. **Implement both required functions** with proper signatures
5. **Use pandas DataFrames** for time-series data handling
6. **Generate descriptive sample configs** showing all required inputs

### When Working with Metadata

1. **Reference Brick schema** for point and equipment class names
2. **Use semantic relationships** to express equipment topology
3. **Keep configurations ontology-agnostic** - let platforms handle mapping
4. **Document data point requirements** clearly in configs

### When Documenting Faults

The "Air-Side HVAC Fault Detection Report.md" provides:
- Fault symptoms and root causes
- Required time-series data points
- Brick schema class mappings
- Criticality and economic impact assessments

Use this as reference when designing new analytics rules.

## Project Setup and Development Commands

This project uses **uv** as the package manager and requires **Python 3.13+**.

### Initial Setup
```bash
# Install dependencies
uv sync

# Install with dev dependencies
uv sync --group dev
```

### Running the Project
```bash
# Run the main entry point
uv run open-building-analytics-wg

# Or directly via Python
uv run python -m open_building_analytics_wg
```

### Development Tools
```bash
# Run tests with pytest
uv run pytest

# Format and lint with ruff
uv run ruff check .
uv run ruff format .

# Interactive Python/Jupyter notebooks (ipykernel available)
# Use for exploring analytics rules and testing data transformations
```

### Key Dependencies
- **pydantic**: For configuration validation and data models
- **rdflib**: For working with Brick schema RDF graphs
- **pyrefly**: Development tool (check project docs for usage)

## File Structure

```
.
├── README.md                                   # Interface specification
├── Air-Side HVAC Fault Detection Report.md    # FDD domain knowledge
├── pyproject.toml                              # Project configuration and dependencies
├── src/
│   └── open_building_analytics_wg/             # Main package
│       └── __init__.py                         # Entry point with main() function
├── .hive-mind/                                 # Claude Code workflow state
└── .claude-flow/                               # Claude Code metrics
```

## Implementation Notes

### Current State
- The project is in early stages with minimal implementation (basic main() stub)
- Core infrastructure (pydantic, rdflib) is configured for future development
- No analytics rules have been implemented yet

### When Adding New Analytics Rules
- Create new Python modules under `src/open_building_analytics_wg/`
- Each rule module must implement both `run_analysis()` and `generate_sample_config()`
- Use pydantic models to define and validate configuration schemas
- Consider organizing rules by equipment type (e.g., `rules/ahu/`, `rules/vav/`)

## Future Work

Per README.md:
- Wrappers for R, Julia
- Potential WebAssembly (WASM) implementation
- Additional building system analytics beyond HVAC
