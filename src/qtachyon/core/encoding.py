import math
from typing import Dict, List, Tuple, Any

def encode_one_hot(var_name: str, lower_bound: int, upper_bound: int) -> Tuple[Dict[str, float], float, List[Dict[str, Any]]]:
    """
    One-Hot encoding for integer variable.
    x = lower_bound + sum_{i=0}^{K-1} i * y_i
    Constraint: sum_{i=0}^{K-1} y_i = 1
    """
    K = upper_bound - lower_bound + 1
    bin_vars = [f"{var_name}_oh_{i}" for i in range(K)]
    
    linear_terms = {var: float(i) for i, var in enumerate(bin_vars)}
    offset = float(lower_bound)
    
    # Constraint: sum y_i = 1
    lhs = {var: 1.0 for var in bin_vars}
    constraints = [{
        "name": f"{var_name}_one_hot_sum",
        "relation": "==",
        "lhs": lhs,
        "rhs": 1.0
    }]
    
    return linear_terms, offset, constraints

def encode_binary(var_name: str, lower_bound: int, upper_bound: int) -> Tuple[Dict[str, float], float, List[Dict[str, Any]]]:
    """
    Adjusted Binary encoding for integer variable.
    x = lower_bound + sum_{i=0}^{K-1} w_i * y_i
    where w_i are binary powers, and the last weight is adjusted to fit the range exactly.
    """
    R = upper_bound - lower_bound
    if R == 0:
        return {}, float(lower_bound), []
    
    K = math.ceil(math.log2(R + 1))
    bin_vars = [f"{var_name}_bin_{i}" for i in range(K)]
    
    weights = []
    accum = 0
    for i in range(K - 1):
        w = 2 ** i
        weights.append(w)
        accum += w
    # Last weight is adjusted
    last_w = R - accum
    weights.append(last_w)
    
    linear_terms = {var: float(w) for var, w in zip(bin_vars, weights)}
    offset = float(lower_bound)
    
    return linear_terms, offset, []

def encode_unary(var_name: str, lower_bound: int, upper_bound: int) -> Tuple[Dict[str, float], float, List[Dict[str, Any]]]:
    """
    Unary encoding for integer variable.
    x = lower_bound + sum_{i=1}^{K} y_i
    Constraint: y_i >= y_{i+1} (or penalize y_{i+1}*(1-y_i) = 0)
    """
    K = upper_bound - lower_bound
    if K <= 0:
        return {}, float(lower_bound), []
        
    bin_vars = [f"{var_name}_un_{i}" for i in range(1, K + 1)]
    linear_terms = {var: 1.0 for var in bin_vars}
    offset = float(lower_bound)
    
    # We return the constraints as inequality constraints: y_{i} - y_{i+1} >= 0
    constraints = []
    for i in range(K - 1):
        constraints.append({
            "name": f"{var_name}_unary_order_{i}",
            "relation": ">=",
            "lhs": {bin_vars[i]: 1.0, bin_vars[i+1]: -1.0},
            "rhs": 0.0
        })
        
    return linear_terms, offset, constraints

def encode_domain_wall(var_name: str, lower_bound: int, upper_bound: int) -> Tuple[Dict[str, float], float, List[Dict[str, Any]]]:
    """
    Domain Wall encoding for integer variable.
    x = lower_bound + sum_{i=1}^{K} y_i
    Penalizes violations of y_i >= y_{i+1} via quadratic terms y_{i+1}*(1 - y_i)
    """
    # Domain wall is representationally the same as Unary, but its penalty is directly quadratic
    # without needing slacks. We can output standard unary representation and mark penalty_type as 'domain_wall'
    linear_terms, offset, constraints = encode_unary(var_name, lower_bound, upper_bound)
    for c in constraints:
        c["penalty_type"] = "domain_wall"
    return linear_terms, offset, constraints
