# qtachyon

**Aerospace QUBO formulation, audited.**

`v0.1.0 — alpha · Formulation toolkit · Not a solver`

> **Author:** Lunethra Space · **License:** GPL-3.0 · **Python:** ≥ 3.11

---

## What Is This?

qtachyon is a Python toolkit that helps you **formulate, encode, and audit** Quadratic Unconstrained Binary Optimization (QUBO) problems for aerospace applications.

It does **not** solve QUBOs. It does **not** connect to quantum hardware. Instead, it ensures your QUBO matrix is mathematically correct, well-conditioned, and embeddable — *before* you send it to a QPU.

```
User Problem → [Formulator] → [Specifier] → [Encoder] → [Inspector] → Audited QUBO
                     ↓              ↓             ↓             ↓
              problem-brief.md  qubo-spec.md  qubo_build/  qubo-report.md
```

---

## Installation

```bash
# Clone the repo
git clone <repo-url>
cd qtachyon

# Install in editable mode
pip install -e .

# Verify
qtachyon version
# → qtachyon v0.1.0
```

### Dependencies (auto-installed)

| Package | Purpose |
|---|---|
| `dimod` ≥ 0.12 | BQM data structure |
| `dwave-samplers` ≥ 1.0 | Simulated Annealing & Tabu (auditing only) |
| `minorminer` ≥ 0.2 | Minor-embedding dry-run |
| `numpy` ≥ 1.26, `scipy` ≥ 1.11 | Matrix operations |
| `networkx` ≥ 3.2 | Graph data structures |
| `pydantic` ≥ 2.5 | Validated data models |
| `typer` ≥ 0.12, `rich` ≥ 13.7 | CLI interface |

---

## Quickstart (5 minutes)

### Step 1 — Build a QUBO from a registered problem

qtachyon ships with 7 registered aerospace domains. The **formation flying** problem is fully implemented and ready to use out of the box:

```bash
qtachyon build aerospace.formation_flying --planted-seed 42
```

This generates a `qubo_build/` directory containing:

| File | What it is |
|---|---|
| `Q.npz` | Sparse QUBO matrix (SciPy COO format) |
| `bqm.dimod` | Serialized BinaryQuadraticModel |
| `varmap.json` | High-level → binary variable mapping |
| `constraints.json` | Constraint coefficients and weights |
| `penalty_regime.json` | Metadata: regime, objective scale, variable list |
| `builder.py` | Re-run this to recreate a **bit-identical** `Q.npz` |

### Step 2 — Audit the build

```bash
qtachyon inspect qubo_build/
```

This runs the **adversarial audit** and produces `qubo-report.md` with:
- Matrix statistics (size, density, dynamic range)
- Lagrange multiplier balance checks
- Minor-embedding dry-run on Pegasus and Zephyr topologies
- Classical baseline energy (Simulated Annealing + Tabu)
- Final verdict: `PASS`, `WARN-tune-penalties`, `WARN-embedding-risk`, `FAIL-infeasible`, or `FAIL-degenerate`

### Step 3 — Export to solver format

```bash
# CPLEX LP format
qtachyon export qubo_build/ --to lp

# Zuse QPLIB format
qtachyon export qubo_build/ --to qplib

# Interaction graph (GraphML)
qtachyon export qubo_build/ --to graphml

# dimod native
qtachyon export qubo_build/ --to dimod
```

### Step 4 — Visualize

```bash
# Sparsity pattern
qtachyon viz qubo_build/Q.npz --sparsity

# Coefficient heatmap
qtachyon viz qubo_build/Q.npz --heatmap

# Variable interaction graph
qtachyon viz qubo_build/Q.npz --constraint-graph
```

---

## The Four-Stage Pipeline

Each stage consumes the previous stage's artifact. **Filenames are the contract** — do not rename them.

| # | Stage | Input | Output | Description |
|---|---|---|---|---|
| 1 | **Formulator** | User request | `qubo-problem-brief.md` | Drafts informal problem brief |
| 2 | **Specifier** | `qubo-problem-brief.md` | `qubo-spec.md` | Locks variables, constraints, math |
| 3 | **Encoder** | `qubo-spec.md` | `qubo_build/` | Compiles to sparse Q matrix + BQM |
| 4 | **Inspector** | `qubo_build/` | `qubo-report.md` | Adversarial audit + embedding dry-run |

