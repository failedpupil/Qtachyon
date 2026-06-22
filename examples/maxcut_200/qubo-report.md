# QTACHYON ADVERSARIAL AUDIT REPORT

## Verdict

**WARN-embedding-risk**

The Max-Cut QUBO build is internally consistent and has acceptable coefficient scaling, but the dry-run minor embedding checks failed on the configured Pegasus and Zephyr target graphs. Do not submit this build to a QPU without further embedding work, target-size adjustment, graph decomposition, or a larger/current hardware topology check.

No physical QPU was contacted.

## Build Under Audit

- Build directory: `qubo_build/`
- Specification: `qubo-spec.md`
- Graph instance: `networkx.fast_gnp_random_graph(200, 0.1, seed=42)`
- Nodes: `200`
- Edges: `1949`
- Objective: unweighted Max-Cut as QUBO minimization
- Penalty regime: `none`
- Constraint count: `0`

## Matrix Statistics

| Metric | Value | Assessment |
|---|---:|---|
| Binary variables | `200` | Matches expected variable count |
| `Q` shape | `200 x 200` | Valid |
| Nonzero upper-triangular entries | `2149` | `200` diagonals + `1949` edge couplers |
| Upper-triangular density | `0.106915` | Sparse enough for this audit threshold |
| Dynamic range | `24.082400 dB` | Within the 60 dB warning threshold |
| Objective scale | `7796.0` | No penalty scaling required |
| Offset | `0.0` | Expected |

Degree-derived diagonal range:

- Minimum degree: `10`
- Maximum degree: `32`
- Average degree: `19.49`
- Diagonal coefficient range: `[-32.0, -10.0]`
- Unique nonzero edge-coupler coefficient: `[2.0]`

## Coefficient Consistency Checks

| Check | Result |
|---|---|
| 200 high-level variables map to 200 physical binary variables | PASS |
| Diagonal coefficient for each `x_i_bin_0` equals `-degree(i)` | PASS |
| Each graph edge has one upper-triangular coupler of `2.0` | PASS |
| No extra couplers beyond graph edges | PASS |
| `constraints.json` is empty | PASS |
| `penalty_regime.json` reports `none` | PASS |
| Baseline sample satisfies `energy = -cut_value` | PASS |

For the best reference sample:

- Cut value: `1282`
- Direct QUBO energy: `-1282.0`
- Reported objective energy: `-1282.0`
- Total penalty energy: `0.0`

## Minor-Embedding Dry Run

| Target topology | Status | Details |
|---|---|---|
| Pegasus | FAIL | Embedding failed or timed out |
| Zephyr | FAIL | Embedding failed or timed out |

This is the source of the final `WARN-embedding-risk` verdict. The matrix is not being marked hardware-ready under the configured dry-run topologies.

## Classical Reference Baseline

The inspector ran classical reference samplers through `qtachyon.baseline.reference.compute_reference_energies`.

| Sampler | Best energy |
|---|---:|
| Simulated annealing | `-1282.0` |
| Tabu | `-1282.0` |
| Best overall | `-1282.0` |

Both samplers found the same best energy. This is a useful baseline witness for this build, but it is not an exact proof of global optimality for the 200-variable Max-Cut instance.

## Output Artifacts

- `qubo_build/outputs/verification.json`
- `qubo_build/outputs/baseline.json`
- `qubo_build/outputs/energy_decomposition.csv`
- `qubo-report.md`

## Auditor Notes

- The formulation is clean for unconstrained Max-Cut: no slack variables, no Lagrange multipliers, and no feasibility penalties.
- Scaling is mild; the largest absolute nonzero coefficient is `32.0` and the smallest is `2.0` for off-diagonal couplers or `10.0` on diagonals in this particular graph.
- Embedding risk remains material. The failed Pegasus/Zephyr dry-runs should be treated as a real blocker for direct QPU execution under the configured target graphs.
