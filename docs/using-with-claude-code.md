# Using qtachyon with Claude Code

This guide outlines how to use the `qtachyon` skill chain within the **Claude Code** command-line environment.

## 1. Environment Set Up

Claude Code reads configuration and guidelines from the project's root files:
- `AGENTS.md`: Defines the trigger mappings for each step.
- `skills/`: Standardized location for all skill definitions.

Ensure you install the package locally:
```bash
pip install -e .
```

## 2. Interactive Workflow

When you ask Claude Code to formulate a problem, it will search the `AGENTS.md` and trigger the relevant `SKILL.md` block:

1. **Ask for formulation**:
   "Claude, build a QUBO for reaction control system attitude tracking."
   *Trigger*: `qtachyon-formulator` -> creates `qubo-problem-brief.md`.

2. **Refine parameters**:
   "Lock down the spec now."
   *Trigger*: `qtachyon-problem-spec` -> creates `qubo-spec.md`.

3. **Compile coefficients**:
   "Encode the BQM."
   *Trigger*: `qtachyon-encoder` -> generates `qubo_build/`.

4. **Run auditing**:
   "Audit the compiled matrix."
   *Trigger*: `qtachyon-inspector-report` -> generates `qubo-report.md`.
