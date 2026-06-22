---
name: qtachyon-formulator
description: Use this skill when the user asks for a QUBO formulation of an aerospace optimization problem, or when they describe an optimization problem and want it cast as QUBO. Drafts an informal problem brief by consulting the aerospace registry.
---

# qtachyon-formulator Skill

Identify the optimization problem and draft an initial problem brief.

## Inputs
- User prose describing an optimization task.
- Optional reference papers, PDFs, or links in the workspace.

## Outputs
- `qubo-problem-brief.md`

## What It Refuses to Do
- Refuses to build the QUBO matrix or run solver checks without a brief.
- Refuses to proceed without verifying if a registered domain fits the request.

## Tooling Hand-off
- Consults `qtachyon.problems._registry` via `docs/aerospace-problem-catalogue.md`.
- Calls `qtachyon.synthesis.freeform.draft_spec_from_text` if no registered domain matches.

## Behavior and Pause Point
1. Read the user's description.
2. Check if it matches any domain in the problem registry.
3. If it matches, cite the reference paper/source in `qubo-problem-brief.md`.
4. If no registered domain matches, draft an improvised brief and add the header:
   `STATUS: IMPROVISED — no registered formulation matched`
5. Pause here and return control to the user to review the brief.
