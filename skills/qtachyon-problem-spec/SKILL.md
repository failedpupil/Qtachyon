---
name: qtachyon-problem-spec
description: Use this skill to convert a QUBO problem brief into a falsifiable QUBO specification. Forces explicit variables, constraints (=, <=, >=), objective, penalty regime, and a planted-instance baseline.
---

# qtachyon-problem-spec Skill

Convert a problem brief into a structured, falsifiable specification.

## Inputs
- `qubo-problem-brief.md`

## Outputs
- `qubo-spec.md`

## What It Refuses to Do
- Refuses to write specifications for vague hypotheses.
- Refuses to accept variable definitions without clear upper/lower bounds.

## Tooling Hand-off
- Instantiates classes under `qtachyon.problems` to fetch variables and constraint structures.

## Behavior and Pause Point
1. Read the brief.
2. Formulate explicit variables, objective, and constraints.
3. Define the penalty regime (e.g. `quadratic_slack`, `slack_free_exponential`, etc.).
4. Generate the expected number of binary variables and reference baselines.
5. Save the output to `qubo-spec.md`.
6. Pause here and return control to the user to review the spec.
