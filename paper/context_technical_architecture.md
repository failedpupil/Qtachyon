# qtachyon — Technical Architecture Context

> All facts extracted directly from source code in `d:\qtachyon03\src\qtachyon\`.

## 1. Core Data Models (`core/spec.py`)

All data models use Pydantic BaseModel for validation.

### VariableSpec
- `name: str` — variable identifier
- `encoding: str` — one of: `one_hot`, `binary`, `unary`, `domain_wall`
- `lower_bound: int` (default 0)
- `upper_bound: int` (default 1)
- `options: Dict[str, Any]`

### ConstraintSpec
- `name: str`
- `relation: str` — one of: `==`, `<=`, `>=`
- `lhs: Dict[str, float]` — variable weights on LHS
- `rhs: float`
- `weight: Optional[float]`
- `penalty_type: Optional[str]`

### ObjectiveSpec
- `linear: Dict[str, float]`
- `quadratic: Dict[str, float]` — keys formatted as `"var1*var2"`
- `constant: float`

### ProblemSpec
- `name: str`, `domain: str`
- `variables: List[VariableSpec]`
- `objective: ObjectiveSpec`
- `constraints: List[ConstraintSpec]`
- `penalty_regime: str` — one of: `quadratic_slack`, `slack_free_heaviside`, `slack_free_exponential`, `augmented_lagrangian`
- `expected_nvars: int`
- `baseline_reference: Dict[str, Any]`
- `falsifiable_hypotheses: List[str]`

## 2. Variable Encoding Schemes (`core/encoding.py`)

### One-Hot Encoding
- Maps integer x ∈ {L, ..., U} to K = U − L + 1 binary variables.
- x = L + Σᵢ i·yᵢ with constraint Σᵢ yᵢ = 1.

### Binary Encoding
- Maps to K = ⌈log₂(U − L + 1)⌉ binary variables.
- Last weight is adjusted so the representable range exactly covers [L, U].
- No encoding constraints needed.

### Unary Encoding
- Maps to K = U − L binary variables.
- x = L + Σᵢ yᵢ with ordering constraints yᵢ ≥ yᵢ₊₁.

### Domain Wall Encoding
- Representationally identical to Unary.
- Ordering violations penalized via 2-local quadratic terms: yᵢ₊₁(1 − yᵢ).
- Requires zero slack variables.

## 3. Constraint Penalty Regimes (`core/penalty.py`)

All penalty functions convert constraints into quadratic terms added to the QUBO objective.

### Quadratic Slack
- Converts inequality g(y) ≤ 0 to equality via binary slack: P = λ(g(y) + s)²
- Slack s is represented in adjusted binary encoding.
- Adds auxiliary slack variables.

### Slack-Free Exponential
- 2nd-order Taylor approximation: P = λ(βg(y) + β²g(y)²/2)
- No auxiliary variables needed.

### Slack-Free Heaviside
- P = λ(g(y)² + αg(y))
- Default α = 1.5.

### Augmented Lagrangian
- P = μg(y) + λg(y)²/2
- Default multiplier μ = 0.5.

### Lagrange Multiplier Estimation (`encode/lagrange.py`)
- Heuristic: 1.5 × Σ|objective coefficients|
- Minimum floor of 1.0 to avoid zero multipliers.

## 4. QUBOInstance Class (`core/instance.py`)

The compiled QUBO is stored as:
- `linear: Dict[str, float]` — diagonal coefficients
- `quadratic: Dict[Tuple[str, str], float]` — upper-triangular off-diagonal
- `offset: float` — constant energy offset
- `variable_map: Dict[str, List[str]]` — high-level → binary variable mapping
- `constraints_info: List[Dict]` — constraint metadata

Conversion methods:
- `to_bqm()` → dimod BinaryQuadraticModel
- `to_sparse()` → SciPy COO matrix (upper triangular or symmetric)
- `to_numpy()` → dense NumPy array

## 5. Encoder / Builder (`encode/builder.py`)

`build_from_spec(spec)` performs:
1. Process each VariableSpec encoding → substitution tables + encoding constraints.
2. Substitute linear objective terms through encoding.
3. Expand quadratic objective terms: coeff × (Σc₁ⱼy₁ⱼ + o₁)(Σc₂ₗy₂ₗ + o₂).
4. Process all constraints (spec + encoding) through selected penalty regime.
5. Merge penalty terms into total QUBO linear/quadratic/offset.
6. Return QUBOInstance.

`write_build_directory(dir, spec, instance)` serializes:
- `Q.npz` — sparse COO matrix
- `bqm.dimod` — serialized BQM
- `varmap.json` — variable encoding map
- `constraints.json` — constraint info
- `penalty_regime.json` — metadata
- `builder.py` — deterministic rebuild script

## 6. Adversarial Audit System (`inspect/`)

### Matrix Statistics (`stats.py`)
- `nnz(Q)` — count of non-zero entries
- `density(Q)` — fraction of non-zero upper-triangular entries
- `dynamic_range_db(Q)` — 20 × log₁₀(max/min) of non-zero absolute values

### Minor Embedding Dry-Run (`embedding.py`)
- Builds source graph from quadratic terms.
- Tests embedding on Pegasus M=4 (264 qubits) and Zephyr M=2 (336 qubits).
- Uses `minorminer.find_embedding` with configurable timeout.
- Reports: success/fail, max chain length, avg chain length, qubits used.

### Adversarial Auditor (`adversarial.py`)
Five verdict levels:
1. **PASS** — all checks pass.
2. **WARN-tune-penalties** — dynamic range > 60 dB or multiplier imbalance.
3. **WARN-embedding-risk** — embedding failed or chain length > 5.
4. **FAIL-infeasible** — reference solution violates constraints.
5. **FAIL-degenerate** — Lagrange multiplier ratio > 10× or < 0.1× of objective scale.

Checks performed:
- Dynamic range threshold (60 dB limit).
- Lagrange multiplier balance (75%–150% of objective scale, 10× boundary for FAIL).
- Embedding feasibility on Pegasus and Zephyr.
- Feasibility witness validation against constraints.

## 7. Baseline Solvers (`baseline/reference.py`)

- **Simulated Annealing** — via `dwave.samplers.SimulatedAnnealingSampler`
- **Tabu Search** — via `dwave.samplers.TabuSampler`
- Both run with configurable `num_reads` (default 100).
- Returns best energy per sampler + overall best.
- `evaluate_energy_decomposition()` decomposes sample energy into objective + per-constraint penalty.

## 8. Export Formats (`export/`)

| Format | File | Description |
|---|---|---|
| CPLEX LP | `lp.py` | Standard LP with `[...] / 2` quadratic block |
| QPLIB | `qplib.py` | Zuse QPLIB format for binary QP |
| GraphML | `graphml.py` | Interaction network graph |
| dimod native | `dimod_native.py` | dimod serialization |

## 9. Visualization (`viz/`)

- `plot_sparsity(Q, path)` — sparsity pattern plot
- `plot_heatmap(Q, path)` — coefficient heatmap
- `plot_constraint_graph(quadratic, vars, path)` — interaction network

## 10. Test Suite

| Test file | What it verifies |
|---|---|
| `test_core_spec.py` | Pydantic model instantiation, all 4 encodings, all 4 penalty regimes |
| `test_encode_builder.py` | Spec-to-instance compilation |
| `test_export_roundtrip.py` | Export format correctness |
| `test_inspect_adversarial.py` | Adversarial verdict for known-bad QUBO (10.5× multiplier → FAIL-degenerate) |
| `test_no_solver_smoke.py` | Forbidden solver tokens absent outside `baseline/` |
| `test_problems_formation_flying.py` | FormationFlying spec, planted instance, all 4 penalty regimes (23 or 15 vars) |
