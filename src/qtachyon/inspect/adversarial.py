from typing import Dict, Any, List, Tuple
from qtachyon.core.instance import QUBOInstance

def audit_qubo(
    instance: QUBOInstance,
    objective_scale: float,
    embedding_results: Dict[str, Any],
    reference_solution: Dict[str, float] = None
) -> Tuple[str, List[str]]:
    """
    Audit the QUBO instance and return a final verdict and a list of audit findings.
    
    Verdicts:
    - PASS: All checks pass.
    - WARN-tune-penalties: High dynamic range or imbalanced multipliers.
    - WARN-embedding-risk: Large minor-embedding chain lengths.
    - FAIL-infeasible: Reference solution violates constraints.
    - FAIL-degenerate: Severe Lagrange multiplier imbalances (e.g. >= 10x).
    """
    findings = []
    verdict = "PASS"
    
    # 1. Conditioning / Dynamic Range Check
    Q = instance.to_numpy(symmetric=False)
    # Import statistics functions
    from qtachyon.inspect.stats import dynamic_range_db
    dr = dynamic_range_db(Q)
    if dr > 60.0:
        findings.append(f"High dynamic range detected: {dr:.2f} dB (exceeds 60 dB limit)")
        if verdict == "PASS":
            verdict = "WARN-tune-penalties"
            
    # 2. Lagrange Multiplier Balance Check (Glover et al. 2019)
    # Check each constraint multiplier against the objective scale
    for c in instance.constraints_info:
        weight = c.get("weight", 0.0)
        c_name = c.get("name", "unnamed")
        
        # Check if weight is 0
        if weight == 0.0:
            findings.append(f"Constraint {c_name} has zero multiplier weight")
            if verdict in ("PASS", "WARN-tune-penalties"):
                verdict = "WARN-tune-penalties"
            continue
            
        ratio = weight / max(objective_scale, 1e-6)
        if ratio > 10.0 or ratio < 0.1:
            findings.append(f"Constraint {c_name} multiplier ({weight:.2f}) is severely imbalanced (ratio {ratio:.2f}x of obj scale)")
            verdict = "FAIL-degenerate"
        elif ratio < 0.75 or ratio > 1.50:
            findings.append(f"Constraint {c_name} multiplier ({weight:.2f}) is outside 75%-150% band (ratio {ratio:.2f}x of obj scale)")
            if verdict not in ("FAIL-degenerate", "FAIL-infeasible"):
                verdict = "WARN-tune-penalties"
                
    # 3. Embedding Feasibility Check
    for topology, data in embedding_results.items():
        if not data.get("success", False):
            findings.append(f"Failed to find minor embedding on {topology}: {data.get('error', 'unknown error')}")
            if verdict not in ("FAIL-degenerate", "FAIL-infeasible"):
                verdict = "WARN-embedding-risk"
        else:
            max_chain = data.get("max_chain_length", 0)
            if max_chain > 5:
                findings.append(f"High embedding risk on {topology}: max chain length is {max_chain} (exceeds limit of 5)")
                if verdict not in ("FAIL-degenerate", "FAIL-infeasible", "WARN-tune-penalties"):
                    verdict = "WARN-embedding-risk"
                    
    # 4. Feasibility Witness check
    if reference_solution:
        # Check if the reference solution satisfies the constraints
        # Since variables might be high-level, we evaluate the constraint LHS vs RHS
        for c in instance.constraints_info:
            lhs = c.get("lhs", {})
            rhs = c.get("rhs", 0.0)
            relation = c.get("relation", "==")
            c_name = c.get("name", "unnamed")
            
            # Compute LHS value
            val = sum(lhs.get(var, 0.0) * float(reference_solution.get(var, 0.0)) for var in lhs)
            
            violated = False
            if relation == "==":
                if not abs(val - rhs) < 1e-4:
                    violated = True
            elif relation == "<=":
                if val - rhs > 1e-4:
                    violated = True
            elif relation == ">=":
                if rhs - val > 1e-4:
                    violated = True
                    
            if violated:
                findings.append(f"Reference solution violates constraint {c_name}: LHS={val:.2f}, RHS={rhs:.2f} ({relation})")
                verdict = "FAIL-infeasible"
                
    return verdict, findings
