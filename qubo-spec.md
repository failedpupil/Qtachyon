# QUBO Specification: Satellite Constellation Collision Avoidance

**Domain**: `aerospace.formation_flying`

## Variables
- **`m_i`** (for $i \in \{0, 1, ..., N_{satellites}-1\}$): Integer representing the maneuver for satellite $i$.
  - **Encoding**: `one_hot`
  - **Lower Bound**: `0` (hold)
  - **Upper Bound**: `4` (radial)
  - Let $x_{i,k}$ denote the binary indicator that $m_i = k$.

*Expected number of binary variables*: For $N_{satellites} = 3$, we expect $3 \times 5 = 15$ binary variables before slack variables are added.

## Objective
Minimize the fuel expenditure weighted by the priority of the satellite.
- **Costs $c_k$**: `[0.0, 2.0, 2.0, 3.0, 4.0]` (hold, boost, brake, cross, radial)
- **Priorities $p_i$**: `[5, 8, 3]`

Linear coefficients for $x_{i,k}$ are given by $p_i \times c_k$.
Quadratic coefficients: None.
Constant: 0.0

## Constraints

1. **Propellant Limits** ($\le$)
   For each satellite $i$, the chosen maneuver cost must not exceed the fuel budget $f_i \in \{3.0, 4.0, 2.0\}$.
   $$ \sum_{k=0}^{4} c_k x_{i,k} \le f_i $$

2. **Maneuver Capability** ($=$)
   Satellite 2 must hold.
   $$ x_{2,0} = 1 $$

3. **Satellite-Debris Collision Avoidance** ($=$)
   - Satellite 0 cannot boost: $x_{0,1} = 0$
   - Satellite 1 cannot brake: $x_{1,2} = 0$

4. **Satellite-Satellite Collision Avoidance** ($\le$)
   - Satellites 0 and 1 collide if both hold:
   $$ x_{0,0} + x_{1,0} \le 1 $$

## Penalty Regime
**Regime**: `quadratic_slack`
This uses slack variables to convert inequalities into equality constraints, then squares them to penalize violations.

## Planted Instance / Reference Baseline
For $N_{satellites} = 3$ and $N_{debris} = 2$, the reference optimal solution is:
- `m_0 = 2` (brake)
- `m_1 = 0` (hold)
- `m_2 = 0` (hold)
