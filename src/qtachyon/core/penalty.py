import math
from typing import Dict, List, Tuple, Any, Optional
from collections import defaultdict

def compute_quadratic_expansion(
    lhs: Dict[str, float],
    rhs: float,
    weight: float
) -> Tuple[Dict[str, float], Dict[Tuple[str, str], float], float]:
    """
    Expands weight * (sum_{i} w_i * y_i - rhs)^2 into:
    linear terms, quadratic terms, and constant offset.
    Note: y_i is binary, so y_i^2 = y_i.
    """
    linear = defaultdict(float)
    quadratic = defaultdict(float)
    offset = weight * (rhs ** 2)
    
    # Let constraint be sum_{i} w_i * y_i - rhs
    # Squared: sum_i w_i^2 y_i^2 + 2 sum_{i < j} w_i w_j y_i y_j - 2 rhs sum_i w_i y_i + rhs^2
    # Since y_i^2 = y_i, the diagonal terms become linear: w_i^2 y_i.
    # Total linear for y_i: weight * (w_i^2 - 2 * rhs * w_i)
    # Total quadratic for (y_i, y_j): weight * 2 * w_i * w_j
    
    vars_list = list(lhs.keys())
    for i, u in enumerate(vars_list):
        w_u = lhs[u]
        # Diagonal term (y_i^2 = y_i) + cross term with rhs
        lin_coeff = weight * (w_u ** 2 - 2 * rhs * w_u)
        linear[u] += lin_coeff
        
        for j in range(i + 1, len(vars_list)):
            v = vars_list[j]
            w_v = lhs[v]
            # Cross term
            quad_coeff = weight * 2.0 * w_u * w_v
            # Keep keys sorted
            key = (u, v) if u < v else (v, u)
            quadratic[key] += quad_coeff
            
    return dict(linear), dict(quadratic), offset

def build_quadratic_slack(
    constraint_name: str,
    lhs: Dict[str, float],
    rhs: float,
    relation: str,
    weight: float
) -> Tuple[Dict[str, float], Dict[Tuple[str, str], float], float, List[str]]:
    """
    Quadratic Slack penalty for inequality constraint.
    relation <=: lhs - rhs <= 0 => lhs + s - rhs = 0, where s >= 0
    relation >=: lhs - rhs >= 0 => rhs - lhs <= 0 => rhs - lhs + s = 0
    """
    if relation == "==":
        # No slack needed
        lin, quad, off = compute_quadratic_expansion(lhs, rhs, weight)
        return lin, quad, off, []
        
    # Standardize to lhs_std - rhs_std <= 0
    if relation == ">=":
        lhs_std = {k: -v for k, v in lhs.items()}
        rhs_std = -rhs
    else:
        lhs_std = lhs.copy()
        rhs_std = rhs
        
    # Estimate S_max (maximum value of rhs_std - lhs_std)
    # Minimum possible value of lhs_std occurs when we set positive variables to 0 and negative variables to 1.
    min_lhs = sum(v for v in lhs_std.values() if v < 0)
    S_max = max(0.0, rhs_std - min_lhs)
    
    if S_max <= 0:
        # Constraint is always satisfied, no slack variables needed
        return {}, {}, 0.0, []
        
    # Represent slack variable s in [0, S_max] using binary encoding
    R = int(math.ceil(S_max))
    if R == 0:
        return {}, {}, 0.0, []
        
    K = math.ceil(math.log2(R + 1))
    slack_vars = [f"{constraint_name}_slack_{j}" for j in range(K)]
    
    # Adjusted binary coefficients
    weights = []
    accum = 0
    for j in range(K - 1):
        w = 2 ** j
        weights.append(w)
        accum += w
    last_w = R - accum
    weights.append(last_w)
    
    # Combined LHS of the equality constraint: lhs_std + s - rhs_std = 0
    combined_lhs = lhs_std.copy()
    for var, w in zip(slack_vars, weights):
        combined_lhs[var] = float(w)
        
    lin, quad, off = compute_quadratic_expansion(combined_lhs, rhs_std, weight)
    return lin, quad, off, slack_vars

