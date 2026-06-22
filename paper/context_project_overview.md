# qtachyon — Project Context Overview

> All facts in this document are extracted directly from source code and documentation
> files in `d:\qtachyon03`. Nothing is inferred or hallucinated.

## 1. Identity

- **Name**: qtachyon
- **Version**: 0.1.0 (alpha)
- **Tagline**: "Aerospace QUBO formulation, audited."
- **Author**: Lunethra Space
- **License**: GPL-3.0
- **Python requirement**: >= 3.11

## 2. Purpose

qtachyon is a Python toolkit for **formulating and auditing** Quadratic Unconstrained
Binary Optimization (QUBO) problems for aerospace applications. It is explicitly
**not a solver** and provides no `solve` CLI command. Classical baseline solvers
(Tabu, Simulated Annealing) exist solely inside `qtachyon.baseline` for computing
reference energies during auditing.

## 3. Four-Stage Pipeline

The toolkit operates as a four-stage pipeline, each stage consuming the previous
stage's artifact:

| Stage | Skill file | Input | Output |
|---|---|---|---|
| **Formulator** | `skills/qtachyon-formulator/SKILL.md` | User request | `qubo-problem-brief.md` |
| **Specifier** | `skills/qtachyon-problem-spec/SKILL.md` | `qubo-problem-brief.md` | `qubo-spec.md` |
| **Encoder** | `skills/qtachyon-encoder/SKILL.md` | `qubo-spec.md` | `qubo_build/` directory |
| **Inspector** | `skills/qtachyon-inspector-report/SKILL.md` | `qubo_build/` | `qubo-report.md` |

## 4. Architectural Principles (from README)

1. **Strictly Not a Solver** — no `solve` CLI command; baseline solvers exist only for auditing.
2. **Formulation Discipline** — standardized variable schemas (One-Hot, Binary, Unary, Domain-Wall) and constraint penalty regimes (Quadratic Slack, Slack-Free Exponential, Slack-Free Heaviside, Augmented Lagrangian).
3. **Adversarial Audit** — the inspector rejects or warns on ill-conditioned or un-embeddable QUBOs, checking minor-embedding feasibility and Lagrange multiplier balance.
4. **Reproducibility** — every compilation produces a standalone `builder.py` that recreates a bit-identical `Q.npz` matrix.

## 5. Dependencies (from pyproject.toml)

- dimod >= 0.12
- dwave-samplers >= 1.0
- dwave-system >= 1.20
- minorminer >= 0.2
- numpy >= 1.26
- scipy >= 1.11
- networkx >= 3.2
- matplotlib >= 3.8
- pydantic >= 2.5
- pyyaml >= 6.0
- typer >= 0.12
- rich >= 13.7

## 6. CLI Commands (from `src/qtachyon/cli/main.py`)

| Command | Description |
|---|---|
| `qtachyon catalogue` | Regenerate `docs/aerospace-problem-catalogue.md` from registered domains |
| `qtachyon build <domain>` | Compile a registered problem domain into `qubo_build/` |
| `qtachyon inspect <dir>` | Run adversarial audit and produce `qubo-report.md` |
| `qtachyon export <dir> --to <format>` | Export to dimod, qplib, lp, or graphml format |
| `qtachyon viz <Q.npz>` | Visualize sparsity, heatmap, or constraint graph |
| `qtachyon version` | Print version |

## 7. Source Lines of Code Summary

| Module | Files | Purpose |
|---|---|---|
| `core/` | spec.py, encoding.py, instance.py, penalty.py | Data models, variable encodings, QUBO instance, penalty builders |
| `encode/` | builder.py, lagrange.py | Spec-to-QUBO compiler, Lagrange multiplier estimator |
| `inspect/` | adversarial.py, embedding.py, stats.py | Adversarial audit, minor-embedding dry-run, matrix statistics |
| `problems/` | 7 problem files + base + registry | Aerospace problem catalogue with registry pattern |
| `baseline/` | reference.py | Classical solvers (SA, Tabu) for reference energies |
| `export/` | lp.py, qplib.py, graphml.py, dimod_native.py | Format exporters |
| `viz/` | sparsity.py, heatmap.py, constraint_graph.py | Visualization tools |
| `report/` | schema.py, markdown.py | Pydantic report schema and markdown generator |
| `synthesis/` | freeform.py | Free-form text-to-spec drafting |
| `cli/` | main.py | Typer CLI application |