> **Pause-for-review rule:** Between every stage, review the output before proceeding to the next.

---

## Variable Encodings

When you define a problem, each integer variable `x ∈ {L, ..., U}` is mapped to binary variables using one of four schemes:

| Encoding | Binary vars needed | Constraints added | Best for |
|---|---|---|---|
| **One-Hot** | `U − L + 1` | 1 equality (Σyᵢ = 1) | Small discrete choices |
| **Binary** | `⌈log₂(U−L+1)⌉` | None | Large integer ranges |
| **Unary** | `U − L` | K−1 ordering (yᵢ ≥ yᵢ₊₁) | Moderate ranges, need adjacency |
| **Domain Wall** | `U − L` | None (2-local penalties) | Hardware-friendly alternative to Unary |

---

## Constraint Penalty Regimes

Constraints must be folded into the QUBO objective as penalty terms. Choose a regime when building:

| Regime | Formula | Adds slack vars? | Trade-off |
|---|---|---|---|
| **Quadratic Slack** | `λ(g(y) + s)²` | Yes | Exact, but more variables |
| **Slack-Free Exponential** | `λ(βg + β²g²/2)` | No | Fewer vars, approximate |
| **Slack-Free Heaviside** | `λ(g² + αg)` | No | Fewer vars, gradient signal |
| **Augmented Lagrangian** | `μg + λg²/2` | No | Iteratively refinable |

---

## Registered Aerospace Problems

| Domain | Status | Reference |
|---|---|---|
| `aerospace.formation_flying` | ✅ **Fully implemented** | Springer LNCS, DOI 10.1007/978-3-031-77432-4_16 |
| `aerospace.eo_scheduling` | 🔧 Scaffold | SN Comput. Sci. 2025, DOI 10.1007/s42979-025-04252-2 |
| `aerospace.drone_inspection` | 🔧 Scaffold | QUADRO, arXiv:2503.24301 |
| `aerospace.sensor_placement` | 🔧 Scaffold | Nakano & Uno, arXiv:2407.14747 |
| `aerospace.beam_steering` | 🆕 New formulation | Original — Lunethra Space |
| `aerospace.aeroelastic_modes` | 🆕 New formulation | Original — Lunethra Space |
| `aerospace.rcs_tracking` | 🆕 New formulation | Original — Lunethra Space |

> **To implement a new problem:** Create a class in `src/qtachyon/problems/`, inherit from `QUBOProblem`, implement `variables()`, `objective()`, `constraints()`, `default_penalty_regime()`, and `planted_instance()`, then decorate with `@register("your.domain.name")`.

---

## Worked Example: Max-Cut 200

A complete pipeline example is included in `examples/maxcut_200/`. It formulates a 200-variable Max-Cut problem on a G(200, 0.1) random graph:

| Artifact | File |
|---|---|
| Problem brief | `examples/maxcut_200/qubo-problem-brief.md` |
| Locked spec | `examples/maxcut_200/qubo-spec.md` |
| Compiled build | `examples/maxcut_200/qubo_build/` |
| Audit report | `examples/maxcut_200/qubo-report.md` |

**Key results from the audit:**
- 200 binary variables, 1949 edge couplers
- Matrix density: 0.107, dynamic range: 24.08 dB (well within 60 dB limit)
- Best classical energy: **−1282** (both SA and Tabu agree)
- Verdict: `WARN-embedding-risk` (Pegasus M=4 and Zephyr M=2 too small for 200-var graph)

---

## CLI Reference

| Command | What it does |
|---|---|
| `qtachyon build <domain>` | Compile a registered problem → `qubo_build/` |
| `qtachyon inspect <dir>` | Adversarial audit → `qubo-report.md` |
| `qtachyon export <dir> --to <fmt>` | Export to `lp`, `qplib`, `graphml`, or `dimod` |
| `qtachyon viz <Q.npz> --sparsity` | Sparsity pattern plot |
| `qtachyon viz <Q.npz> --heatmap` | Coefficient heatmap |
| `qtachyon viz <Q.npz> --constraint-graph` | Interaction network plot |
| `qtachyon catalogue` | Regenerate `docs/aerospace-problem-catalogue.md` |
| `qtachyon version` | Print version |

