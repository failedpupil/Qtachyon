# qtachyon — Aerospace Problem Catalogue Context

> All facts extracted directly from source files in `d:\qtachyon03\src\qtachyon\problems\`.

## Registered Problem Domains

qtachyon registers 7 aerospace problem domains via the `@register()` decorator
in `_registry.py`. Only **1 is fully implemented**; 3 are scaffolds with cited
references; 3 are new formulations by Lunethra Space.

### 1. FormationFlying — FULLY IMPLEMENTED
- **Domain**: `aerospace.formation_flying`
- **Source file**: `formation_flying.py` (131 lines)
- **Reference**: Springer LNCS, DOI 10.1007/978-3-031-77432-4_16
- **Description**: Satellite formation flying collision avoidance. Determines impulsive delta-V maneuvers for a constellation to avoid close-approach collision risks while conserving propellant.
- **Variables**: For each satellite i, a one-hot encoded variable m_i ∈ {0,1,2,3,4} representing 5 maneuver options: hold (0), boost (1), brake (2), cross-track (3), radial (4).
- **Default instance**: 3 satellites, 2 debris objects → 15 binary decision variables.
- **Costs**: hold=0.0, boost=2.0, brake=2.0, cross=3.0, radial=4.0, weighted by satellite priority [5, 8, 3].
- **Constraints**:
  - Propellant limits per satellite (inequality, ≤)
  - Maneuver capability (equality, satellite 2 must hold)
  - Satellite-debris collision avoidance (equality, certain maneuvers forbidden)
  - Satellite-satellite collision avoidance (inequality, ≤)
- **Planted reference**: m_0=2 (brake), m_1=0 (hold), m_2=0 (hold)
- **Penalty regime**: quadratic_slack (default)
- **Test-verified variable counts**: 23 (with slack) or 15 (slack-free regimes)

### 2. EOScheduling — SCAFFOLD
- **Domain**: `aerospace.eo_scheduling`
- **Source file**: `eo_scheduling.py` (53 lines)
- **Reference**: SN Computer Science 2025, DOI 10.1007/s42979-025-04252-2
- **Description**: Earth Observation satellite scheduling. Schedules image acquisitions to maximize priority value while satisfying conflict, transition time, and memory constraints.
- **Partially implemented**: Variables (binary per target), toy objective (−1 per target), one conflict constraint (target 0 vs target 1).

### 3. DroneInspection — SCAFFOLD
- **Domain**: `aerospace.drone_inspection`
- **Source file**: `drone_inspection.py` (33 lines)
- **Reference**: QUADRO, arXiv:2503.24301
- **Description**: Drone path inspection routing. Optimizes drone flight paths to inspect aerospace structures while minimizing energy usage and battery limit violations.
- **Status**: All methods raise `NotImplementedError`.

### 4. SensorPlacement — SCAFFOLD
- **Domain**: `aerospace.sensor_placement`
- **Source file**: `sensor_placement.py` (33 lines)
- **Reference**: Nakano & Uno, arXiv:2407.14747
- **Description**: Optimal sensor placement for aerospace structures. Places a budget of sensors on aircraft components to maximize damage observability and reconstruct structural loads.
- **Status**: All methods raise `NotImplementedError`.

### 5. BeamSteering — NEW FORMULATION
- **Domain**: `aerospace.beam_steering`
- **Source file**: `beam_steering.py` (32 lines)
- **Description**: Phased-array beam steering. Selects discrete phase shifters for satellite antenna arrays to maximize gain in the target direction and minimize side-lobe levels.
- **Attribution**: Original work by Lunethra Space (no published reference).
- **Status**: All methods raise `NotImplementedError`.

### 6. AeroelasticModes — NEW FORMULATION
- **Domain**: `aerospace.aeroelastic_modes`
- **Source file**: `aeroelastic_modes.py` (32 lines)
- **Description**: Aeroelastic mode damping optimization. Formulates structural placement of dampers on aircraft wings to suppress flutter and aeroelastic resonance modes.
- **Attribution**: Original work by Lunethra Space (no published reference).
- **Status**: All methods raise `NotImplementedError`.

### 7. RCSTracking — NEW FORMULATION
- **Domain**: `aerospace.rcs_tracking`
- **Source file**: `rcs_tracking.py` (32 lines)
- **Description**: Reaction Control System (RCS) thruster allocation tracking. Optimizes thruster selection and pulse duration to track target spacecraft attitude trajectories while minimizing fuel.
- **Attribution**: Original work by Lunethra Space (no published reference).
- **Status**: All methods raise `NotImplementedError`.

## Problem Base Class (`_base.py`)

The abstract `QUBOProblem` class enforces:
- `variables()` → List[VariableSpec]
- `objective()` → ObjectiveSpec
- `constraints()` → List[ConstraintSpec]
- `default_penalty_regime()` → str
- `planted_instance(seed)` → Dict (parameters + ground-truth reference)
- `to_spec()` → ProblemSpec (auto-generates domain name, calculates expected binary variable count)

## Max-Cut Case Study (from qubo-report.md)

A 200-variable Max-Cut problem was formulated and audited:
- **Graph**: networkx.fast_gnp_random_graph(200, 0.1, seed=42), 1949 edges
- **Variables**: 200 binary partition variables
- **Q matrix**: 200×200, density 0.107, dynamic range 24.08 dB
- **Constraints**: None (Max-Cut is naturally unconstrained)
- **Audit verdict**: WARN-embedding-risk (Pegasus and Zephyr embedding both failed/timed out)
- **Best classical energy**: −1282.0 (both SA and Tabu found same)
- **Verification**: energy = −cut_value confirmed for best sample
