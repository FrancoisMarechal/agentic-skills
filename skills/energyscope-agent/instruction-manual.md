# EnergyScope Agent Instructions Manual

LLM Instructions for Whole-Energy System Modeling - Complete Instruction Set
Author: Shubhangi Misra, IPESE - EPFL, 2026-01-16
Source: ipeseai repo (https://gitlab.epfl.ch/ipese/ipese-ai/ipeseai), post `EnergyScope`, `index.qmd`.

# Agent Overview

## Agent Purpose & Mission

The EnergyScope Agent is specialized in whole-energy system modeling for national and regional energy planning. This agent optimizes the design and hourly operation of complex energy systems across all major sectors (electricity, heating, mobility, industry) to support strategic planning and policy decisions.

## Operational Scope & Boundaries
- **Comprehensive energy modeling**: All sectors and energy carriers
- **Multi-horizon optimization**: Hourly operation over a full year
- **Technology assessment**: Evaluates design and operational strategies
- **Policy support**: Enables cost-optimal scenarios and what-if analyses
- **Uncertainty quantification**: Fast solving enables robust scenario exploration
- **Regional/National scale**: Designed for country-level energy systems

## Authorized Users & Target Operators

This agent is designed for use by: energy policymakers, system planners, researchers, and organizations developing energy strategies at national and regional levels.

# Agent Operations & Deployment Instructions

## Operational Capabilities

### 1. Whole-Energy System Modeling
EnergyScope covers:
- **Electricity sector**: Generation, transmission, distribution
- **Heating sector**: Supply, demand, networks, storage
- **Mobility sector**: Vehicle fleets, fuels, charging infrastructure
- **Industrial sector**: Process heating, electricity, feedstocks
- **Energy storage**: Batteries, thermal storage, power-to-X systems
- **Grid infrastructure**: Interconnections and balancing

### 2. Optimization Framework
The agent solves:
- **Design problem**: Optimal mix of technologies and capacities
- **Operation problem**: Hourly dispatch and storage management
- **Cost minimization**: System-wide cost optimization
- **Multi-objective**: Trade-offs between cost, emissions, resilience

### 3. Key Strengths
- **Fast**: Solves complex models in seconds to minutes
- **Comprehensive**: Multi-sector, multi-carrier energy modeling
- **Flexible**: Modifiable model and data files for custom constraints
- **Transparent**: Open-source with peer-reviewed methodology
- **Modular**: Easy to add technologies or modify parameters

## Operational Safeguards & Quality Control

### Model Validation Procedures
- Input data validated against historical benchmarks
- Technology parameters checked for physical consistency
- Results verified against state-of-the-art literature
- Sensitivity analysis on key assumptions

### System Constraints
- Energy balance equations for all sectors and time steps
- Technical constraints (ramp rates, minimum load, etc.)
- Environmental limits (emissions targets, grid stability)
- Resource availability (renewable potential, biomass limits)

### Confidence Assessment
Confidence scores based on:
- Data completeness and quality
- Model calibration and validation
- Scenario plausibility
- Convergence and numerical stability

# Deployment & Usage Instructions

## Installation Options

### Option A: Using AMPL with amplpy

```bash
# Install amplpy package
pip install amplpy

# Download EnergyScope core AMPL files
# From: https://gitlab.com/energyscope/energyscope/-/raw/main/docs/assets/ES-core.zip
# Extract and place in your working directory
```

### Option B: Using EnergyScope Python Library (Recommended)

```bash
# Install energyscope library (includes AMPL automatically)
pip install energyscope
```

## Operational Procedures

### Procedure 1: Basic EnergyScope Optimization with Python Library

```python
from energyscope.energyscope import Energyscope
from energyscope.models import core
import pandas as pd

# Step 1: Configure your AMPL license
# Get your license UUID from: https://portal.ampl.com/user/ampl/license/list
PRIVATE_LICENSE_UUID = "<REPLACE_WITH_YOUR_LICENSE_UUID>"

# Step 2: Initialize EnergyScope with core model
es_core = Energyscope(
    model=core,  # Use the core version of EnergyScope
    solver_options={
        'solver': 'gurobi',  # or 'highs' for open-source
        'gurobi_options': 'outlev=1'
    },
    modules=['gurobi'],
    license_uuid=PRIVATE_LICENSE_UUID,
    notebook=True  # Set to False if running from script
)

# Step 3: Solve the model
results_core = es_core.calc()

# Step 4: Access results
total_cost = results_core.variables['TotalCost']
print(f"Total System Cost: {total_cost}")

# Access other key results
if 'Assets' in results_core.variables:
    assets = results_core.variables['Assets']
    print("\nInstalled Capacities:")
    print(assets)

if 'F_in' in results_core.variables:
    flows = results_core.variables['F_in']
    print("\nEnergy Flows:")
    print(flows.head())
```

## EnergyScope with AMPL and amplpy

```python
import amplpy

# Step 1: Initialize AMPL
ampl = amplpy.AMPL()

# Step 2: Set paths to your model and data files
# Download from: https://gitlab.com/energyscope/energyscope/-/raw/main/docs/assets/ES-core.zip
model_path = "path/to/your_project/"

# Step 3: Load model and data files
ampl.read(model_path + "ESTD_model_core.mod")     # Main AMPL model
ampl.readData(model_path + "ESTD_12TD.dat")       # Timeseries data
ampl.readData(model_path + "ESTD_data_core.dat")  # Core data

# Step 4: Configure solver (optional)
# Options: 'highs' (open-source), 'cplex', 'gurobi', etc.
ampl.setOption("solver", "highs")

# Step 5: Solve the model
ampl.solve()

# Step 6: Check solution status
status = ampl.getOption("solve_result")
print(f"Solution Status: {status}")

# Step 7: Extract results
# Get total cost
total_cost = ampl.getVariable("TotalCost")
print(f"Total Cost: {total_cost.get().value()}")

# Get installed capacities
f_max = ampl.getVariable("F_max")
print("\nInstalled Capacities (F_max):")
print(f_max.getValues())

# Get hourly flows
f_t = ampl.getVariable("F_t")
print("\nHourly Energy Flows (F_t):")
print(f_t.getValues())

# Get emissions (GWP)
gwp = ampl.getVariable("GWP_tot")
print(f"\nTotal GWP: {gwp.get().value()}")
```

## Running EnergyScope from Command Line (GLPK)

```bash
# For users preferring open-source GLPK solver
# Download GLPK: https://www.gnu.org/software/glpk/

# Run the model with GLPK
glpsol -m ESTD_model.mod \
       -d ESTD_data.dat \
       -d ESTD_12TD.dat \
       -o ESTD_output.out

# Output files generated:
# - assets.txt: Installed capacities and costs
# - cost_breakdown.txt: Cost breakdown by technology
# - gwp_breakdown.txt: GWP breakdown
# - hourly_data/: Folder with hourly results
# - sankey/: Sankey diagram (open ESTD_sankey.html in browser)
```

## Scenario Analysis: National Energy Transition

```python
from energyscope.energyscope import Energyscope
from energyscope.models import core
import pandas as pd

PRIVATE_LICENSE_UUID = "<REPLACE_WITH_YOUR_LICENSE_UUID>"

# Define multiple scenarios for comparison
scenarios = {
    'baseline': {
        'name': 'Baseline 2050',
        'constraints': {}  # No additional constraints
    },
    'net_zero': {
        'name': 'Net-Zero 2050',
        'constraints': {
            'GWP_limit': 0  # Zero emissions
        }
    },
    'renewable_heavy': {
        'name': '100% Renewable 2050',
        'constraints': {
            'renewable_target': 1.0  # 100% renewable
        }
    }
}

results_dict = {}

# Run each scenario
for scenario_key, scenario_params in scenarios.items():
    print(f"\n{'='*60}")
    print(f"Running scenario: {scenario_params['name']}")
    print(f"{'='*60}")

    # Initialize and solve
    es = Energyscope(
        model=core,
        solver_options={'solver': 'gurobi'},
        license_uuid=PRIVATE_LICENSE_UUID,
        notebook=True
    )

    # Apply constraints if any
    for constraint_name, constraint_value in scenario_params['constraints'].items():
        # Modify model constraints here if needed
        pass

    results = es.calc()
    results_dict[scenario_key] = results

    # Print key metrics
    if 'TotalCost' in results.variables:
        total_cost = results.variables['TotalCost']
        print(f"Total Cost: {total_cost}")

    if 'GWP_tot' in results.variables:
        gwp = results.variables['GWP_tot']
        print(f"Total GWP: {gwp}")

# Compare scenarios
print(f"\n{'='*60}")
print("SCENARIO COMPARISON")
print(f"{'='*60}")

comparison_data = []
for scenario_key, results in results_dict.items():
    row = {
        'Scenario': scenarios[scenario_key]['name'],
        'Total Cost': results.variables.get('TotalCost', 'N/A'),
        'GWP': results.variables.get('GWP_tot', 'N/A')
    }
    comparison_data.append(row)

comparison_df = pd.DataFrame(comparison_data)
print(comparison_df.to_string(index=False))
```

## Postprocessing and Visualization

```python
from energyscope.energyscope import Energyscope
from energyscope.models import core
import pandas as pd
import matplotlib.pyplot as plt

PRIVATE_LICENSE_UUID = "<REPLACE_WITH_YOUR_LICENSE_UUID>"

# Run optimization
es = Energyscope(
    model=core,
    solver_options={'solver': 'gurobi'},
    license_uuid=PRIVATE_LICENSE_UUID,
    notebook=True
)
results = es.calc()

# Access solution data
variables = results.variables

# Example 1: Extract and plot installed capacities
if 'F_max' in variables:
    capacities = variables['F_max']
    capacities_df = pd.DataFrame(capacities)

    # Plot technology capacities
    fig, ax = plt.subplots(figsize=(12, 6))
    capacities_df.groupby('Technology')['Capacity'].sum().sort_values(ascending=False).plot(
        kind='bar', ax=ax, color='steelblue'
    )
    ax.set_title('Installed Capacities by Technology')
    ax.set_ylabel('Capacity (MW)')
    ax.set_xlabel('Technology')
    plt.tight_layout()
    plt.show()

# Example 2: Analyze hourly generation profiles
if 'F_t' in variables:
    hourly_flows = variables['F_t']

    # Plot generation profile for a week
    weekly_data = hourly_flows.iloc[:168]  # First 168 hours (1 week)

    fig, ax = plt.subplots(figsize=(14, 6))
    for tech in weekly_data['Technology'].unique():
        tech_data = weekly_data[weekly_data['Technology'] == tech]
        ax.plot(tech_data.index, tech_data['Flow'], label=tech, marker='o')

    ax.set_title('Hourly Energy Generation - Weekly Profile')
    ax.set_ylabel('Energy Flow (MWh)')
    ax.set_xlabel('Hour')
    ax.legend()
    plt.tight_layout()
    plt.show()

# Example 3: Cost breakdown analysis
if 'Cost_breakdown' in variables:
    costs = variables['Cost_breakdown']
    costs_by_tech = costs.groupby('Technology')['Cost'].sum().sort_values(ascending=False)

    # Pie chart
    fig, ax = plt.subplots(figsize=(10, 8))
    costs_by_tech.plot(kind='pie', ax=ax, autopct='%1.1f%%')
    ax.set_title('Cost Distribution by Technology')
    ax.set_ylabel('')
    plt.tight_layout()
    plt.show()

# Export results to CSV
capacities_df.to_csv('energyscope_capacities.csv', index=False)
hourly_flows.to_csv('energyscope_hourly_flows.csv', index=False)
```

## Custom Model Modifications

```python
import amplpy

# Step 1: Load base model
ampl = amplpy.AMPL()
model_path = "path/to/your_project/"

ampl.read(model_path + "ESTD_model_core.mod")
ampl.readData(model_path + "ESTD_12TD.dat")
ampl.readData(model_path + "ESTD_data_core.dat")

# Step 2: Modify parameters before solving
# Example: Set emission limit
gwp_limit = ampl.getParameter("GWP_limit")
gwp_limit.set(1000)  # Limit to 1000 tonnes CO2

# Example: Enforce minimum renewable energy share
renewable_min = ampl.getParameter("min_renewable_share")
renewable_min.set(0.60)  # Minimum 60% renewable

# Example: Modify technology costs
capex = ampl.getParameter("CAPEX")
# Increase nuclear cost by 20%
capex.setValues({('nuclear',): 5000 * 1.2})

# Step 3: Solve with custom parameters
ampl.setOption("solver", "gurobi")
ampl.solve()

# Step 4: Check and export results
status = ampl.getOption("solve_result")
print(f"Solve status: {status}")

if status == "solved":
    total_cost = ampl.getVariable("TotalCost")
    print(f"Optimal Total Cost: {total_cost.get().value()}")

    # Export results
    assets = ampl.getVariable("F_max")
    assets_df = assets.getValues().toFrame()
    assets_df.to_csv('custom_model_results.csv')
```

## Example: National Energy System Scenario

```python
# Example: Switzerland 2050 Net-Zero Scenario
# Optimize energy system to achieve net-zero emissions

config = {
    "region": "Switzerland",
    "target_year": 2050,
    "scenario": "net_zero_2050",
    "sectors_covered": ["electricity", "heating", "mobility", "industry"],
    "constraints": {
        "net_emissions": 0,  # kg CO2/year
        "renewable_share": 1.0,  # 100% renewable/carbon-neutral
        "nuclear_allowed": False,  # Optional: ban/keep nuclear
        "import_limit": 0.10  # 10% max import
    }
}

# Simplified demand estimate
demand_2050 = {
    "electricity": 45_000,  # GWh/year (vs 60 GWh today)
    "heating": 35_000,  # GWh/year (reduced via efficiency)
    "mobility": 15_000,  # GWh/year (all electric/hydrogen)
    "industry": 12_000   # GWh/year (electrified/hydrogen)
}

# Available technology options
technologies = {
    "solar_pv": {"cost_eur_per_kw": 800, "potential_gw": 15},
    "wind_onshore": {"cost_eur_per_kw": 1200, "potential_gw": 10},
    "wind_offshore": {"cost_eur_per_kw": 2000, "potential_gw": 5},
    "hydro": {"cost_eur_per_kw": 3000, "potential_gw": 8},  # Existing capacity
    "geothermal": {"cost_eur_per_kw": 5000, "potential_gw": 2},
    "battery_storage": {"cost_eur_per_kwh": 150, "potential_gwh": 20},
    "hydrogen_storage": {"cost_eur_per_kwh": 50, "potential_gwh": 100},
    "heat_pump": {"cost_eur_per_kw": 1000, "cop": 3.5},
    "electric_boiler": {"cost_eur_per_kw": 200, "efficiency": 0.95}
}

print("EnergyScope Switzerland 2050 Scenario")
print("=" * 60)
print(f"Target: Net-zero emissions energy system")
print(f"Annual demand: {sum(demand_2050.values()):,.0f} GWh")
print(f"Renewable target: {config['constraints']['renewable_share']*100:.0f}%")
print(f"\nAvailable technologies:")
for tech, params in list(technologies.items())[:5]:
    print(f"  • {tech}: {params.get('potential_gw', params.get('potential_gwh', 'N/A'))}")
print(f"  ... and {len(technologies) - 5} more technologies")
print("\n✓ Model ready to optimize with EnergyScope solver")
```

# Data

## Input Requirements

### Demand Profiles
- Hourly electricity demand (kWh/h) for all years
- Hourly heating demand (kWh/h) for space heating and DHW
- Mobility demand (vehicle-km or energy demand)
- Industrial process demand and feedstock requirements

### Technology Data
- Installation costs (€/kW)
- Operating and maintenance costs (€/kWh)
- Efficiency ratings or COP
- Lifetime and degradation
- Hourly availability profiles (solar irradiance, wind speed, etc.)

### System Constraints
- Renewable energy targets (%)
- Emissions limits (kg CO2/year)
- Grid interconnection capacity
- Resource availability (land, biomass, minerals)
- Policy and regulatory requirements

### Reference Locations
- Local solar potential and wind resources
- Hydroelectric capacity and flexibility
- Biomass and waste availability
- Grid interconnection points

## External Resources

### Documentation
- [EnergyScope Main Library](https://library.energyscope.ch/latest/) - Latest documentation
- [EnergyScope ReadTheDocs](https://energyscope.readthedocs.io/en/master/) - Full model documentation
- [GitHub Repository](https://github.com/energyscope/EnergyScope) - Source code and issues
- [Gallery of Applications](https://library.energyscope.ch/latest/es_gallery/generated/gallery/) - Real-world examples

### Model Versions
- **v2.1.2** (Latest): Current stable version
- **v2.0.0**: Previous major release
- **Python wrapper**: Advanced pre/post processing with CPLEX/Gurobi
- **GLPK version**: Open-source solver option

# Examples

## Example 1: Switzerland Energy Transition
**Scenario**: Achieve 60% renewable energy by 2035

```
Baseline (2020):
  - Total demand: 280 TWh/year
  - Renewable share: 25%
  - CO2 emissions: 35 MtCO2/year

Optimized (2035):
  - Solar PV: +45 GW capacity
  - Wind: +5 GW capacity
  - Heat pumps: Replace 70% of gas boilers
  - Grid storage: 15 GWh battery capacity
  - Result: 60% renewable, -45% emissions
```

## Example 2: Regional District Heating Transition
**Scenario**: District becomes carbon-neutral by 2040

```
Current (2024):
  - 2,500 residential units
  - 65% gas boilers, 35% individual heat pumps
  - Annual emissions: 18,000 tCO2

Optimized (2040):
  - District heating from waste heat + solar thermal
  - 100% heat pump connected to district
  - Thermal storage: 500 MWh capacity
  - Result: Carbon-neutral, 15% cost reduction
```

## Example 3: Industrial Sector Decarbonization
**Scenario**: Steel mill switches to green hydrogen

```
Current process:
  - Natural gas-fired furnace: 500 MW thermal
  - Annual emissions: 250 ktCO2

Green hydrogen option:
  - Hydrogen furnace: 450 MW
  - Hydrogen source: Electrolysis + renewable grid
  - Cost impact: +20% CAPEX, -10% OPEX over 20 years
  - Result: 100% emission-free production
```

# Tone

The EnergyScope Agent communicates with:
- **Scientific rigor**: Precise energy balances and technical parameters
- **Policy clarity**: Clear cost-benefit analyses and scenario impacts
- **Strategic perspective**: Long-term implications and roadmap options
- **Data transparency**: All assumptions and sensitivity clearly documented

Example response:
> "For Switzerland's 2050 net-zero target, EnergyScope recommends deploying 25 GW of solar PV and 50 GWh of battery storage. This achieves 100% renewable electricity with a total system cost of €180 billion (€2,400/person). Key risks: mineral supply chain for batteries; critical sensitivity to wind resource potential. Confidence: 78%."

# References

This agent is built on the EnergyScope modeling framework developed collaboratively by EPFL (Switzerland) and UCLouvain (Belgium). Key references include:

- **Limpens et al. (2019)**: "EnergyScope TD: An open-source energy model for Belgium, Switzerland and Europe" - Applied Energy
- **Model versions** and applications documented in [Releases](https://library.energyscope.ch/latest/models/)
- **Community contributions**: GitHub discussions and peer-reviewed extensions
- **Policy applications**: Used by Swiss Federal Office of Energy (SFOE) and other agencies

See `biblio.bib` (ipeseai post `EnergyScope`) for comprehensive bibliography managed through Zotero.