def build_slack_free_exponential(
    lhs: Dict[str, float],
    rhs: float,
    relation: str,
    weight: float,
    beta: float = 1.0
) -> Tuple[Dict[str, float], Dict[Tuple[str, str], float], float]:
    """
    Slack-free Exponential penalty using 2nd order Taylor approximation.
    For constraint h(y) <= 0:
    P(y) = weight * (beta * h(y) + 0.5 * beta^2 * h(y)^2)
    """
    if relation == "==":
        # Equality is always quadratic expansion
        return compute_quadratic_expansion(lhs, rhs, weight)
        
    # Standardize to h(y) <= 0
    if relation == ">=":
        h_lhs = {k: -v for k, v in lhs.items()}
        h_rhs = -rhs
    else:
        h_lhs = lhs.copy()
        h_rhs = rhs
        
    # h(y) = sum w_i y_i - h_rhs
    # First term: beta * h(y) = beta * sum w_i y_i - beta * h_rhs
    # Second term: 0.5 * beta^2 * h(y)^2
    
    # Compute quadratic expansion for h(y)^2
    lin_sq, quad_sq, off_sq = compute_quadratic_expansion(h_lhs, h_rhs, 1.0)
    
    # Multiply quadratic terms by 0.5 * beta^2 * weight
    coeff_sq = 0.5 * (beta ** 2) * weight
    
    linear = {var: val * coeff_sq for var, val in lin_sq.items()}
    quadratic = {k: v * coeff_sq for k, v in quad_sq.items()}
    offset = off_sq * coeff_sq
    
    # Add linear terms from beta * weight * h(y)
    coeff_lin = beta * weight
    for var, w_i in h_lhs.items():
        linear[var] += coeff_lin * w_i
    offset -= coeff_lin * h_rhs
    
    return linear, quadratic, offset

def build_slack_free_heaviside(
    lhs: Dict[str, float],
    rhs: float,
    relation: str,
    weight: float,
    alpha: float = 1.5
) -> Tuple[Dict[str, float], Dict[Tuple[str, str], float], float]:
    """
    Slack-free Heaviside step approximation.
    We approximate the penalty using (h(y))^2 + alpha * h(y), which penalizes violations.
    Similar to Exponential but uses different weighting ratios.
    """
    if relation == "==":
        return compute_quadratic_expansion(lhs, rhs, weight)
        
    # Standardize to h(y) <= 0
    if relation == ">=":
        h_lhs = {k: -v for k, v in lhs.items()}
        h_rhs = -rhs
    else:
        h_lhs = lhs.copy()
        h_rhs = rhs
        
    # Compute (h(y))^2 * weight
    lin_sq, quad_sq, off_sq = compute_quadratic_expansion(h_lhs, h_rhs, weight)
    
    # Add linear term alpha * weight * h(y)
    linear = lin_sq.copy()
    quadratic = quad_sq.copy()
    offset = off_sq
    
    coeff_lin = alpha * weight
    for var, w_i in h_lhs.items():
        linear[var] += coeff_lin * w_i
    offset -= coeff_lin * h_rhs
    
    return linear, quadratic, offset

def build_augmented_lagrangian(
    lhs: Dict[str, float],
    rhs: float,
    relation: str,
    weight: float,
    multiplier: float = 0.5
) -> Tuple[Dict[str, float], Dict[Tuple[str, str], float], float]:
    """
    Augmented Lagrangian penalty approximation.
    P(y) = multiplier * h(y) + 0.5 * weight * (h(y))^2
    """
    if relation == "==":
        # Equality is AL: multiplier * h(y) + 0.5 * weight * h(y)^2
        h_lhs = lhs
        h_rhs = rhs
    else:
        # Inequality h(y) <= 0
        if relation == ">=":
            h_lhs = {k: -v for k, v in lhs.items()}
            h_rhs = -rhs
        else:
            h_lhs = lhs.copy()
            h_rhs = rhs
            
    # Compute 0.5 * weight * (h(y))^2
    lin_sq, quad_sq, off_sq = compute_quadratic_expansion(h_lhs, h_rhs, 0.5 * weight)
    
    linear = lin_sq.copy()
    quadratic = quad_sq.copy()
    offset = off_sq
    
    # Add multiplier * h(y)
    for var, w_i in h_lhs.items():
        linear[var] += multiplier * w_i
    offset -= multiplier * h_rhs
    
    return linear, quadratic, offset
