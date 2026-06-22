---
name: qtachyon-encoder
description: Use this skill to build a QUBO instance from a qubo-spec.md. Emits a reproducible qubo_build/ directory containing a deterministic builder.py, a serialized BQM, a sparse Q-matrix, and verification artifacts.
---

# qtachyon-encoder Skill

Build and compile the QUBO instance from spec.

## Inputs
- `qubo-spec.md`

## Outputs
- `qubo_build/` directory containing:
  - `builder.py` (rebuilds bit-identical Q.npz)
  - `bqm.dimod` (serialized BQM)
  - `Q.npz` (sparse matrix)
  - `varmap.json` (variable encoding map)
  - `constraints.json` (constraint coefficients and weights)
  - `penalty_regime.json` (metadata and objective scale)

## What It Refuses to Do
- Refuses to write inline custom builders that bypass `qtachyon.encode.builder.build_from_spec`.
- Refuses to build if constraints or variable boundaries are missing.

## Tooling Hand-off
- Calls `qtachyon.encode.builder.build_from_spec`.
- Calls `qtachyon.encode.builder.write_build_directory`.

## Behavior and Pause Point
1. Parse the `qubo-spec.md` structure.
2. Call encoder builders to perform variable substitutions, penalty expansion, and matrix compilation.
3. Serialize the output files inside the `qubo_build/` folder.
4. Pause here and return control to the user to review the build artifacts.
