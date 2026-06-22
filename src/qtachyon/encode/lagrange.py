from typing import Dict, Any, List
from qtachyon.core.spec import ProblemSpec

def estimate_multiplier(spec: ProblemSpec, constraint_idx: int) -> float:
    """
    Estimate a Lagrange multiplier for a constraint to ensure it is sufficiently
    penalized relative to the objective function scale.
    Follows heuristic scale: 1.5 * sum of absolute objective coefficients.
    """
    # Calculate objective scale
    obj = spec.objective
    scale = 0.0
    for v in obj.linear.values():
        scale += abs(v)
    for v in obj.quadratic.values():
        scale += abs(v)
    scale += abs(obj.constant)
    
    # Ensure a minimum scale to avoid zero multipliers
    scale = max(scale, 1.0)
    
    # Let's return 1.5 * scale as a solid heuristic
    return 1.5 * scale
