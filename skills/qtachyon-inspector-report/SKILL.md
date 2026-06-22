---
name: qtachyon-inspector-report
description: Use this skill to audit a built QUBO and produce an adversarial report. Inspects density, dynamic range, Lagrange multiplier balance, embedding feasibility on Pegasus/Zephyr (minorminer dry-run, no QPU), and feasibility witnesses. Refuses to bless bad QUBOs.
---

# qtachyon-inspector-report Skill

Adversarially audit a built QUBO matrix.

## Inputs
- `qubo_build/` directory

## Outputs
- `qubo-report.md`
- `qubo_build/outputs/verification.json`
- `qubo_build/outputs/energy_decomposition.csv`
- `qubo_build/outputs/baseline.json`

## What It Refuses to Do
- Refuses to connect to any active physical QPU.
- Refuses to soften warnings about bad scaling, Lagrange imbalance, or high embedding risk.

## Tooling Hand-off
- Calls `qtachyon.inspect.*` methods.
- Calls `qtachyon.baseline.reference.compute_reference_energies` (strictly for reference ground truth).

## Behavior and Pause Point
1. Audit matrix conditioning, density, and dynamic range.
2. Run minor embedding checks.
3. Solve classically using baseline Simulated Annealing/Tabu samplers to retrieve ground-truth baseline references.
4. Calculate energy decompositions.
5. Save results to the output report files.
6. Pause here and return control to the user.
