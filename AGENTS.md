# AGENTS.md

Cross-tool agent instructions for the qtachyon aerospace QUBO formulation workflow. Read by Antigravity, Cursor, Claude Code, and other IDEs that respect the `AGENTS.md` standard.

## Project Overview

This repository contains four chained skills for formulating and auditing aerospace QUBO models:

1. **Formulator** — `skills/qtachyon-formulator/SKILL.md` → produces `qubo-problem-brief.md`
2. **Specifier** — `skills/qtachyon-problem-spec/SKILL.md` → produces `qubo-spec.md`
3. **Encoder** — `skills/qtachyon-encoder/SKILL.md` → produces `qubo_build/` (serialized BQM, sparse Q-matrix, deterministic builder, and mappings)
4. **Auditor** — `skills/qtachyon-inspector-report/SKILL.md` → produces `qubo-report.md`

The skills chain via stable artifact filenames in the working directory. Filenames are the contract; do not rename them.

## When to Invoke Which Skill

| If the user says… | Invoke skill |
|---|---|
| "build a QUBO for…", "formulate as QUBO", "I have an optimization problem" | `qtachyon-formulator` |
| "lock down the spec", "write the spec", after a brief exists | `qtachyon-problem-spec` |
| "build it", "encode it", "produce the BQM" | `qtachyon-encoder` |
| "inspect this Q-matrix", "is this embeddable", "audit the build" | `qtachyon-inspector-report` |

## Pause-For-Review Rule

**CRITICAL RULE**: Between every skill execution, return control to the user for explicit review and feedback. Do not auto-run the next step in the pipeline without user confirmation.
