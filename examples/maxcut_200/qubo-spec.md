# QUBO Specification: Max-Cut-200

STATUS: IMPROVISED - no registered formulation matched

Source brief: `qubo-problem-brief.md`

## 1. Problem Identity

- Name: `Max-Cut-200`
- Domain: `improvised.graph.max_cut`
- Optimization sense: QUBO minimization equivalent of Max-Cut maximization
- Vertex set: `V = {0, 1, ..., 199}`
- Required instance data: an undirected graph edge set `E` over `V`
- Edge weights: `w_ij > 0`; if omitted, use `w_ij = 1.0`

The spec is locked for the 200-variable Max-Cut formulation. A concrete build still requires graph topology, either as an edge list or as a deterministic graph generation rule.

## 2. Variables

For every vertex `i in {0, 1, ..., 199}`, define:

| Variable | Encoding | Lower bound | Upper bound | Meaning |
|---|---:|---:|---:|---|
| `x_i` | `binary` | 0 | 1 | Partition assignment for vertex `i` |

Interpretation:

- `x_i = 0`: vertex `i` is assigned to partition A.
- `x_i = 1`: vertex `i` is assigned to partition B.

Expanded variable declarations for the encoder:

```text
VariableSpec(name="x_0",   encoding="binary", lower_bound=0, upper_bound=1)
VariableSpec(name="x_1",   encoding="binary", lower_bound=0, upper_bound=1)
...
VariableSpec(name="x_199", encoding="binary", lower_bound=0, upper_bound=1)
```

Expected encoded binary variable count: `200`.

With the current encoder, each high-level binary variable `x_i` maps to one physical binary variable `x_i_bin_0`.

## 3. Instance Input Contract

The graph must satisfy all of the following before encoding:

- `E` contains unordered pairs `(i, j)` with `0 <= i < j <= 199`.
- No self-loops are allowed.
- Duplicate edges must be merged before coefficient generation.
- If duplicate weighted edges are supplied, their weights should be summed into one weight.
- If no weight is supplied for an edge, use weight `1.0`.
- Negative edge weights are out of scope for this spec and should be rejected or reviewed before build.

If no edge list or deterministic graph generation rule is supplied, the encoder stage should stop and request the graph data.

## 4. Objective

For each edge `(i, j) in E`, an edge is cut exactly when `x_i != x_j`.

Cut contribution:

```text
w_ij * (x_i + x_j - 2*x_i*x_j)
```

Max-Cut objective:

```text
maximize cut(x) = sum_{(i,j) in E} w_ij * (x_i + x_j - 2*x_i*x_j)
```

QUBO minimization objective:

```text
minimize energy(x) = sum_{(i,j) in E} w_ij * (2*x_i*x_j - x_i - x_j)
```

Therefore:

```text
energy(x) = -cut(x)
```

## 5. Coefficient Construction

The objective has constant term:

```text
constant = 0.0
```

For each vertex `i`, the linear coefficient is:

```text
linear["x_i"] = -sum_{j : (min(i,j), max(i,j)) in E} w_ij
```

For each edge `(i, j)` with `i < j`, the quadratic coefficient is:

```text
quadratic["x_i*x_j"] = 2*w_ij
```

All unspecified linear and quadratic coefficients are zero.

Sparse matrix convention for `Q.npz`:

- Diagonal entry `Q[i,i]` stores `linear["x_i"]` after encoding.
- Upper-triangular off-diagonal entry `Q[i,j]`, `i < j`, stores `quadratic["x_i*x_j"]`.
- The energy is evaluated as `sum_i Q[i,i]*x_i + sum_{i<j} Q[i,j]*x_i*x_j`.

## 6. Constraints

No explicit constraints are present.

```text
constraints = []
```

Max-Cut is naturally unconstrained after binary partition variables are defined.

## 7. Penalty Regime

```text
penalty_regime = "none"
```

No penalty multipliers are required because there are no equality or inequality constraints.

## 8. Reference Baselines

These baselines are for formulation verification. They are not default production instances unless explicitly selected.

### Empty Graph

- Graph: `V = {0, ..., 199}`, `E = {}`
- Expected coefficients: all linear and quadratic coefficients are zero
- Expected minimum energy: `0.0`
- Every assignment is optimal

### Single Edge Sanity Check

- Graph: `E = {(0, 1)}`, `w_01 = 1.0`
- Coefficients: `linear["x_0"] = -1`, `linear["x_1"] = -1`, `quadratic["x_0*x_1"] = 2`
- Assignments with `x_0 != x_1` have energy `-1`
- Assignments with `x_0 == x_1` have energy `0`
- Expected minimum energy: `-1`

### Triangle Sanity Check

- Graph: `E = {(0,1), (1,2), (0,2)}`, unit weights
- Maximum cut: `2`
- Expected minimum energy: `-2`

### Complete Graph Stress Check

- Graph: complete graph `K_200`, unit weights
- Number of edges: `19900`
- Each linear coefficient: `-199`
- Each edge quadratic coefficient: `2`
- Maximum cut: `floor(200^2 / 4) = 10000`
- Expected minimum energy: `-10000`

## 9. Falsifiable Hypotheses

- The encoded QUBO contains exactly 200 physical binary variables for the 200 high-level binary partition variables.
- For any valid graph instance and any binary assignment `x`, the QUBO energy equals the negative cut weight: `energy(x) = -cut(x)`.
- Ground states of the QUBO correspond exactly to maximum-cut partitions of the supplied graph.
- The model has no constraint penalties, no slack variables, and no auxiliary variables beyond the one binary encoding bit for each `x_i`.
- For the complete graph `K_200` with unit weights, the minimum energy is exactly `-10000`.

## 10. Encoder Readiness

This spec is ready for encoding only after graph topology is supplied. Acceptable next-step inputs include:

- A concrete edge list over vertices `0` through `199`.
- A deterministic generation rule, for example `fast_gnp_random_graph(200, p, seed=s)`.
- A named graph family, for example `K_200`, with enough detail to derive all edges.

Do not infer a graph silently at the encoder stage.
