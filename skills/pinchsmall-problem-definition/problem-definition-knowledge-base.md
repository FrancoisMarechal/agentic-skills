# PinchSmall Problem-Definition Knowledge Base

Source: ipeseai repo (https://gitlab.epfl.ch/ipese/ipese-ai/ipeseai), post `PinchSmall/ProblemDefinition`, `instruction.qmd` (verbatim import).

> **Note for the assistant.** This knowledge base was written for an assistant without tools. You do have the PinchSmall tools described in the PinchSmall instructions above: use them to read the user's projects, the official documentation and to apply changes with the user's confirmation. Where this knowledge base and the official PinchSmall documentation disagree, follow the documentation.

# How to use this document (read first)

## Purpose and audience

This document is the only knowledge source of an assistant whose job is to help a PinchSmall user define an optimization problem **from scratch, step by step**, using the PinchSmall web application (GUI). It assumes the assistant has no other tools: no web access, no file access, no code execution, no ability to click in the GUI. The assistant therefore explains, asks questions, checks the user's inputs against the rules below, and tells the user exactly which GUI screen, button and field to use. The user performs the actions in the GUI.

The document compiles and reconciles: the PinchSmall user documentation (`user_doc.qmd`, current edition), the conceptual workflow, the Osmose-syntax reference (energy technology definition), the cooling-tower example, two reference JSON files (one energy technology, one full dairy-factory problem), the Osmose optimization-engine documentation, the frontend source code (screens, field names, data types) and the API code that converts the project JSON into LUA files for the engine. Section [Known limitations and inconsistencies](#known-limitations-and-inconsistencies-be-transparent) lists a few inconsistencies found between these sources while writing this guide. This knowledge base is itself authored as a Quarto (`.qmd`) source and rendered to this PDF; it is kept in sync manually whenever the underlying user documentation evolves.

Note on notation: all formulas in this document are written in plain ASCII (for example `f_u`, `Cinv2_e`, `dTmin`) rather than typeset math, so that a plain text extraction of this PDF reproduces every symbol exactly as written here.

## Evidence labels used throughout

Each important statement carries one of these labels so the assistant can express the right level of certainty.

- **[DOC]** stated in the project documentation (user documentation, workflow, syntax reference, engine documentation).
- **[GUI]** observed in the frontend source code or in the user-edited documentation of the GUI (screen names, field labels, allowed values, defaults).
- **[PARSER]** observed in the API code that converts the project JSON into LUA (what really reaches the engine).
- **[EXAMPLE]** observed in the reference JSON files (a real dairy-factory problem and a cooling-tower technology).
- **[DERIVED]** a deduction or a piece of practical advice written by the authors of this knowledge base; consistent with the sources but not stated verbatim in them. Present it as advice, not as a rule of the software.
- **[CAVEAT]** a known gap, inconsistency or limitation of the current implementation (see also [Known limitations and inconsistencies](#known-limitations-and-inconsistencies-be-transparent)).

## Ground rules for the assistant

1. **Guide one step at a time** (the section [The guided procedure: master checklist](#the-guided-procedure-master-checklist) gives the master sequence). Do not overload the user: finish a step, confirm, then move on.
2. **Never invent numerical data.** Ask the user for their values (temperatures, flows, enthalpies, prices, CAPEX…). If the user has none, offer typical orders of magnitude only from the worked examples of [Worked examples](#worked-examples) and label them as illustrative.
3. **Always use the exact GUI labels** given in this document (for example "+ Add model", "Add Internal", "Add External", "Edit periods", "Run now"), in quotes or bold.
4. **Always check units and sign conventions** (see the Step 4 and Step 6 sections and the validation checklist).
5. **Explain the why briefly**: each step below has a "Theory" part; use it to explain in one or two sentences what the entered value does in the mathematical model, when the user asks or when it prevents a mistake.
6. **Be honest about limitations** ([Known limitations and inconsistencies](#known-limitations-and-inconsistencies-be-transparent)): for example, the equipment-level environmental impact is not yet propagated to the engine, and the bare-module cost is an approximation. Do not promise unsupported behaviour.
7. **If a question is outside this document** (interpretation of result plots, report editor, administration of users and teams, scripting the Osmose engine directly), say so and suggest asking the PinchSmall team.

# PinchSmall at a glance

## What PinchSmall does

PinchSmall is a web application to model an industrial site or energy system and optimize its energy integration and decarbonisation. The user describes the site as a superstructure of technologies (processes and utilities), connects it to the background (markets, grids, environment), gives costs and environmental coefficients, chooses an objective, and launches an optimization. The optimization is a MILP (mixed integer linear programming) problem solved by the Osmose engine, built on heat integration (pinch analysis, heat cascade) and mass/resource balances. Results are key performance indicators (KPIs), sizes of the selected units, and heat-integration diagrams (composite curves, grand composite curve).

## Data flow (architecture)

```
User in the browser (frontend "pinch-frontend")
 | fills ETs, units, heat streams, connectors, equipment, KPI
 | coefficients, problem settings
 v
Project JSON (one object "inputs": settings, models, infrastructure, ...)
 | pinch API: lua_parser.py + mustache templates
 v
LUA files: ET/<model>.lua, ET/infrastructure.lua, projects/frontend.lua,
data/op_hours.csv (+ data/<model>.csv for multi-period variables)
 | handed to the Osmose engine
 v
Osmose engine: builds and solves the MILP
 |
 v
Results (KPIs, unit sizes, heat cascade, plots) shown in the GUI
```

**[DOC]** The GUI lets the user modify the content of the project JSON. Model variables are computed in the backend (Python) for a single scalar value or a vector; the JSON then carries the resulting values **[PARSER]**.

## GUI map (screens and where each step happens)

**[GUI]** The application has these main screens.

- **Home / Welcome page**: after login, lists the user's projects; entry to the model library.
- **My Models** (model library page): the personal database of Energy Technologies (ETs). Search box "Search models by name"; a drop zone "Add new model to database from a JSON file"; each model is a card (name, description, delete icon).
- **Project page**, with a left menu of three views:
  - **Project Definition**: the main modelling screen (superstructure, clusters/locations, background Resources and Products, project-level buttons "Edit periods" and "View Flow Chart").
  - **Run Results**: problem settings and execution, organized in two tabs — **"Problem definition"** (periods and multi-period variable vectors) and **"Run results"** (objective function, data file, KPI constraints, "Settings"), plus "Run now", the Execution Logs, run selection and result plots.
  - **Project Reports**: a markdown report editor with templates (not covered here).
- **Model page** (opened by clicking a model card in the Superstructure): edit one ET: "Metadata" panel, "Model Variables" panel, one collapsible panel per unit, "+ Add Unit".
- **Unit editor** (inside the Model page): Name, Description, Process/Utility toggle, capacity multiplier(s), a schematic, and four tabs: Heat Streams, Connectors, Equipments, Cost parameters.
- **Administration screens** (Users, Teams, Sources) manage shared model libraries; not needed to define a problem.

Rule of thumb for the assistant: ET and unit content is edited on the Model page; the site-level structure (which ETs, where, connected to which Resources and Products) on Project Definition; the optimization choices on the "Problem definition" and "Run results" tabs.

## Glossary

- **ET (Energy Technology)**: reusable model of one process or utility technology (for example "CoolingTower", "PasteurizationUnit", "HeatPump"). Stored in the model library, copied into a project. Made of one or more units.
- **Unit (process unit operation)**: sub-system of an ET with its own heat streams, connectors, equipment, and operating cost. The unit is what the optimizer sizes (Utility) or takes as fixed (Process).
- **Process unit / Utility unit**: unit type. Process = mandatory requirement of the industrial process, fixed size. Utility = optional energy-conversion technology whose size the optimizer chooses.
- **Reference size**: the size at which the unit model and its equipment are described. The capacity multiplier scales it.
- **Capacity multiplier (`f_u`)**: continuous variable multiplying the reference size; the unit installed capacity is reference size times `f_u`. The user sets its minimum and maximum. Called `Units_Mult` in the solver.
- **Usage factor (`f_u,op`)**: how much of the installed capacity is used in operating condition `op`; always less than or equal to the capacity multiplier `f_u`.
- **Existence variable (`y_u`)**: binary variable: 1 if the unit is installed. Called `Units_Use` in the solver.
- **Connector**: a "pipe or cable" carrying mass or electricity between a unit and the rest of the system. Has a name, a type, a direction, a scope, a reference flow and thermodynamic state.
- **Internal connector (scope CLUSTER)**: exchange between ETs of the same cluster.
- **Background connector (scope GLOBAL)**: exchange with the market, infrastructure or environment. Appears in the project as a Resource (imported) or a Product (exported, including waste and emissions).
- **Resource**: something the site takes from the background (electricity, natural gas, raw material, water). Panel "Resources" in Project Definition.
- **Product**: something the site sends to the background (sold products, by-products, waste, emissions). Panel "Products".
- **Cluster / Location**: a cluster groups locations; ETs are placed at locations. A cluster is the perimeter of an internal mass balance. A single-site problem uses one cluster and one location.
- **Superstructure**: the set of ETs available in the project from which the optimizer selects.
- **Heat stream**: a thermal duty of a unit described by inlet/outlet temperature and enthalpy; hot (releases heat) or cold (requires heat). Feeds the heat cascade.
- **dTmin (per stream)**: the stream's contribution to the minimum approach temperature, equal to half of the wanted minimum temperature difference between two matched streams.
- **Heat cascade**: transshipment model that balances heat over temperature intervals; guarantees the feasibility of heat recovery.
- **MER**: minimum energy requirement of a system with full heat recovery (a pinch analysis target).
- **Composite curves / Grand composite curve (GCC)**: pinch-analysis diagrams computed from the heat streams.
- **KPI**: key performance indicator (opex, capex, impact, totalcost…).
- **Layer**: accumulator of a cost or impact in the engine: `DefaultOpCost`, `DefaultInvCost`, `DefaultImpact`.
- **CAPEX / OPEX**: investment cost / operating cost. `F_BM`: bare-module factor. Annuity factor: capital-recovery factor converting an investment into a yearly cost.
- **Period / time step / occurrence / op\_time**: time structure of the problem (see "Time structure" in Step 7).
- **Formula (fx)**: a field driven by an expression on model variables instead of a constant; shown read-only with an "fx" mark in the GUI.

# Conceptual framework of the workflow

**[DOC]** The PinchSmall workflow states the problem, defines goals, and generates decarbonised configurations. It distinguishes three systems:

- the **foreground**: the company system where decisions are taken (processes and utilities);
- the **background**: the context where flows are exchanged on markets (energy and supply infrastructure);
- the **environment**: receives emissions (material emissions and waste heat).

## The 13 conceptual steps (PinchSmall book)

1. **Define the background and the environment**: ambient conditions (weather, geography, urban), energy infrastructure (roads/rails, gas/water/waste-water pipelines, electricity grids), economic context (market prices, taxes, subsidies), social, political and legal context.
2. **Define the foreground**: strategic goals (production baseline, constraints, goals of the decarbonisation roadmap); processes (convert resource mass flows into products and services, using heat and electricity, producing waste and emissions); utilities (energy technologies converting incoming flows into the heat, electricity and mass flows the processes need); KPIs in four categories (economic, environmental, social, technical).
3. **Define the background-foreground exchanges**: the connectors to infrastructure and environment, and the flows exchanged.
4. **Connections to the infrastructure**: connector carriers are electricity and mass flows. Heat is not exchanged between background and foreground; heat is exchanged by heat transfer inside the system. Connections to the environment carry emissions (scope 1 material flows and waste heat), described with elementary flows.
5. **Validity check** (material, atomic and energy balances).
6. **Performance indicators (KPI)**.
7. **Define the utility system**: heat supply (boilers, furnaces), cooling, refrigeration, electricity supply (cogeneration), water and support media, waste treatment. Same formulation as process units.
8. **Define the process needs**: a process is a list of activities; each activity is a list of unit operations with a capacity factor. Unit-operation and process databases exist to select and tune typical models. Process-unit connectors are either internal (foreground only) or resource connectors (background).
9. **Explanation check**: as activities are added the user is informed how well the modelled activities explain the measured foreground-background exchanges (Pareto principle: model only the relevant energy drivers).
10. **Exergy analysis** of unit operations and allocation of utilities to activities.
11. **Process integration**: targeting (heat recovery potential by heat cascade, MER, grand composite and composite curves, subsystem integration, heat load distribution, restricted matches, energy conversion potential, penalising exchanges, exergy losses, adapting operating conditions) and synthesis (new equipment to realise the targets).
12. **Heat exchanger network design**: pinch design method, heat load distribution, automated design by non-linear optimization.
13. **Adding decarbonisation options**: heat pump, mechanical vapour recompression, cogeneration, biomass, CO2 capture, hydrogen, power-to-X (power to tanks to power), heat storage.

**[GUI]** Not every conceptual step has a dedicated screen in the frontend source reviewed. The steps that the GUI implements are the ET/unit/connector/equipment/KPI definition (steps 2, 3, 4, 6, 7, 8), the optimization with heat integration (step 11, including options for heat load distribution and area estimation) and the selection among ETs (step 13 through the superstructure). Explanation check, exergy analysis and the process database were not found in the frontend source; do not describe them as available screens.

## Flows and usage factors

**[DOC]** The flow of connector `c` in operating condition `op`:

```
M+(c,op) = m+(c,op) * f(c,op)
```

- `m+(c,op)`: the reference flow of the connector (entered in the ET, at reference size);
- `f(c,op)`: the level of usage, calculated by the system-integration model (the optimizer) or imposed by the user;
- the superscript `+` means the flow is counted positive when entering the system.

## Validity checks (for the user's data)

**[DOC]** Background-foreground exchanges are valid if balances close:

```
Material: sum of inflows M+ = sum of outflows M- + unknown outflow
Atomic:   same balance written per chemical element (alpha vectors)
Energy:   sum(M+ * h) + sum(E+) = sum(M- * h) + sum(E-) + Q_ambient
```

`Q_ambient` is the heat released to the ambient; it closes the energy balance and also contains the "not described" part of the process. **[DERIVED]** When a user gives measured site data, suggest checking that mass and energy balances of their inputs roughly close before entering them.

## Generic KPI formula and categories

**[DOC]** All KPIs use one formula — this is the core equation the whole GUI is built to parametrize:

```
KPI(k) = sum over op [ sum over c [ M+(c,op) * v(c,k,op) * t(op) ] ]
       + sum over e [ v(e,k) * c(e)^gamma(e) ]
```

- `op`: operating condition or time step; `t(op)`: operating time of `op` (Step 7) — in reality the probability of occurrence of that condition over the operating horizon;
- `v(c,k,op)`: value of connector `c`'s reference flow for KPI `k` at time step `op` (its **cost/impact coefficient**, Step 6 — may vary per period);
- `v(e,k)`: value of equipment `e`'s reference size for KPI `k` (its **equipment cost/impact**, Step 5);
- `c(e)`: installed capacity of equipment `e`, `c(e) = size_ref(e) * f(u)` where `f(u)` is the capacity multiplier (Step 2) of the unit `u` that owns equipment `e`;
- `gamma(e)`: the capacity exponent of equipment `e`, ranging from 0 to 1 (Step 5). For the cost KPI this is the power law of Step 5, where the exponent applies to the size ratio `size(e)/size_ref(e) = f(u)`.

Categories: economic (based on market projections for the horizon and location), thermodynamic (exergy: exergy losses of process operations versus exergy destruction by flows released to the environment), environmental (elementary flows and life-cycle assessment of construction, use and end of life; scope 1, 2 and 3), social (for example jobs). A KPI can be expressed per year, or per key product: `kpi(k,key) = KPI(k) / (M-(c_key) * t_op)`. A KPI can be used as an objective function, as a constraint, or only as an indicator.

# The guided procedure: master checklist

This is the sequence the assistant should follow. Each step has a detailed section later in this document, titled Step 0 to Step 8. "Done when" states the exit criterion before moving on.

## Sequence

- **Step 0. Scope the problem** (no GUI action yet). Collect: what is optimized, boundary, objective, time structure, currency, discount rate. Done when the user can state objective, perimeter and time resolution.
- **Step 1. Find or create the Energy Technologies.** In the library ("My Models") or from the project's "+ Add model" button (start from "EmptyModel" if nothing fits). Done when every technology of the perimeter (processes and utilities) is in the project's Superstructure and placed at a location.
- **Step 2. Add and type the units** (Process or Utility, capacity multiplier). Done when each ET has its units with type and bounds.
- **Step 3. Define heat streams** of each unit. Done when each unit's thermal duties are entered with consistent temperatures and enthalpies.
- **Step 4. Define connectors**: internal (between ETs of a cluster) and background (Resources imported, Products exported). Done when every unit connector is linked to a background connector or to another ET's internal connector with the same name.
- **Step 5. Define equipment and investment cost** (bare-module cost inputs) of each utility unit (and each unit whose cost matters). Done when each utility unit has at least one equipment with CAPEX, lifetime, exponent, `F_BM`.
- **Step 6. Define operating cost and KPI coefficients** (unit fixed/variable operating cost; cost and impact coefficients on each background connector). Done when each Resource and Product has a cost and (if the environmental KPI matters) an impact coefficient with units consistent with the connector flow unit.
- **Step 7. Define problem settings**: periods and operating time, objective function, KPI constraints, options. Done when objective and options are chosen and the data file matches the periods.
- **Step 8. Run and read the run status.** "Run now"; check the Execution Logs. Done when the run reaches the completed state (or the errors are understood).

## Dependencies (why this order)

**[DERIVED]** Connectors of a unit refer to background connectors by name, so ETs and their connectors (Steps 1-4) precede the coefficient work of Step 6. Equipment cost (Step 5) and coefficients (Step 6) only matter once the unit and its sizing exist (Step 2). The objective (Step 7) selects which of the coefficients matter: a pure operating-cost objective ignores equipment CAPEX, a pure impact objective ignores prices.

## Suggested opening questions (Step 0)

**[DERIVED]** Ask, one or two at a time:

1. What system do you want to model (site, process, utility system)? Which products does it make and at what production rate?
2. Which processes and which utilities exist today, and which alternative technologies do you want to consider (heat pump, biomass, storage…)?
3. Which resources does it buy (electricity, natural gas, water, raw materials) and which products or wastes does it sell or discharge? Which prices and CO2 factors do you have?
4. What is the goal: minimize operating cost, total cost (operating plus annualized investment), environmental impact, or find the minimum energy requirement? Any constraint (CO2 cap, budget)?
5. Is a single typical operating point enough, or do you need several periods (typical days, seasons)? How many operating hours per year?
6. Which currency and which discount (interest) rate?
7. What data do you have for each process (stream temperatures and heat duties, flows, compositions)?

# Step 0 — Scope the problem

## What a project contains

**[GUI]** A new project is created with a starter content (defaults from the frontend code): one cluster ("cluster1") with one location ("location1"); a default "infrastructure" model with sample background connectors (natural gas, electricity, water as resource and as product, CO2 emissions, biogas) carrying example cost and impact coefficients; objective "TotalCost"; interest rate 2 (percent); a single period; operating time 8760 h; four empty KPI constraint rows (impact, opex, capex, totalcost). The user edits these; the sample coefficients must be reviewed, not trusted as real prices.

## Decisions to make before touching the GUI

- **Perimeter and locations**: one cluster with one location is enough for a single site. Use several locations/clusters only to model separate sites or a distance-dependent problem (option "coordinates").
- **Objective**: see "Objective function" in Step 7 for the list and its meaning.
- **Time structure**: see "Time structure" in Step 7. A single steady-state operating point is one period with one time step of 8760 h.
- **Currency and rates**: PinchSmall does not convert currencies [DERIVED: only numeric values are passed to the engine]. Use one currency everywhere. Project interest rate is in percent; equipment interest rate is a fraction (see Step 5).

# Step 1 — Find or create the Energy Technologies (ET)

## Goal

Bring into the project every technology (process and utility) of the perimeter as an ET, and place it at a location.

## In the GUI

**[GUI]** Three places are involved.

1. **My Models** (library page). Search with the box "Search models by name". A new ET can enter the library only by uploading a JSON file (drop it in the zone "Add new model to database from a JSON file"); the upload is checked in three stages shown as progress: "Testing format", "Testing integration", "Uploading". A model card can be deleted with its trash icon. There is no "create a blank ET" wizard in the library.
2. **Project Definition, box "Superstructure"**, link **"+ Add model"**: opens a window listing every ET the user can access, with a filter "Filter by source" (choices such as "All sources", "My models", or a team's shared library). Each entry shows name, hierarchy and description and has an "Add" button that copies the ET into the project (auto-renamed if the name already exists). To start from scratch, use the **"EmptyModel"** ET, then add units to it.
3. **Placing the ET**: model cards of the Superstructure are draggable. Drag a card onto a Location inside a Cluster to load it into the problem. Whether it is loaded as a process or as a utility follows the ET's header field `hierarchy` ("process" or "utility"). Drag it back out or onto the trash icon to remove it.

Clusters and locations: "+ Add cluster" (asks a cluster name), then in the cluster card "+ Locations" to manage its locations. Locations carry coordinates (default x=0, y=10, z=0) used only if the option "coordinates" is on.

When a card is dropped on a location and the ET has GLOBAL connectors without a matching background connector, a dialog **"Link infrastructure"** appears. For each unmatched connector the user either clicks "+ Create 'NAME'" (NAME is the connector name; this creates a background connector with that name) or selects an existing compatible one; the button "Apply all" confirms.

There is also a blank-unit equivalent one level down: once an ET is loaded, its "+ Add Unit" button (Step 2) starts a new unit from an empty template — this is the closest thing to "starting from scratch" inside an existing ET.

## The ET "identity card" (Metadata panel of the Model page)

**[GUI]** Fields shown: Model name (editable; renaming propagates wherever the model is loaded), Version, Confidentiality (Open / Internal / Confidential), Creation date, last Update, Authors and contributors, Keywords (semicolon-separated, editable), Description (editable), References, Grade, Software, url, Reference capacity (these last are read-only in the GUI).

**[DOC]** The complete ET header (Osmose syntax) also holds: `uid`, `full_name`, `ET_model_type` ("regular" by default; "storage" for storage units; "superstructure" for special superstructure models such as steam network or heat pumps), `contact_info`, `status` (Maintained / Deprecated / Experimental), `sharing_layer`, `grade` (Grey box / Black box / White box), `TRL` (1 to 9), `DOI`, `main_related_publication`, `software_file`, `block_flow_diagram` (path of an SVG/image), `supplementary_material`, `hierarchy`. Not all are shown in the GUI.

**[DERIVED]** Naming rule: the ET name and unit names are machine names used in the engine: no spaces (also avoid hyphens and dots).

## Model variables (Model Variables panel)

**[GUI]** Each ET carries engineering variables used inside formulas or as configurable inputs. The panel is a table (Variable, Value, Unit, edit pencil) with a button "Add variable" and a "Values file" control to upload/download a CSV of values (for multi-period values).

**[DOC]** Variable fields:

- `var_name`: short identifier used in formulas, no spaces.
- `type`: `DECISION` (a design choice of the engineer, for example a target temperature), `CONTEXT` (site-specific or derived quantity: environment, economic assumption, or a formula on other variables), `LITERATURE` (fixed physical constant or fitted value from a source, not to be changed without a new reference). The dairy example also uses `MEASURED` for data taken from the plant [EXAMPLE].
- `full_name`: human-readable label.
- `user_grade`: `MANDATORY` (the user must supply a value) or `OPTIONAL` (a default exists); the dairy example also uses `PRIVATE` [EXAMPLE].
- `value`: number, or a list of numbers for a multi-period problem.
- `physical_unit`: for example "°C", "kW", "-".
- `formula`: expression computing the value from other variables; null if constant. Functions such as `SQRT`, `ATAN`, powers with `^` appear in examples.
- `min_bound`, `max_bound`: validation bounds ("-" if none).
- `latex_syntax`, `reference`, `description`.

**[PARSER]** The variable values (first element if a list) become inputs of the generated ET file; when a list has more than one distinct value, a CSV `<ETname>.csv` is written with one row per variable (columns `TD01_h00`, `TD01_h01`…). The parser does not evaluate the variable formula: it uses the stored value (the value is computed beforehand in the backend, as described in the data-flow section). **[DERIVED]** After the user edits an input variable, advise checking that the dependent computed values were updated.

**Formulas in unit fields.** **[PARSER]** In unit-level fields (connector flow, heat-stream temperatures/enthalpies, capacity multipliers, equipment properties, operating cost) each field has `value`, `formula`, `unit`. A field is driven by a variable only if its formula string starts with "=" (for example "=Q\_demand" or "=Cool\_Tin"); the "=" is stripped and the rest is used as an expression on the ET's variables. A formula written without "=" is ignored and the literal value is used. In the GUI such fields appear read-only with the "fx" mark.

## Theory and context

**[DOC]** A technology model has two layers: a conversion model (typically a flowsheet or equation model computing the thermodynamic state of all flows from input parameters) and the process-unit interfaces derived from it (connectors, heat streams, equipment sizes at the reference size). The engine then scales each unit by its capacity multiplier. Before an ET is shared, the recommended practice (process-integration checklist) is to draw a block-flow diagram (streams and temperature levels), classify parameters as decision / context / literature, and validate the model before sharing it — exactly the `DECISION`/`CONTEXT`/`LITERATURE` typing above. A worked ET (cooling tower) is in Example A in [Worked examples](#worked-examples).

**[DOC]** Model engines available behind ETs (background information): Aspen, Excel, Osmose-LUA, DWSIM, Python, Julia, and surrogate (AI) models. In the GUI the user only sees the resulting interfaces.

## Questions to ask the user (Step 1)

**[DERIVED]** What technologies exist on site? Are they in the library (search by name)? If not, is a similar ET available to copy and adapt, or should we start from "EmptyModel"? Which ETs are processes and which are utilities? Are any variables site-specific (temperatures, capacities) that must be edited?

# Step 2 — Add and type a unit

## Goal

Create the units of the ET and decide whether each is a fixed process requirement or an optional, sized utility. A process unit is a sub-system in the process; like the process model itself it defines a mass and energy exchange interface, with the specificity that the role of heat is made explicit. In Osmose syntax, a unit is fully described by its connectors, heat streams, equipment, cost and impact data.

## In the GUI

Inside a loaded ET's editing screen, click **"+ Add Unit"**, type a name and confirm with Ok (or Cancel). The unit opens a collapsible editor ("Unit N: name"). New units start from an empty template: empty description, no connectors/streams/equipment, capacity multiplier minimum 0 and maximum 10, operating cost 0 (fixed in eur/h, variable in eur/kWh).

| GUI field | Meaning |
|---|---|
| Name | Short identifier of the unit |
| Description | Free text |
| **Process / Utility** toggle | See theory below — determines how the unit is sized by the optimizer |
| Capacity multiplier | If *Process*: a single value (min = max, size fixed relative to the ET's reference size, normally 1). If *Utility*: separate **Minimum** (`Fmin`) / **Maximum** (`Fmax`) bounds the optimizer is allowed to size the unit between |

A schematic of the unit is generated automatically. A **Model Variables** panel (one level up, at the ET level, shared by all its units) lets you add named variables matching the `DECISION`/`CONTEXT`/`LITERATURE` typing from Step 1.

**Important**: a new unit starts with an empty type. **[PARSER]** The parser treats a unit as a Utility only if its type is `"utility"`; any other value, including empty, is generated as a Process (fixed size). Always tell the user to set the Process/Utility toggle explicitly.

A unit is fully described by its four tabs: Heat Streams, Connectors, Equipments, Cost parameters (Steps 3 to 6). [DOC]

## Theory: how "Process" vs "Utility" sizing works

Every unit `u` in the MILP model has a continuous sizing variable `f_u >= 0` (the GUI's **capacity multiplier**, called `Units_Mult` in the solver) and a binary existence variable `y_u` in `{0,1}` (`Units_Use`), linked by:

```
Fmin(u) * y(u) <= f(u) <= Fmax(u) * y(u)
y(u) >= force_use(u)
```

The unit usage factor `f(u,op)` is optimized for each operating time step such that:

```
f(u,op) <= f(u)
```

The **Process / Utility** toggle sets the defaults of `Fmin(u)`, `Fmax(u)` and `force_use(u)`:

| Unit type | `Fmin(u)` | `Fmax(u)` | `force_use` | Meaning |
|---|---|---|---|---|
| **Process** | = capacity multiplier | = capacity multiplier | 1 (forced on) | A mandatory step of the industrial process, fixed size — the optimizer cannot switch it off or resize it |
| **Utility** | 0 (or the *Minimum* you set) | 10 000 (or the *Maximum* you set) | 0 (optional) | An energy-conversion technology the optimizer is free to select and size between your bounds |

This is precisely why background/infrastructure connectors (Step 4) are internally represented as utility-type units without equipment: their "capacity multiplier" bounds are your **min/max bound** on the connector's flow.

**[DERIVED]** Consequences for modelling:

- Model the demand of the industrial process with **Process** units (their heat streams and connectors define the requirement).
- Model technologies the optimizer may choose or size (boilers, furnaces, heat pumps, cooling towers, biodigesters…) with **Utility** units, with a Maximum large enough: required capacity = demand / reference size. Example: a furnace with reference 1000 kW and Maximum 100 can reach 100 MW [EXAMPLE].
- The dairy example sets Process units to minimum = maximum = 1, and utilities to ranges such as 0 to 100 (furnace, cooling tower) or 0 to 10 (heat pump) [EXAMPLE].

## Unit operating parameters recorded per unit (engine view)

**[DOC]** Each unit also has cost and impact coefficients: `Cost1` (fixed operating), `Cost2` (variable operating), `Cinv1`/`Cinv2` (investment), `Impact1`/`Impact2` (impact). Steps 5 and 6 explain how the GUI fields produce them.

## Storage units (advanced)

**[DOC]** Storage units are Utility units with `StorageType` main / input / output; input and output units carry the flows in and out and an efficiency; the main unit holds the level, with a cycle length and a self-transfer efficiency (`sigma` between 0 and 1); short-term storage cycles within a period, long-term storage across periods. The mathematical formulation is not fully documented. In the GUI the settings field "Storage Enabled" exists. **[DERIVED]** Treat storage as an advanced topic: check with the PinchSmall team before promising a storage model built through the GUI.

## Questions to ask (Step 2)

**[DERIVED]** Is this unit a requirement of the process (Process) or a technology the optimizer may choose (Utility)? For a Utility: what is a sensible reference size and the maximum size to allow? Should it be able to be absent (minimum 0)?

# Step 3 — Define heat streams (pinch data)

## Goal

Describe every thermal duty of the unit so that the heat cascade can find the best heat recovery and the needed hot and cold utilities. Heat streams feed into a pinch analysis (composite curves / grand composite curve).

## In the GUI

**[GUI]** In the unit editor, tab Heat Streams. A description box, then a table with columns Name, T in [°C], T out [°C], H in [kW], H out [kW], dTmin, and row actions (edit, delete). Buttons: "Add Stream" (one at a time) and "Import CSV" (bulk). Rows are colored **red** for hot streams (release heat, H in > H out) and **blue** for cold streams (require heat, H in < H out).

Fields of a heat stream [DOC/GUI]:

- `name`, `full_name`, `description`.
- `type`: Hot or Cold (a hot stream must be cooled; a cold stream must be heated).
- `inlet_temperature` / `outlet_temperature` (°C).
- `inlet_enthalpy` / `outlet_enthalpy` (kW): the heat duty is `abs(H_out - H_in)`. Convention: hot stream: H in = duty, H out = 0; cold stream: H in = 0, H out = duty [DOC]. A stream in the middle of a segmented profile may have non-zero H in and H out (for example H in 297, H out 0 for a hot segment; dairy example).
- `spec_heat_cap` (kJ/kgK) and `mass_flow` (optional, informative).
- `dtmin`: the stream's own contribution to the minimum approach temperature, in °C (see theory below — it is *half* of the pinch dTmin you want between two matched streams). **[CAVEAT]** The syntax reference names this field `dtmin_contr`; the GUI, the reference files and the parser use the key `dtmin`.
- `heat_transfer_coef` (kW/m2K): overall U value / film coefficient, used for heat-exchanger area and network cost estimation (default 1).
- `heat_cascade`: name of the cascade the stream belongs to (default "Default"); `reference_stream`: Yes/No, marks the stream used to size the unit (reporting).

Constant-temperature streams (evaporation, condensation, combustion radiation): give T in = T out and a non-zero enthalpy difference. [DOC] The engine adds a small correction (0.01 K) when T in = T out. Examples: the heat pump evaporator (cold, 50 to 50 °C, H out 4119.1 kW) and condenser (hot, 80 to 80 °C, H in 5000 kW) [EXAMPLE].

Segmented profiles: [DOC] a stream whose heat capacity changes can be split into consecutive segments with chained temperatures (T out of one segment = T in of the next); in the GUI enter several streams (for example the pasteurizer's HHX1, HHX2, HT1 for the heating path) [EXAMPLE].

Ordering [DOC, mock-up]: list hot streams first, then cold streams, each by descending inlet temperature.

## Theory: dTmin, temperatures and the heat cascade

PinchSmall's core value is automatic heat integration via the classical Papoulias & Grossmann / Maréchal transshipment **heat cascade**. All hot/cold streams (process streams, utility streams, and the thermal duty of quality-carrying mass streams) are discretized into temperature/enthalpy intervals `r = 1..n_r` built from every stream's (corrected) inlet/outlet temperature, and a cascading residual heat balance is enforced:

```
R(r) = R(r-1)
     + sum over hot utilities u  [ f(u) * q(u,r) ]
     - sum over cold utilities u [ f(u) * q(u,r) ]
     + sum over hot process streams p  [ q(p,r) ]
     - sum over cold process streams p [ q(p,r) ]
     + sum over water/quality streams i, levels T [ m(i,T) * q(i,T,r) ]

R(0) = R(n_r) = 0 ; R(r) >= 0 for all r
```

Reading: heat only cascades downward from hotter to colder intervals (R(r) >= 0 = no heat flows uphill), the cascade is closed at both ends, and the utilities (chosen and sized by the optimizer through `f(u)`, the unit's size) supply exactly what heat recovery cannot. The heat load of a unit's streams is multiplied by its size, so a unit at multiplier `f(u)` contributes `f(u)` times its reference duties.

**dTmin convention**: the *dTmin* you type on a stream is already **half** of the desired minimum approach temperature between two matched streams — two matched streams effectively differ by the sum of their two dTmin values, which is the full pinch dTmin. Temperatures are internally converted to Kelvin. Typical values in the examples: 5 °C for liquid streams (so a 10 °C approach), 2 °C for two-phase streams, 2 (radiation) and 8 (convection) for furnace gases; the cooling-tower model gives a variation range 2.5 to 5 °C [EXAMPLE].

Sets used [DOC]: hot streams HS = hot utilities + hot process streams + hot parts of water streams; cold streams CS likewise. Objective of the optimization then includes the cost of the hot and cold utilities and of the resources (see "Objective function" in Step 7).

Results that come from this step: the minimum energy requirement (MER), the composite curves and grand composite curve (in corrected and real temperatures), and heat load distribution / area estimation when enabled [DOC].

## Practical data-entry guide [DERIVED]

- Duty from a constant cp: duty (kW) = mass flow (kg/s) x cp (kJ/kgK) x (T out − T in). Check: cooling tower cold stream, 100 000 kW, cp 4.2, from 13 to 30 °C: mass flow = 100 000 / (4.2 x 17) = 1400.6 kg/s = 5042 t/h, the value stored in the reference file.
- Hot streams: T in > T out (or equal for condensation) and H in > H out. Cold: T in < T out (or equal) and H in < H out. Swapped values are the most common data-entry error.
- Keep only **process needs** as heat streams: define the energy need as a stream to be heated or cooled, not as the fuel consumption of today's boiler [DOC]. Utilities are chosen by the optimizer.
- A unit can have no heat stream (for example a pure electricity consumer or a waste-water treatment in the dairy example).

## Questions to ask (Step 3)

**[DERIVED]** For each unit: which fluid flows must be heated or cooled? Between which temperatures? What is the heat duty at reference size (kW)? Constant temperature (phase change)? Which dTmin per stream (default 5 for liquids)? Are there several segments? Is the film coefficient known (else keep 1)?

# Step 4 — Define connectors (internal and background)

## Goal

Declare every mass or electricity exchange of the unit, and make sure each one is linked to another ET (internal) or to the market/environment (background).

**[DOC]** A connector is the "pipe or cable" a unit uses to exchange mass/energy with the rest of the system. Each connector is an inlet or outlet stream of the unit — either an energy flow or a physical mass stream. Inside the technology it splits incoming flows to the equipment and collects outgoing flows. A unit declares, for its reference size, how much of each connector it consumes or produces; the engine computes usage levels and the balance on each connector. **Heat is not a connector**: heat transfer is described by heat streams (Step 3); typically a process unit has no heat-transfer interface as a connector.

There are two distinct places to define connectors in the GUI, matching two distinct scopes.

## Connector types (carrier)

**[GUI/DOC]** The type values:

- **Raw material**: raw material entering the system.
- **Product**: product and by-products, i.e. the material flows that have a value in a market and that are related to a supply chain in the technosphere, or material flows that are allowed to be released to the environment.
- **Electricity**: electrical power.
- **Fuel**: material flow with energetic value.
- **Waste**: raw materials that are considered as waste, i.e. any material flow that could need a treatment to be released in the environment.
- **Emissions**: material flows released to the environment.
- Background (project-level) connectors additionally accept the types `ENERGY` and `MASS` in the GUI form.

## Direction, scope and sign convention

- `direction`: IN or OUT relative to the unit. Flow values are entered as positive numbers; the direction gives the sign [EXAMPLE].
- `scope` [GUI]: `ET` for flows used only inside the ET model; `Cluster` for connectors having a constrained exchange inside a given cluster (internal connector, exchange between ETs of the same cluster); `Global` for unrestricted exchanges outside a cluster and with the market & environment (background connector).
- **Matching by name**: [PARSER] connectors are matched by their name (the engine "layer"). To connect two ETs or to connect a unit to the background, the connectors must have exactly the same name (same spelling and case, for example "ELECTRICITY"). **[DERIVED]** Recommend an upper-case, no-space naming.

## Internal connectors — exchanges *inside* the system

**In the GUI**: inside a unit's **Connectors** tab, click **"Add Internal"**. These connectors are local to the cluster (`scope = CLUSTER`) and are used for streams that flow *between ETs in the same cluster* (e.g. one ET's product feeding another ET).

| GUI field | Meaning |
|---|---|
| Name* | Identifier (locked after creation) |
| Type | Stream carrier type (list above) |
| scope | `ET` / `Cluster` / `Global` |
| Direction | IN / OUT relative to the unit |
| Value | Flow rate at reference size (`m+(c,op)` — numeric, or a per-period array via the CSV popup, or read-only if it is formula-driven from a Model Variable) |
| Physical unit | The unit of the flow rate, typically `kW`, `MW`, `kg/h`, `t/h`, `l/h`, `m3/h` |
| Temperature, Pressure, Enthalpy, Entropy | Thermodynamic state (sub-objects with three sub-fields each), to be defined with appropriate physical units |
| Vapor fraction | −1 undefined, 0 = saturated liquid, 1 = saturated vapour |
| Phase | Free text (`L`, `V`, `-`) |
| Composition | Free text, e.g. `MASSFRAC:H2O[1]` |
| method | Thermodynamic calculation method for the state of the flow, used if the location in the model does not allow computing it directly: it accesses the equation of state of the flow, which defines the relationship between the state variables, knowing that a state is perfectly known when N+2 state variables are known, N = number of components ("-" if unused) |
| reference\_stream | Whether this stream is used as the sizing reference: "Yes" or "No" |
| description | Plain-language explanation of the connector's role |

## Background connectors — exchanges with the market/environment ("import of resources" / "export of products")

**In the GUI**: at the project level, the **Project Definition** screen shows two panels flanking your clusters — **"Resources"** (things imported from the market/infrastructure into the foreground) and **"Products"** (things exported from the foreground to the market/environment, including waste and emissions). Click **"+ New"** in either panel to open the connector form; the same fields as an internal connector, plus:

| GUI field | Meaning |
|---|---|
| Min bound / Max bound | The optimizer's sizing range for this background flow (this *is* the `Fmin`/`Fmax` described in Step 2's theory, since background connectors are internally represented as a utility-type unit with no equipment) |
| KPIs coefficient | Cost/impact coefficients per unit of connector flow value (`v(c,k,op)` — Step 6) |

A unit's *internal* connector is linked to a *background* connector by, inside the unit, clicking **"Add External"** and picking one of the project's Resources/Products (this sets `scope = GLOBAL` on the unit's connector). If you drop a model onto a location and it has unmatched external connectors, the **"Link infrastructure"** dialog (Step 1) offers to either create a matching background connector on the fly or pick an existing one.

::: {.callout-tip}
- Set a flow value equal to 1 for every external connector, so that its multiplication factor will be equal to the overall need of the related material or energy stream.
- Set a KPI impact coefficient equal to 1 on emissions-related connectors, as the KPI value `v(k)` is in this case typically an emission factor, often defined at the level of the ET units.
:::

Reading the dairy example [EXAMPLE]: `NATURALGAS` (FUEL, direction OUT of the background = supplied), `ELECTRICITY` (OUT), `MILK` and `SALT` (RAW MATERIAL, OUT), `WATER` as resource (RAW MATERIAL, OUT) and `WATER` as product (PRODUCT, IN, water discharge), `CHEESE`, `CREAM`, `MESOST`, `FERTILIZER`, `DRIEDDIGESTATE` (PRODUCT, IN: sold), `BRINE` (WASTE, IN: disposed), `BIOGAS` (FUEL, IN: produced and exported), `EnvCO2Em` (EMISSIONS, IN: CO2 released). A unit connector "ELECTRICITY IN" (the unit consumes) is served by the background ELECTRICITY OUT; a unit connector "CHEESE OUT" (the unit produces) feeds the background CHEESE IN.

## Theory: mass/resource balance

Everything that leaves one connector must enter another — the trivial but essential balance PinchSmall enforces per cluster (`MassBalance` layer, for internal/local exchanges) and globally (`ResourceBalance` layer, for connectors with `scope = GLOBAL`, i.e. background exchanges). Where a connector carries thermodynamic "quality" (temperature, enthalpy) rather than just a bare mass flow, mixing several inbound streams into one outbound port is modelled as linear mixing:

```
sum over outlets i [ m(i,j) * H(i) ] = m(j) * H(j)   (j in inlets)
```

Each background connector is sized exactly like a Utility unit (Step 2's theory): `Fmin(u)*y(u) <= f(u,op) <= f(u) <= Fmax(u)*y(u)`, using the **Min bound**/**Max bound** you set. This is literally how the GUI turns "the system may import up to 500 kg/h of natural gas" into a MILP constraint. The flow used in an operating condition is the reference flow times the usage factor: `M+(c,op) = m+(c,op) * f(c,op)`.

## Questions to ask (Step 4)

**[DERIVED]** For each unit: what mass flows and electricity go in and out at reference size? Which are exchanged with the market (Resources/Products) and which with another ET? What are the flow units and the composition/temperature when they matter? Is there an upper limit on each import or export (grid connection, supply contract, market size)? Do the names used on both ends match exactly?

# Step 5 — Define equipment and investment cost (bare-module cost)

## Goal

Give each unit the equipment whose annualized investment cost enters the objective and the CAPEX KPI, and whose embodied impact could enter the impact KPI. Each equipment item represents a physical asset and drives the CAPEX calculation as well as scope-3 environmental impact.

**[DOC]** At least one equipment is required to compute the cost of the unit (if only one equipment is provided then it corresponds to the entire process unit). A list of equipment can be provided if the unit is modelled as a sum of components; unit CAPEX and environmental impact is the sum of elementary costs over the list of equipment (the cooling-tower example uses one "Asset" equipment item for the cooling-tower package itself and a second "Civil works" item for structure and piping, summed together).

- **Sizing parameters**: determine equipment dimensions resulting from the process model (e.g. reactor volume, heat exchanger area), used for equipment sizing; the sizing function is associated to the equipment selected to realise the process operation.
- **Cost estimation**: links equipment size to capital and operational costs, including environmental impact (e.g. CO2 footprint); the cost estimation typically results from an observation of market conditions in a given year under specific (e.g. geographical) conditions.

## In the GUI

Inside a unit's **Equipments** tab, **"Add Equipment"** opens a form with:

| GUI field | Meaning |
|---|---|
| Name*, Full name | Identifiers |
| Type | A technology type such as `Pump`, `Heat Exchanger`, `Separator`, `Fan`, `Civil works`, `Furnace`, `Compressor`, or a full asset if details are unknown (e.g. "Asset", "Other") |
| Subtype, Reference | Free text (e.g. cost-correlation source) |
| **Sizing & Economics** | **Reference size** (`size_ref`), Lifetime (n, years), Year (reference year of the cost data), **CAPEX** (total investment cost at reference size), Impact (scope-3 embodied emissions per unit of reference size), Interest rate (i, discount rate as a fraction — falls back to the project rate if unset), **bare-module factor** (`F_BM`, typically about 1.2, i.e. 20% installation/piping/instrumentation markup), **Capacity exponent** (`gamma`, typically about 0.6, the "six-tenths rule") |
| Parameters | Free-form extra name/value/unit rows (equipment-type-specific defaults are pre-filled, e.g. Pump → Power/Lifetime/Date) |

A unit's *total* investment cost/impact is the **sum over all of its equipment items**.

## Theory: from CAPEX to an annual investment-cost coefficient

The classic Guthrie/Towler power-law relation is:

```
C_BM(e) = F_BM(e) * CAPEX_ref(e) * ( size(e) / size_ref(e) ) ^ gamma(e)
```

The capacity exponent `gamma(e)` (typically 0.6) is applied to the size ratio `size(e)/size_ref(e) = f(u)`. The bare-module factor `F_BM(e)` accounts for extra costs such as installation cost (typically 1.2, i.e. 20% increase in CAPEX).

Each equipment item `e` contributes an **annuity (capital-recovery) factor**, from its own lifetime `n(e)` and interest rate `i(e)` (falls back to the project-level interest rate if left unset):

```
a(e) = i(e) * (1 + i(e))^n(e) / ( (1 + i(e))^n(e) - 1 )
```

**MILP linearization.** [DOC/PARSER] The power law is not linear in `f(u)`, so for solving the MILP problem the annualized bare-module cost is linearly approximated between `Fmin` and `Fmax` by taking the first derivative with respect to the capacity multiplier `f(u)`, split into a **fixed** share and a **size-proportional** share:

```
Cinv2(e) = F_BM(e) * CAPEX(e) * gamma(e) * a(e)        (per unit of f(u))
Cinv1(e) = F_BM(e) * CAPEX(e) * a(e) - Cinv2(e)         (paid if unit exists)

Cinv1(u) = sum over e of Cinv1(e) ;  Cinv2(u) = sum over e of Cinv2(e)
capex(u) [currency/yr] = y(u) * Cinv1(u) + f(u) * Cinv2(u)
```

i.e. `Cinv1(u)` is paid every year simply because the unit exists (`y(u)=1`), and `Cinv2(u)` scales with the size the optimizer chooses (`f(u)`, the capacity multiplier from Step 2). The full power-law expression is used in the post-computation phase, taking the optimized `f(u)`, to compute the bare-module cost reported in the KPIs [user documentation].

**[DERIVED]** This is exactly the first-order (tangent) approximation of the power law at `f(u) = 1` (the reference size): `C(f(u)) = C(1) * f(u)^gamma` has value `C(1)` and slope `gamma * C(1)` at `f(u)=1`, hence intercept `(1-gamma) * C(1)` and slope `gamma * C(1)`. Because the power law is concave (`gamma < 1`) the tangent lies above the true curve away from `f(u)=1`: the MILP overestimates the cost of units sized far from their reference size. See the numerical illustration in Example C in [Worked examples](#worked-examples).

Practical advice [DERIVED]: choose the reference size close to the size expected at the optimum (for example of the order of the process demand) to keep the linearization error small; if the optimum can be very far from the reference (multiplier of 5 or 10), consider a more representative reference size.

**[CAVEAT] Where costs apply.** The investment coefficients Cinv1/Cinv2 are generated only for **Utility** units; for **Process** units they are 0 whatever equipment is attached (a Process unit is a fixed requirement, its cost is not optimized). **[CAVEAT]** The *Reference size* field you fill in the GUI is currently not used in the generated cost formula — the formula only depends on CAPEX, gamma, F\_BM and the annuity factor, not on `size_ref` itself (the size ratio is represented directly by `f(u)`). Default values used when a field is missing: interest rate = project interest rate / 100; lifetime = 1; capacity exponent = 0.6; F\_BM = 1; reference size = 1; CAPEX = 0.

**Cost year.** [CAVEAT] The equipment Year field is stored but not used to index the cost. [EXAMPLE] If a cost must be brought to another year, do it in a variable formula, as the cooling-tower ET does (`CTCost * (CEPCI_2020 / CEPCI_2008) * Annuity`), and reference that variable from the CAPEX field with a leading "=".

**Units of money.** [DERIVED] Values are passed to the engine as numbers; no currency conversion is done. The dairy example mixes CHF in the equipment CAPEX and EUR in the connector prices: avoid this, and state the currency once.

## Questions to ask (Step 5)

**[DERIVED]** What are the main equipment items of the unit and their investment cost at a known size (quote, correlation, benchmark)? In which year and currency? Lifetime? Is there an installation factor? Do you know a capacity exponent for this equipment class (default 0.6)? Which reference size do you expect near the optimum? If details are missing, use one "asset" item for the whole unit.

# Step 6 — Define operating cost and KPI coefficients (opex and environmental impact)

Two places carry operating cost and environmental coefficients: the unit (its own fixed/variable operating cost) and the background connectors (price and impact per unit of flow).

## Unit-level operating cost

**In the GUI**: unit editor, tab Cost parameters, table "Operating costs":

| GUI field | Meaning |
|---|---|
| Fixed | Cost incurred simply because the unit runs, independent of throughput (`Cost1`, currency/h, default eur/h) |
| Variable | Cost proportional to the unit's activity (`Cost2`, currency/kWh or similar, default eur/kWh) |

Each is a value (optionally per period, optionally formula-driven), exactly mirroring the `Cinv1`/`Cinv2` pattern from Step 5:

```
C_op(u) [currency/yr] = ( y(u) * Cost1(u) + f(u) * Cost2(u) ) * t_op
```

Typical use: maintenance or labour per hour (fixed), consumables per unit of activity (variable). Often 0 if not modelled, because the main operating cost comes from the resources consumed through the connectors.

## Background connector KPI coefficients

**In the GUI**: opening a Resource/Product on the **Project Definition** screen (Step 4) shows a **KPIs** section:

- One or more named KPI sets (default key `"default"` — useful for defining, say, alternate price scenarios). **"+ Add KPI"** with a name creates another set; each set can be renamed or removed.
- Each set has two fields: **Cost** and **Impact** (each a numeric value, optionally a per-period series via the CSV editor, or read-only + "fx" if driven by a formula). The unit label is part of the value (for example EUR/kWh, EUR/kg, kgCO2e/kWh, kgCO2e/kg).

These are the `v(c,k,op)` coefficients from the [generic KPI formula](#generic-kpi-formula-and-categories): the *Cost* field is the coefficient for the economic KPI, the *Impact* field for the environmental one (e.g. kgCO2-eq per unit of flow), each multiplied by the connector's flow and the operating time to get an annual contribution.

**Meaning and sign convention.** [EXAMPLE/DERIVED]

- Resource: positive cost = purchase price (natural gas 0.04 EUR/kWh, electricity 0.12 EUR/kWh, water 0.0025 EUR/kg, milk 0.53 EUR/kg). Impact = upstream (scope 2/3) footprint (natural gas 0.0018 kgCO2e/kWh, electricity 0.062 kgCO2e/kWh).
- Product sold: negative cost = revenue (cheese −8.5 EUR/kg, cream −2.21, biogas −0.3, fertilizer −0.6).
- Waste or discharge: positive cost = disposal fee (brine 0.02 to 0.04 EUR/kg as a 3-period list).
- Emissions: cost = carbon price (0.12 EUR/kg CO2) and impact = 1 kgCO2e/kg (direct emission).
- An empty impact means 0; the impact of sold products is usually left empty.
- Unit consistency: flow in kW needs a price per kWh; flow in kg/h needs a price per kg (because operating time is in hours). [DERIVED]

## Theory: how coefficients turn into KPIs

The generic KPI formula of [Conceptual framework of the workflow](#conceptual-framework-of-the-workflow) gives, for the cost and impact coefficients:

```
KPI(k) = sum over op [ sum over c [ M+(c,op) * v(c,k,op) * t(op) ] ]
       + sum over e [ v(e,k) * c(e)^gamma(e) ]
```

The engine accumulates contributions in three named "layers" — `DefaultOpCost`, `DefaultInvCost`, `DefaultImpact` — summed across all units and, over time, into project-wide totals `Layer_Cost['DefaultOpCost']`, `Layer_Cost['DefaultInvCost']`, `Layer_Cost['DefaultImpact']`. These three layer totals feed both the predefined KPIs and the objective function (Step 7). Unit-level engine coefficients [DOC]:

```
opex(u)   = ( y(u) * Cost1   + f(u) * Cost2   ) * t_op
capex(u)  = y(u) * Cinv1     + f(u) * Cinv2
impact(u) = ( y(u) * Impact1 + f(u) * Impact2 ) * t_op
```

Predefined KPIs you can reference directly when constraining the problem (Step 7) [DOC] (case-insensitive names, several aliases each):

| KPI | Unit | What it is |
|---|---|---|
| `opex` | currency/yr | Annual operating cost |
| `capex` | currency/yr | Annualized investment cost |
| `impact` | impact-unit/yr | Annualized environmental impact |
| `totalcost` | currency/yr | `opex` + `capex` |
| `opcostwithimpact` | currency/yr | `opex` + weighted impact |
| `totalcostwithimpact` | currency/yr | `opex` + `capex` + weighted impact |
| `totalinvestmentcost` | currency | Total (non-annualized) investment |
| `jobs` | count | Social KPI: number of jobs created (uses engineer and labour salaries) |

You can also define fully **custom KPIs/constraints** with an arbitrary equation (AMPL syntax, possibly referencing other KPIs, with optional parameters) — this is what the ET-level "custom constraints" mechanism is for. **[CAVEAT]** The parser does not translate these ET-level custom constraints into the generated LUA files in the version reviewed; advise the user to consult the PinchSmall team before relying on them.

> **Environmental-impact caveat**: at the time of writing, the JSON→LUA parser always sets a unit's `Impact1`/`Impact2` (the equipment-level environmental-impact coefficients from Step 5's **Impact** field) to `0`, regardless of what you enter — only the *background-connector* Impact coefficient (this section) is currently wired through. See [Known limitations and inconsistencies](#known-limitations-and-inconsistencies-be-transparent).

## Questions to ask (Step 6)

**[DERIVED]** For each Resource: price and unit, CO2 (or other impact) factor and unit? For each Product: selling price (enter as negative) or disposal cost (positive)? Emissions: carbon price and impact factor? Same prices all year or varying by period? Any fixed or variable operating cost on the unit itself?

# Step 7 — Define problem settings (periods, objective, constraints, options)

## Where

**[GUI]** Two tabs, both inside the project's Run Results screen: **"Problem definition"** (periods and multi-period variable vectors) and **"Run results"** (objective function, data file, KPI constraints, "Settings"). The project-level **"Edit periods"** control and the **"View Flow Chart"** button are also reachable from Project Definition.

## Time structure: periods, time steps and operating time

**In "Problem definition" tab**: each defined **variable** can be passed as a vector representing multiple operating conditions. To define a multi-period problem, use the **"Edit periods"** button, which opens a table with one row per period: Period length and Occurrences; "+ Add period" and "Remove".

- **Period length** = number of time steps in the period (for example 24 hourly elements for a typical day).
- **Occurrences** = how many times the period occurs within the problem defined (typically one year, for example 365 for a typical day). One single number can be passed, or a list of values inside curly brackets "{3,2,9,...}" to define an ordered sequence, each element representing the time index of the period (needed for long-term storage) [DOC].

**[DOC]** A period is best understood as a typical day and its occurrence as the number of such days in the year (a period may also be a season; then occurrence can be given per time step). Multiple periods matter only with storage or with an objective that depends on periods; splitting time steps into periods without storage does not change the solution.

**In "Run results" tab** — field **"Data file"**: upload a CSV of operating-time data (ties to `t_op` in every formula above); tested against the total number of periods you defined (the number of elements of each variable in the csv should equal the sum of the period lengths). [DOC] Osmose format: one row named `op_time` followed by one value per time step, for example 12 monthly steps: `op_time, 744, 672, 744, 720, ...`; if not given the engine assumes 1 hour per step. [GUI default] Single period, one time step, `op_time` = 8760 h.

## Objective function

**In "Run results" tab**, dropdown **"Objective function"**.

```
C_tac = C_op + C_inv

C_op = [ sum_c M(c,op)*v(c,op) + sum_u ( y(u)*Cost1(u) + f(u)*Cost2(u) ) ] * t_op

C_inv = [ i*(1+i)^n / ((1+i)^n - 1) ] * [ sum_u ( y(u)*Cinv1(u) + f(u)*Cinv2(u) ) ]
```

— the generic "total annualized cost" objective (the same annuity/`Cost1+Cost2*f` structure met in Steps 5 and 6, aggregated over the whole problem). The **Objective function** dropdown selects one of the predefined weighted combinations of the three layer totals introduced in Step 6:

| Dropdown option | Minimizes |
|---|---|
| `MER` | Minimum energy requirements calculation, i.e. pure heat-integration target, ignoring investment |
| `OperatingCost` | Operating cost |
| `InvestmentCost` | Investment cost |
| `Impact` | Impact |
| `TotalCost` | Operating cost + `capex_weight_factor` x Investment cost |
| *(opex+impact, engine-level only)* | Operating cost + `impact_weight_factor` x Impact |
| *(totalcost+impact, engine-level only)* | Operating cost + `capex_weight_factor` x Investment cost + `impact_weight_factor` x Impact |

- `capex_weight_factor` and `impact_weight_factor` are global (time-independent) weights of the engine; engine default 1. In the GUI they are the fields "Capex weight factor" and "Impact weight factor" of the options window (the GUI default project sets them to 0).
- **[PARSER, CAVEAT]** In the reviewed API template the GUI weights do not reach the engine for the five objectives of the dropdown. The template only declares them as local variables used by a fallback blended objective, reached only if the objective text is none of MER/TotalCost/OperatingCost/InvestmentCost/Impact (not reachable from the dropdown). Consequence: with TotalCost the engine uses its own default weight 1, i.e. TotalCost = opex + full annualized capex, whatever the GUI weight field says. Tell the user the weight fields currently have no visible effect (to be confirmed by the PinchSmall team) and that an "opex + impact" or "capex weight sweep" study cannot be run through the dropdown.
- Sweeping **Capex weight factor** from 0 to 1 traces the Pareto front between operating and investment cost — a common way to explore the cost/CAPEX trade-off, available in the engine but not through the GUI dropdown in the reviewed version.
- **[CAVEAT]** The blended `TotalCostWithImpact`-style objective generated by the API references `Layer_Impact['DefaultImpact']`, while the Osmose engine's own predefined objective of the same kind uses `Layer_Cost['DefaultImpact']` — worth double-checking against a real run if you rely on that blended objective.

## Constraints on KPIs

**In "Run results" tab**, button **"KPIs"** (shows the number of KPIs set, or "Configure KPIs…"): a table with **Name** (one of `impact`, `opex`, `capex`, `totalcost`), **Lowbound**, **Upbound**, **Unit**; "+ Add KPI" opens a row with a name dropdown; delete with x. Use it to bound a KPI you are *not* optimizing, for example minimize TotalCost subject to `impact <= 5000 kgCO2e/yr`. Empty bounds mean no constraint.

**[PARSER, CAVEAT]** In the reviewed code the KPI-bounds block is generated only for rows whose Lowbound is filled (a row with an empty Lowbound is skipped; the whole block is skipped if no row has a Lowbound). A row that has only an Upbound is therefore probably ignored, and a Lowbound of exactly 0 may also be treated as empty by the template engine. This was deduced from the code, not tested.

**[DERIVED]** Advice: warn the user that an upper-bound-only constraint (for example `impact <= 5000`) may not be applied, suggest also filling the Lowbound with a meaningful value, and check in the run results whether the constraint is respected; refer to the PinchSmall team if it is not.

## Options ("Settings" button, "Configure settings…")

| GUI field | Meaning |
|---|---|
| Capex weight factor | Weight applied to investment cost inside blended objectives (see above); **[CAVEAT]** not transmitted for the five predefined objectives in the reviewed template |
| Impact weight factor | Weight applied to environmental impact inside blended objectives; same caveat |
| Storage Enabled | Enables the multi-period storage formulation |
| Integer constraint cuts | Number of alternative near-optimal MILP solutions to generate (0 = only the best) |
| Remove binaries | Drops redundant existence binaries where safe (speeds up solving; the engine forces it off when a superstructure or integer cuts are used) |
| Interest rate (%) | Project-level discount rate (default 2), used as fallback wherever an equipment item doesn't set its own (Step 5) |
| coordinates | Use location coordinates (e.g. for distance-dependent costs) |
| Heat load distribution | Also solve the downstream heat-exchanger matching sub-problem after heat-cascade targeting |
| Area estimation | Estimate heat-exchanger area / number of units ("spaghetti" plot) |
| Graph real temperature | Plot composite curves in real vs. dTmin-corrected temperatures |
| Round settings (T / H / M / Spaghetti) | Decimal rounding applied to temperatures / enthalpies / mass flows / spaghetti loads (defaults 3, 2, 2, 3); **[CAVEAT]** currently hard-coded by the API template, ignoring the GUI values |

Other engine facts [DOC]: the engine always writes results to a JSON file named after the project; the default objective when none is set is `opex`; the engine solver options (AMPL or GLPK, solver name such as `cplex` or `gurobi`) are not exposed in the GUI.

## Questions to ask (Step 7)

**[DERIVED]** Single operating point or several typical days? How many hours does each time step represent (op\_time)? Objective? (TotalCost currently means opex + full annualized capex.) Any bound to respect (CO2 cap, cost cap)? If yes, fill both Lowbound and Upbound. Do you want heat load distribution and area estimation (slower, more detailed)? Which interest rate?

# Step 8 — Run the optimization and read the status

**[GUI]** On Run Results, the "Run settings" block and the button **"Run now"** submit the run. Runs are listed in the left menu ("First Run" at start; save icon to create a run); a run status is one of `created`, `pending`, `running`, `completed` or `failed`. The **Execution Logs** panel (collapsible) streams messages colored as info, success, warning, error. If a run failed, a **"Create new run"** button appears to retry after fixing the model.

Results (KPI values, unit sizes, heat cascade and composite/grand composite curves) are displayed in Run Results with plot selection and export options; a **"View Flow Chart"** button in Project Definition draws the whole project's connectivity. Their detailed interpretation is outside this document.

**[DERIVED]** If the run fails: check first the items of the [validation checklist](#validation-checklist-and-troubleshooting) (missing links between connector names, unit mismatches, wrong period counts, hot/cold streams reversed, empty bounds, objective with zero weights).

# Reference: data model and enumerations

This section is the compact reference of the project JSON that the GUI edits. The assistant does not ask the user to edit JSON; it uses this reference to know which fields exist and what values are valid.

## ET object (four top-level keys)

- `header` (object): identity and metadata (Step 1).
- `variables` (array): engineering variables (Step 1).
- `units` (array of unit objects).
- `custom_constraints` (array of `{name, equation, type}`).

## Unit object

- `unit_description` (text); `unit_info`: `unit_name`, `full_name`, `unit_type` ("process" or "utility"), `minimum_capacity_multiplier`, `maximum_capacity_multiplier` (each `{value, formula, unit}`).
- `connectors_description`, `connectors` (array); `heat_streams_description`, `heat_streams` (array); `equipments_description`, `equipments` (array); `operating_cost_description`, `operating_cost` (`{fixed_operating_cost, variable_operating_cost}`, each `{value, formula, unit}`).

## Generic value object

Most numeric properties are objects with three sub-fields: `value` (number, list of numbers for multi-period, string, or "-"), `formula` (string starting with "=" to be active, or null), `unit` (physical unit or "-").

## Connector object

`name`, `full_name`, `type`, `scope`, `direction`, `flow`, `temperature`, `pressure`, `enthalpy`, `entropy`, `vapor_fraction`, `phase`, `composition`, `method`, `reference_stream`, `description`.

## Heat stream object

`name`, `full_name`, `description`, `type` (Hot/Cold), `inlet_temperature`, `outlet_temperature`, `inlet_enthalpy`, `outlet_enthalpy`, `spec_heat_cap`, `mass_flow`, `dtmin`, `heat_transfer_coef`, `heat_cascade`, `reference_stream`.

## Equipment object

`name`, `full_name`, `type`, `subtype`, `reference`, then `reference_size`, `lifetime`, `year`, `CAPEX`, `impact`, `interest_rate`, `F_BM`, `capacity_exponent` (each `{full_name, value, formula, unit}`) and `parameters` (array of `{parameter, value, formula, unit}`). **[CAVEAT]** The syntax reference draws these eight properties inside a "properties" wrapper in some examples; the GUI and the parser read them directly on the equipment object.

## Project ("inputs") object, top-level keys

- `settings`: `project_name`, `objective`, `capex_weight_factor`, `impact_weight_factor`, `storage_enabled`, `integer_constraint_cuts`, `coordinates`, `heat_load_distribution`, `area_estimation`, `graph_real_temperature`, `infrastructure` (true), `remove_binaries`, `doROUND` `{t, h, m, spaghetti}`, `operational_costs_file` ("data/op\_hours.csv"), `interest_rate` (percent).
- `loaded_models`: three lists process, utilities, infrastructure; each item `{name, entity "ET." followed by the model name, locations [..], status "add"}`.
- `clusters`: `{cluster name: [location names]}`; `locations`: `{location name: {x, y, z}}`.
- `constraints`: `{kpis: [{name, lowbound, upbound, unit}]}`.
- `periods_definition`: list of `{period_length, occurrences}`.
- `op_data`: `{name "op_time", values [hours per time step]}`.
- `context_variables`: project-level variables shared by ETs (empty in the example).
- `models`: the full ET objects loaded in the project (Superstructure).
- `infrastructure`: list of background connectors (Resources and Products), each with the connector fields plus `min_bound`, `max_bound` and `kpi_coefficients` = `{ one entry per KPI set name, e.g. "default": { cost: {value, formula, unit}, impact: {value, formula, unit} } }`.

## Enumerations at a glance

- **Connector type**: RAW MATERIAL, PRODUCT, ELECTRICITY, FUEL, WASTE, EMISSIONS (background also ENERGY, MASS).
- **Connector direction**: IN, OUT. **scope**: ET, CLUSTER/Cluster, GLOBAL/Global.
- **Unit type**: process, utility (engine: Process, Utility, SOWE).
- **Heat stream type**: Hot, Cold.
- **Variable type**: DECISION, CONTEXT, LITERATURE (also MEASURED in examples); `user_grade`: MANDATORY, OPTIONAL (also PRIVATE).
- **Equipment type** (GUI list): Pump, Heat Exchanger, Separator, Fan, Civil works, Furnace, Compressor (also "Asset", "Other" in examples).
- **Objective** (GUI): MER, TotalCost, OperatingCost, InvestmentCost, Impact.
- **KPI constraint names** (GUI): impact, opex, capex, totalcost.
- **Header**: `ET_model_type` regular / storage / superstructure; `status` Maintained / Deprecated / Experimental; `confidentiality` Open / Internal / Confidential; `grade` Grey box / Black box / White box; `TRL` 1 to 9.
- **Run status**: created, pending, running, completed, failed.

# Worked examples

## Example A — the cooling tower ET (a utility technology)

**[EXAMPLE/DOC]** Reference ET "CoolingTower", grade Grey box, reference capacity 100 000 kW of cooling, TRL 9, keywords cold utility, cooling water, electricity, evaporation.

Concept: hot process water returns at 30 °C, is cooled by evaporation to about 13 to 15 °C, the pumps and fans use about 0.021 kW of electricity per kW of heat removed, and a small make-up water flow compensates evaporation. The whole ET is a single utility unit "CoolingTower" with a single cold heat stream.

Variables (a selection, 23 in the file): `Cool_Tin` = 13 °C (DECISION, MANDATORY, bounds 5 to 20; tower supply temperature); `Cool_Tout` = 30 °C (CONTEXT, bounds 25 to 40; return temperature); `cp_water` = 4.2 kJ/kgK (LITERATURE); `Cool_Qmax` = 100 000 kW (LITERATURE, OPTIONAL); `Cool_Elec` = 0.021 kWel/kWth (LITERATURE); `Tdrybulb` = 20 °C and `RelatHum` = 40 percent (CONTEXT); `Twetbulb` = 12.32 °C (CONTEXT, formula of dry-bulb temperature and humidity); `dtmin_liq` = 5, `dtmin_gas` = 8, `dtmin_2ph` = 2 °C (CONTEXT: the dTmin values used by liquid, gas and two-phase streams); `n` = 40 years and `i` = 0.06 (CONTEXT); computed CONTEXT variables: `range` = Cool\_Tout − Cool\_Tin = 17 K; `water_flow` = Cool\_Qmax / cp\_water / range x 3600 / 1000 = 5042 t/h; `E_ref_CT` = Cool\_Elec x Cool\_Qmax = 2100 kW; `watermu_CT` = make-up water = 131 m3/h; `Annuity` = i(1+i)^n / ((1+i)^n − 1) = 0.0665; `CTCost` = a cost correlation (formula of flow, range, approach and wet-bulb temperature) = 25 480 548 (EUR, year 2008); `Cinv2_CT` = CTCost x (CEPCI\_2020 / CEPCI\_2008) x Annuity = 1 754 693 EUR per year, an example of cost-year indexing done by the user in a formula (cost index ratio).

Unit: type utility, minimum multiplier 0, maximum 100.

Connectors: ELECTRICITY, type ELECTRICITY, IN, GLOBAL, flow 2100 kW driven by "=E\_ref\_CT"; WATER, type RAW MATERIAL, IN, GLOBAL, flow 131 m3/h driven by "=watermu\_CT", temperature 13 °C (formula Cool\_Tin), pressure 1 bar, phase L, composition H2O[1] mass fraction.

Heat stream: "CoolingTowerHeat", Cold, T in 13 °C ("=Cool\_Tin"), T out 30 °C ("=Cool\_Tout"), H in 0, H out 100 000 kW ("=Cool\_Qmax"), cp 4.2, mass flow 5042 t/h, dTmin 5 °C ("=dtmin\_liq"), heat transfer coefficient 1 kW/m2K, reference stream Yes.

Equipment: (1) "CoolingUtility", type Asset, subtype Cooling tower: reference size 5042 t/h ("=water\_vflow"), lifetime 40 years, year 2008, CAPEX 25 480 548 ("=CTCost"), impact 0, interest rate 0.06, F\_BM 1, capacity exponent 0.6. (2) "Structure\_and\_piping", type Civil works: reference size 1000 kW, lifetime 40, year 2025, CAPEX 300 k, F\_BM 1, exponent 0.6. Unit CAPEX = sum of both.

Operating cost: fixed 0 eur/h, variable 0 eur/kWh (the electricity cost is captured by the electricity connector).

Why it is a good template: one utility, one cold stream, electricity and water connectors, formula-driven fields, two equipment items.

## Example B — the dairy-factory problem (a whole project)

**[EXAMPLE]** Project "report\_templates" (a dairy factory processing fresh milk into cream and cheese; whey valorisation options).

Loaded ETs. Process: BiodigesterUnit, CheeseUnit, WasteWaterTreatment, PasteurizationUnit, EvaporationUnit, CIPDairy. Utilities: CoolingTower, NGFurnace, Refrigerator, HeatPump. Infrastructure: one model "infrastructure". All at "location1" in "cluster1" (coordinates 0, 10, 0). Each ET has one unit.

Settings: objective TotalCost; capex and impact weight factors 0; storage 0; integer cuts 0; coordinates off; heat load distribution off; area estimation on; graph real temperature off; remove binaries 0; rounding (3,2,2,3); interest rate 2 (percent); one period of length 1, occurrence 1; op\_time [8760]; KPI constraint rows impact, opex, capex, totalcost with empty bounds.

Background connectors (14) with min/max bound and default KPI coefficients (cost / impact):

- **Resources** (direction OUT): NATURALGAS (FUEL, kW, 0 to 10000; 0.04 EUR/kWh; 0.0018 kgCO2e/kWh), ELECTRICITY (ELECTRICITY, kW, 0 to 10000; 0.12 EUR/kWh; 0.062 kgCO2e/kWh), WATER (RAW MATERIAL, kg/h, 0 to 10000; 0.0025 EUR/kg), MILK (RAW MATERIAL, 0 to 30000 kg/h; 0.53 EUR/kg; 1.58 kgCO2e/kg), SALT (RAW MATERIAL, 0 to 10000; 0.13 EUR/kg; 0.0438 kgCO2e/kg).
- **Products** (direction IN): WATER (PRODUCT, 0 to 30000, cost 0), EnvCO2Em (EMISSIONS, 0 to 10000 kg/h; 0.12 EUR/kg; 1 kgCO2e/kg), CHEESE (−8.5 EUR/kg), CREAM (−2.21), MESOST (−4.15), FERTILIZER (−0.6), DRIEDDIGESTATE (−0.02), BIOGAS (FUEL, −0.3 EUR/kg), BRINE (WASTE, cost list [0.02, 0.03, 0.04] for "default" and [0.03, 0.04, 0.05] for a second KPI set named "custom").

PasteurizationUnit (Process, multiplier 1 to 1): connectors MILK RAW MATERIAL IN GLOBAL 28800 kg/h, 6 °C, 1 bar, FAT[0.13],H2O[0.87] mass fraction; SKIMMEDMILK PRODUCT OUT CLUSTER 27085.8 kg/h; CREAM PRODUCT OUT CLUSTER 1714 kg/h at 60 °C. Seven heat streams: two hot cooling streams (6 to 4 °C, 62.9 kW; 5.9 to 4 °C, 55.1 kW), three cold heating segments (4 to 60 °C, 1754 kW; 60 to 70 °C, 297 kW; 70 to 75 °C, 148.7 kW) and two hot cooling segments (75 to 65 °C, 297 kW; 65 to 5.9 °C, 1754 kW); dTmin 5 °C on all; equipment: a pump, a heat exchanger (5000 m2), a separator (28800 kg/h, CAPEX 75000). SKIMMEDMILK and CREAM leave the pasteurizer as internal CLUSTER connectors, to be consumed by other ETs of the same cluster; MILK enters through a GLOBAL connector served by the background Resource MILK.

WasteWaterTreatment (Process): ELECTRICITY IN 1.8 kW (GLOBAL); BRINE RAW MATERIAL IN 983.8 kg/h (GLOBAL); WASTEWATER WASTE IN 12536 kg/h (CLUSTER); WATER PRODUCT OUT 4482.9 kg/h (GLOBAL); SLUDGE WASTE OUT 136.8 kg/h (CLUSTER). No heat stream.

NGFurnace (Utility, multiplier 0 to 100, reference 1000 kW): connectors NATURALGAS FUEL IN GLOBAL (1030.9 kW, formula from a combustion model) and EnvCO2Em EMISSIONS OUT GLOBAL (204.1 kg/h); three heat streams (radiation, hot, 1050 to 1050 °C, 967.8 kW, dTmin 2; convection, hot, 1050 to 100 °C, 30.2 kW, dTmin 8; air preheating, cold, 25 to 26 °C, 0.37 kW, dTmin 8); one equipment "Gas\_furnace", type Furnace, reference 1000 kW, CAPEX 300 000, lifetime 30 years.

HeatPump (Utility, multiplier 0 to 10, reference 5000 kW): variables: evaporator 50 °C, condenser 80 °C, exergetic efficiency 0.5, COP carnot = (80+273)/(80−50) = 11.35 and COP = 0.5 x 11.35 = 5.68, electricity W = 5000 / 5.68 = 880.9 kW, evaporator duty = 5000 x (COP−1)/COP = 4119.1 kW; connector ELECTRICITY IN 880.9 kW; heat streams: evaporation (cold, 50 to 50 °C, 4119.1 kW, dTmin 2) and condensation (hot, 80 to 80 °C, 5000 kW, dTmin 2); equipment: HeatPump (CAPEX 1 600 000, lifetime 20 years) plus a condenser exchanger, an evaporator exchanger and a compressor (CAPEX 0 each: cost carried by the heat pump asset).

**Lessons for the assistant**: (1) internal flows between ETs use CLUSTER connectors with identical names; (2) sales are negative-cost Products; (3) emissions are a Product-side connector with both a carbon price and an impact; (4) a heat pump is modelled by a cold and a hot constant-temperature stream plus an electricity connector; (5) a furnace needs several hot streams (radiation and convection) and a cold air-preheating stream; (6) Process units have multiplier 1 to 1.

## Example C — numerical illustration of the investment-cost linearization

Heat pump asset of Example B: CAPEX = 1 600 000 (reference size 5000 kW), F\_BM = 1, capacity exponent gamma = 0.6, lifetime n = 20 years, interest rate i = 0.02 (the project rate of 2 percent, since the asset has none).

```
annuity a = 0.02 * 1.02^20 / (1.02^20 - 1) = 0.061157
annualized cost at f_u=1  = 1 * 1 600 000 * 0.061157        = 97 851  per year
Cinv2 = 1 * 1 600 000 * 0.6 * 0.061157                       = 58 710
Cinv1 = 97 851 - 58 710                                      = 39 140
capex(f_u) = y * 39 140 + f_u * 58 710

multiplier f_u   true power law   linearized   overestimate
0.5              64 557           68 496       6 %
1                97 851           97 851       0 %
2                148 314          156 561      6 %
5                257 008          332 693      29 %
10               389 551          626 245      61 %
```

Reading: exact at the reference size, small error for a factor 2 either way, large error for a factor 5 to 10. Post-computation uses the exact power law for the reported KPI.

## Example D — operating cost arithmetic

NGFurnace at full reference load (multiplier 1): gas consumption 1030.9 kW; price 0.04 EUR/kWh; 8760 h per year. Annual gas cost = 1030.9 x 0.04 x 8760 = 361 237 EUR per year. Upstream impact = 1030.9 x 0.0018 x 8760 = 16 256 kgCO2e per year. Direct CO2 emission through the EnvCO2Em connector = 204.1 kg/h x 8760 h = 1 788 124 kg per year, with carbon price 0.12 EUR/kg = 214 575 EUR per year and impact coefficient 1 kgCO2e/kg. (Everything scales with the multiplier and the usage factor chosen by the optimizer.)

# MILP formulation summary (theory reference)

This condenses the engine's heat-and-mass formulation ("P1: Heat and Mass") [DOC]. The assistant should use it only to explain, not to ask the user for these symbols.

**Sets.** Process mass units providing or requiring a flow; utility mass units; units with "water and quality" (WAN: multiple temperature levels); hot and cold process streams; hot and cold utilities; temperature levels of a WAN unit; heat-cascade intervals `r = 1..n_r`.

**Variables.** `f(u) >= 0` continuous size (`Units_Mult`) and `y(u)` binary existence (`Units_Use`) per unit; flows `m(i,T) >= 0` of WAN streams at temperature level `T` with existence binaries; heat-cascade residuals `R(r)`; heat loads `q`; per time step, period and total aggregations (`Units_Mult_t`, `_p`; `Units_Use_t`, `_p`) where installed capacity is the maximum over time; cost accumulators `Units_Cost`, `Layer_Cost`.

**Constraints.**

1. Sizing and existence: `Fmin(u)*y(u) <= f(u) <= Fmax(u)*y(u)`; `y(u) >= force_use(u)`; `f(u,op) <= f(u)` (Step 2).
2. Mass and resource balances per cluster and globally; linear mixing of temperature or enthalpy (Step 4).
3. Heat cascade with `R(r) >= 0` and closed ends (Step 3).
4. Cost and impact layers: sums of unit/equipment coefficients times `y` and `f` (Steps 5 and 6).
5. User KPI bounds (Step 7).

**Objective.** One of the families of "Objective function" in Step 7, built on the three layers OpCost, InvCost, Impact. Total annualized cost, generic form [DOC]:

```
C_tac = C_op + C_inv
C_op  = [ sum_fw f(fw)*C(fw) + sum_ww f(ww)*C(ww) + sum_m f(m)*C(m)
          + sum over hot utilities f(u)*q(u)*C(u)
          + sum over cold utilities f(u)*q(u)*C(u) ] * t_op
C_inv = irr*(1+irr)^n_year / ((1+irr)^n_year - 1)
        * [ sum over utilities ( y(u)*I_fixed(u) + f(u)*I_prop(u) ) ]
```

**Reading the result vocabulary.** "Units\_Mult" is the optimized capacity multiplier (`f(u)`), "Units\_Use" the installed/not installed flag (`y(u)`), "HC\_Rk" the residual heat of each cascade interval (`R(r)`), "Streams\_Q" the heat load of each stream.

# How the project JSON becomes LUA (for understanding, not for the user)

**[PARSER]** The API turns the project into: one ET file per model; one file for the infrastructure; a "frontend" project file; operating-time CSV. Key mappings:

- ET name to `osmose.Model '<name>'`; each connector name to a layer (resource balance) with its unit; each unit to `addUnit(name, {type, Fmin, Fmax, Cost1, Cost2, Cinv1, Cinv2, Impact1, Impact2})`; heat streams to `qt{tin, hin, tout, hout, dtmin, alpha}`; connectors to `rs{layer, direction, flow}` streams.
- Unit capacity multiplier min/max to `Fmin` and `Fmax`. Fixed and variable operating cost to `Cost1` and `Cost2`. Equipment to `Cinv1` and `Cinv2` (Utility only). `Impact1` and `Impact2` always 0.
- Each background connector becomes a Utility unit named `<name>_FROM_PROCESS` (direction IN) or `<name>_TO_PROCESS` (direction OUT) with one stream, flow 1, whose Min/Max bound become `Fmin`/`Fmax` and whose KPI cost and impact become `Cost2` and `Impact2` (per-period lists go to a CSV).
- Settings: objective name (MER, TotalCost, OperatingCost, InvestmentCost, Impact) to the engine project objective (the weight factors are declared but only used by an unreachable fallback objective); `integer_constraint_cuts` to the ICC option; `coordinates` to the distance option; `heat_load_distribution` to HLD; `area_estimation` to the spaghetti graph; `remove_binaries` to `remove_binary`; `graph_real_temperature` to real-temperature graphs; `interest_rate` (percent) divided by 100 for equipment fallbacks.
- Periods to scenario/period/time definitions; KPI constraints to KPI bounds (only rows with a filled Lowbound); `op_data` to `op_hours.csv` (`op_time` row); clusters and locations to the project structure; the JSON output of results is always stored.

# Known limitations and inconsistencies (be transparent)

Found while cross-checking the GUI, the user documentation, the JSON schema and the JSON→LUA parser against each other and against the Osmose engine documentation — useful to know before relying on a specific field:

1. **Equipment `Impact` is not yet applied.** The equipment-level `Impact1`/`Impact2` coefficients (Step 5) are always generated as `0` by the current parser, regardless of what you enter — only a background connector's `Impact` (Step 6) currently reaches the `impact` KPI/objective.
2. **Bare-module cost formula is a linearization, not the textbook power law.** As explained in Step 5, the *Capacity exponent* weights the fixed-vs-proportional split of the annualized cost, rather than being applied to a `size/size_ref` ratio at the engine level; the *Reference size* field is currently not used in the generated formula. The reported post-run KPI uses the full power law.
3. **`doROUND` (rounding of temperatures/enthalpies/mass flows) is currently hard-coded** by the API template (t=3, h=2, m=2, spaghetti=3) rather than taking the values you may set elsewhere in the schema.
4. Only **Utility**-type units get a non-zero annualized investment cost from their equipment list in the current parser; **Process**-type units always get `Cinv1 = Cinv2 = 0` regardless of what equipment you attach to them.
5. **GUI weight factors are not transmitted to the engine** for the five predefined objectives (the template uses engine defaults: TotalCost = opex + capex with weight 1); only reachable for the two "engine-level only" blended objectives (not exposed by the dropdown).
6. **KPI constraint rows without a Lowbound are not written to the engine**: an upper-bound-only constraint is probably ignored, and a Lowbound of exactly 0 may also be treated as empty by the template engine.
7. The blended `TotalCostWithImpact`-style objective generated by the API references `Layer_Impact['DefaultImpact']`, while the Osmose engine's own predefined objective of the same kind uses `Layer_Cost['DefaultImpact']` — worth double-checking against a real run if a blended objective with impact is used.
8. **Custom constraints (ET-level)** are declared in the schema (`custom_constraints`) but are not translated to engine equations by the reviewed parser.
9. **Field-name differences between documents**: heat-stream `dtmin` (used) vs `dtmin_contr` (syntax text); equipment properties directly on the object (used by the GUI/parser) vs inside a "properties" wrapper (seen in some reference files — if a wrapped ET is loaded this way, its equipment values may not be read and would fall back to defaults such as CAPEX 0).
10. **Documents in progress**: the engine's equipment-cost database pages and the mathematical formulation of storage are marked WIP/TODO in the Osmose documentation itself — the formulas documented in Step 5 and Step 2's storage note here are taken from the parser's actual generated code, which is authoritative for what PinchSmall runs today.
11. **Currency and unit conversion**: none. The user is responsible for consistent currency and consistent flow/price units throughout a project.
12. **Source snapshot date**: the reviewed frontend and API code, and the `user_doc.qmd` source, are a point-in-time snapshot; the live application may already differ (for example new fields or units). Trust what the user reports seeing on screen, and mention the difference if the assistant is unsure.
13. Several conceptual-workflow items (explanation check, exergy analysis report, process database) have no dedicated screen in the reviewed frontend — do not describe them as available GUI features.

# Validation checklist and troubleshooting

Use this list before the user presses "Run now", or when a run fails or gives a surprising result. Items are [DERIVED] from the rules above.

## Before running

1. Every ET of the perimeter is loaded at a location; the process ETs are "process" and the technologies to choose from are "utility".
2. Every unit connector with scope GLOBAL has a background connector of the exact same name in Resources or Products with the right direction (unit IN consumes a Resource, unit OUT produces a Product).
3. Every internal (CLUSTER) connector has a counterpart of the same name and opposite direction in another ET of the same cluster.
4. Flow units and cost units agree (kW with EUR/kWh; kg/h with EUR/kg; m3/h needs a price per m3).
5. Hot streams: T in >= T out and H in > H out; cold streams the reverse; constant-temperature streams have T in = T out with a non-zero enthalpy change.
6. dTmin per stream = half of the wanted approach temperature.
7. Every unit has its Process/Utility type set explicitly (an unset type is generated as Process). Process units: multiplier fixed (normally 1 to 1). Utility units: Maximum large enough to cover the demand (demand / reference size).
8. Each utility has at least one equipment with CAPEX, lifetime, F\_BM, exponent; interest rate as a fraction; project interest rate as a percent.
9. Every Resource has a price; every sold Product has a negative cost; emissions have a carbon price if applicable and an impact factor.
10. Background connectors have Min and Max bounds wide enough (otherwise the problem can be infeasible or forced to import nothing).
11. Objective is set (TotalCost = opex + full annualized capex in the reviewed version); KPI constraints have consistent units and both bounds filled.
12. Periods: number of elements of the operating-time file = sum of period lengths; occurrences consistent with the horizon.
13. One currency everywhere; no formula string without a leading "=" if a variable link is intended.

## Frequent symptoms

- **Infeasible or trivial solution** (nothing is installed): a Process unit demand cannot be served because a Resource has a Max bound of 0, a missing link between connector names, a utility Maximum too small, or a KPI upper bound too tight.
- **Investment cost seems ignored**: the objective is OperatingCost, Impact or MER (none includes investment); or the unit is a Process unit (no investment is generated for Process units); or the equipment has no CAPEX.
- **Environmental impact is zero**: no impact coefficient on the background connectors (equipment impact is not applied).
- **Unexpected huge unit**: reference size much smaller than the demand, so the multiplier is large and the linearized cost overestimates; or cost coefficient units mismatch.
- **Value not following a variable**: the formula does not start with "=".
- **Very different costs after changing the interest rate**: percent versus fraction confusion (project rate in percent, equipment rate as fraction).
- **Objective weight changes have no effect / constraint on impact not respected**: see the caveats above (weights not transmitted; KPI rows need a Lowbound).
- **Multi-period mismatch**: a per-period list of prices with a length different from the number of time steps.

# Frequently asked questions

**Where do I create a new technology?** There is no blank-ET wizard in "My Models". Add the "EmptyModel" ET to the project from "+ Add model", then add units with "+ Add Unit", or upload a JSON file to the library.

**Process or Utility?** Process = fixed requirement of the production (not optimized, must run). Utility = technology the optimizer may pick and size (also used internally for background connectors).

**What is dTmin and what should I type?** Half of the minimum approach temperature you accept between two matched streams; 5 °C for liquids (10 °C approach) is a common value in the examples, 2 °C for two-phase streams.

**How do I model a heat pump?** A cold constant-temperature stream at the evaporator temperature and a hot constant-temperature stream at the condenser temperature, plus an electricity connector equal to the condenser duty divided by the COP; a Utility unit with equipment and a maximum multiplier large enough (Example B).

**How do I model a sale of product?** A Product (direction IN in the background) with a negative cost in its KPI coefficients; the unit connector is OUT with the same name.

**What does "Add External" do?** Links the unit's connector to a Resource/Product of the project (scope GLOBAL).

**What is the difference between Cluster and Global scope?** Cluster: exchange between ETs of the same cluster (internal). Global: exchange with the market/infrastructure/environment.

**Can I have several prices (scenarios)?** Yes: add another named KPI set on the background connector (default key "default"), or use per-period lists for time-varying prices.

**How do I run a typical-day model?** "Edit periods": period length = time steps of the day, occurrences = number of such days; provide per-time-step vectors and an operating-time data file whose element count equals the sum of the period lengths.

**Which objective for a decarbonisation study?** Run TotalCost (opex + annualized capex) and Impact as separate runs and compare, or minimize TotalCost under a KPI constraint on impact (fill both bounds and check the result). A weight sweep for a Pareto front is not available through the GUI in the reviewed version. Only background connector impact is effective.

**Why does the investment cost differ from my quote at a different size?** The MILP uses a linear approximation around the reference size; choose the reference size near the expected optimum.

**Is the result reliable?** Data quality decides. Check mass and energy balances of the input data, units, and the limitations of [Known limitations and inconsistencies](#known-limitations-and-inconsistencies-be-transparent).

# Sources of this knowledge base

**Documentation (project website)**: `user_doc.qmd` — the PinchSmall GUI user documentation, current edition; PinchSmall workflow (foreground/background/environment, the 13 conceptual steps, KPI formula); process-integration models (ET preparation and sharing checklist); Osmose syntax reference (ET header, variables, units, connectors, heat streams, equipment, operating cost, custom constraints); connectors reference; energy technologies concept; process-unit definition; model calculation engines; cooling-tower mock-up (worked ET presentation).

**Reference data**: `CoolingTowerReference.json` (one ET); `InputData.json` (a full dairy problem with ten ETs and fourteen background connectors).

**Osmose engine documentation**: unit definition (`addUnit`: sizing, cost and impact coefficients, storage), thermal and mass streams, heat-and-mass optimization (sets, variables, constraints, heat cascade), objective functions, key performance indicators, project options, scenario/period/time, operational costs.

**Code**: frontend (screens, field labels, allowed values, defaults, data types) and API (JSON to LUA parser and templates). No credentials or configuration secrets are reproduced here.

*End of knowledge base.*