**Build options:**
```bash
qtachyon build aerospace.formation_flying \
    --planted-seed 42 \
    --out-dir qubo_build \
    --satellites 3 \
    --debris 2
```

---

## Repository Layout

```
qtachyon/
├── README.md                          ← You are here
├── AGENTS.md                          ← Agent skill routing rules
├── LICENSE                            ← GPL-3.0
├── pyproject.toml                     ← Package config & dependencies
│
├── src/qtachyon/                       ── FRAMEWORK ──
│   ├── core/                          ← Data models, encodings, penalties
│   │   ├── spec.py                       ProblemSpec, VariableSpec, etc.
│   │   ├── encoding.py                   One-Hot, Binary, Unary, Domain Wall
│   │   ├── instance.py                   QUBOInstance (to_bqm, to_sparse)
│   │   └── penalty.py                    4 penalty regime builders
│   ├── encode/                        ← Spec → QUBO compiler
│   │   ├── builder.py                    build_from_spec(), write_build_directory()
│   │   └── lagrange.py                   Multiplier estimation heuristic
│   ├── inspect/                       ← Adversarial audit system
│   │   ├── adversarial.py                Verdict engine (5 levels)
│   │   ├── embedding.py                  Pegasus/Zephyr dry-run
│   │   └── stats.py                      Dynamic range, density, nnz
│   ├── baseline/                      ← Classical solvers (auditing ONLY)
│   │   └── reference.py                  SA + Tabu samplers
│   ├── problems/                      ← Aerospace problem catalogue
│   │   ├── _base.py                      Abstract QUBOProblem class
│   │   ├── _registry.py                  @register() decorator & catalogue gen
│   │   ├── formation_flying.py           ✅ Fully implemented
│   │   ├── eo_scheduling.py              🔧 Scaffold
│   │   ├── drone_inspection.py           🔧 Scaffold
│   │   ├── sensor_placement.py           🔧 Scaffold
│   │   ├── beam_steering.py              🆕 New formulation
│   │   ├── aeroelastic_modes.py          🆕 New formulation
│   │   └── rcs_tracking.py              🆕 New formulation
│   ├── export/                        ← Format exporters (LP, QPLIB, GraphML, dimod)
│   ├── viz/                           ← Visualization (sparsity, heatmap, graph)
│   ├── report/                        ← Audit report schema & markdown gen
│   ├── synthesis/                     ← Free-form text → spec drafting
│   └── cli/                           ← Typer CLI (main.py)
│
├── skills/                             ── SKILL DEFINITIONS ──
│   ├── qtachyon-formulator/SKILL.md
│   ├── qtachyon-problem-spec/SKILL.md
│   ├── qtachyon-encoder/SKILL.md
│   └── qtachyon-inspector-report/SKILL.md
│
├── docs/                               ── DOCUMENTATION ──
│   ├── formulation-discipline.md      ← Encoding & penalty math reference
│   ├── aerospace-problem-catalogue.md ← Auto-generated from registry
│   └── using-with-*.md               ← IDE integration guides
│
├── examples/                           ── WORKED EXAMPLE ──
│   └── maxcut_200/                    ← Complete Max-Cut 200 pipeline output
│       ├── qubo-problem-brief.md
│       ├── qubo-spec.md
│       ├── qubo-report.md
│       └── qubo_build/                ← Q.npz, bqm.dimod, builder.py, etc.
│
└── paper/                              ── RESEARCH PAPER ──
    ├── context_*.md                   ← Source-verified context files
    ├── generate_research_paper.py     ← Paper generator script
    └── qtachyon_research_paper.docx   ← Publication-ready paper
```

---

## Architectural Principles

1. **Strictly Not a Solver** — No `solve` command. Baseline solvers exist only inside `qtachyon.baseline` for computing reference energies during auditing.
2. **Formulation Discipline** — Standardized variable schemas and constraint penalty regimes prevent poorly-scaled formulations.
3. **Adversarial Audit** — The inspector rejects or warns on ill-conditioned or un-embeddable QUBOs before they reach hardware.
4. **Reproducibility** — Every build produces a `builder.py` that recreates a bit-identical `Q.npz` on any clean system.

---

## License

GPL-3.0 — see [LICENSE](LICENSE) for details.
