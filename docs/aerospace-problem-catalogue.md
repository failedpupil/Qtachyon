# Aerospace Problem Catalogue

This catalogue is auto-generated from the registered QUBO problem formulations in qtachyon.

| Domain | Class Name | Status / Reference |
|---|---|---|
| `aerospace.aeroelastic_modes` | `AeroelasticModes` | STATUS: NEW FORMULATION — no published reference; original work by Lunethra Space. |
| `aerospace.beam_steering` | `BeamSteering` | STATUS: NEW FORMULATION — no published reference; original work by Lunethra Space. |
| `aerospace.drone_inspection` | `DroneInspection` | STATUS: SCAFFOLD. |
| `aerospace.eo_scheduling` | `EOScheduling` | STATUS: SCAFFOLD. |
| `aerospace.formation_flying` | `FormationFlying` | STATUS: FULLY IMPLEMENTED. |
| `aerospace.rcs_tracking` | `RCSTracking` | STATUS: NEW FORMULATION — no published reference; original work by Lunethra Space. |
| `aerospace.sensor_placement` | `SensorPlacement` | STATUS: SCAFFOLD. |

## Problem Details

### `aerospace.aeroelastic_modes` — AeroelasticModes

```text
STATUS: NEW FORMULATION — no published reference; original work by Lunethra Space.

Aeroelastic mode damping optimization. Formulates structural placement of dampers 
on aircraft wings to suppress flutter and aeroelastic resonance modes.
```

---

### `aerospace.beam_steering` — BeamSteering

```text
STATUS: NEW FORMULATION — no published reference; original work by Lunethra Space.

Phased-array beam steering. Selects discrete phase shifters for satellite antenna 
arrays to maximize gain in the target direction and minimize side-lobe levels.
```

---

### `aerospace.drone_inspection` — DroneInspection

```text
STATUS: SCAFFOLD.
Reference: QUADRO, arXiv:2503.24301.

Drone path inspection routing. Optimizes drone flight paths to inspect
aerospace structures while minimizing energy usage and battery limit violations.
```

---

### `aerospace.eo_scheduling` — EOScheduling

```text
STATUS: SCAFFOLD.
Reference: SN Computer Science 2025, DOI 10.1007/s42979-025-04252-2.

Earth Observation satellite scheduling problem. Schedules image acquisitions
to maximize priority value while satisfying conflict, transition time, and
memory constraints.
```

---

### `aerospace.formation_flying` — FormationFlying

```text
STATUS: FULLY IMPLEMENTED.
Reference: Springer LNCS, DOI 10.1007/978-3-031-77432-4_16.

Satellite formation flying collision avoidance. Determines impulsive delta-V maneuvers 
for a constellation to avoid close-approach collision risks while conserving propellant.
```

---

### `aerospace.rcs_tracking` — RCSTracking

```text
STATUS: NEW FORMULATION — no published reference; original work by Lunethra Space.

Reaction Control System (RCS) thruster allocation tracking. Optimizes thruster selection 
and pulse duration to track target spacecraft attitude trajectories while minimizing fuel.
```

---

### `aerospace.sensor_placement` — SensorPlacement

```text
STATUS: SCAFFOLD.
Reference: Nakano & Uno, arXiv:2407.14747.

Optimal sensor placement for aerospace structures. Places a budget of sensors 
on aircraft components to maximize damage observability and reconstruct structural loads.
```

---

