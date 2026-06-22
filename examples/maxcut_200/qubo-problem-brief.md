STATUS: IMPROVISED - no registered formulation matched

# Problem Brief: Max-Cut with 200 Binary Variables

## Registry Check

The aerospace problem catalogue was checked before drafting this brief. Max-Cut is a general graph optimization problem and does not match any registered aerospace formulation in `docs/aerospace-problem-catalogue.md`.

## User Request

Build a QUBO formulation for the Max-Cut problem using 200 variables.

## Informal Problem Statement

Given an undirected graph `G = (V, E)` with `|V| = 200`, partition the vertices into two disjoint sets so that the number of edges crossing between the sets is maximized.

If edge weights are supplied, the objective should maximize the total cut weight. If no weights are supplied, use unit weights for every edge.

## Decision Variables

For each vertex `i in {0, 1, ..., 199}`, define one binary variable:

```text
x_i in {0, 1}
```

Interpretation:

- `x_i = 0`: vertex `i` is assigned to partition A.
- `x_i = 1`: vertex `i` is assigned to partition B.

This gives exactly 200 binary variables.

## Objective

For an edge `(i, j)`, the edge is cut when `x_i != x_j`. The binary expression for a cut edge is:

```text
x_i + x_j - 2 x_i x_j
```

For weighted Max-Cut with edge weight `w_ij`, maximize:

```text
sum_{(i,j) in E} w_ij * (x_i + x_j - 2 x_i x_j)
```

Since the downstream encoder expects a minimization QUBO, use the equivalent minimization objective:

```text
minimize sum_{(i,j) in E} w_ij * (2 x_i x_j - x_i - x_j)
```

For the unweighted case, set `w_ij = 1` for every edge.

## Constraints

Max-Cut is naturally unconstrained once the graph is specified. No feasibility constraints or penalty multipliers are required.

## Instance Data Needed Before Encoding

A concrete QUBO matrix requires the graph topology:

- Either provide an edge list over vertices `0` through `199`.
- Or provide a graph generation rule, such as Erdos-Renyi `G(200, p)`, a random regular graph, a complete graph, or another deterministic construction with a fixed seed.

Without this graph data, the formulation is valid but the exact QUBO coefficients cannot be finalized.

## Review Point

Please review this brief. If it looks right, tell me to `lock down the spec` and I will run the next skill, `qtachyon-problem-spec`, to produce `qubo-spec.md`.
