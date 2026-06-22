import os
import json
import numpy as np
import scipy.sparse as sp
from typing import Dict, List, Tuple, Any
from collections import defaultdict
from qtachyon.core.spec import ProblemSpec
from qtachyon.core.instance import QUBOInstance
from qtachyon.core.encoding import (
    encode_one_hot,
    encode_binary,
    encode_unary,
    encode_domain_wall
)
from qtachyon.core.penalty import (
    build_quadratic_slack,
    build_slack_free_exponential,
    build_slack_free_heaviside,
    build_augmented_lagrangian
)
from qtachyon.encode.lagrange import estimate_multiplier

def build_from_spec(spec: ProblemSpec) -> QUBOInstance:
    """
    Compile a ProblemSpec into a QUBOInstance.
    """
    substitutions: Dict[str, Tuple[Dict[str, float], float]] = {}
    variable_map: Dict[str, List[str]] = {}
    constraints_info: List[Dict[str, Any]] = []
    
    # Store internal encoding constraints to build later
    encoding_constraints: List[Tuple[str, Dict[str, Any]]] = []
    
    # 1. Process variables and their encodings
    for var in spec.variables:
        enc = var.encoding.lower()
        if enc == "one_hot":
            lin, off, consts = encode_one_hot(var.name, var.lower_bound, var.upper_bound)
        elif enc == "binary":
            lin, off, consts = encode_binary(var.name, var.lower_bound, var.upper_bound)
        elif enc == "unary":
            lin, off, consts = encode_unary(var.name, var.lower_bound, var.upper_bound)
        elif enc == "domain_wall":
            lin, off, consts = encode_domain_wall(var.name, var.lower_bound, var.upper_bound)
        else:
            raise ValueError(f"Unknown encoding: {var.encoding}")
            
        substitutions[var.name] = (lin, off)
        variable_map[var.name] = list(lin.keys())
        
        for c in consts:
            encoding_constraints.append((var.name, c))
            
    # Initialize QUBO linear/quadratic/offset terms
    linear_total: Dict[str, float] = defaultdict(float)
    quadratic_total: Dict[Tuple[str, str], float] = defaultdict(float)
    offset_total = spec.objective.constant
    
    # 2. Substitute objective function
    # Linear objective terms
    for var, coeff in spec.objective.linear.items():
        if var not in substitutions:
            # If a variable is not defined in spec.variables, assume it is binary
            substitutions[var] = ({var: 1.0}, 0.0)
            variable_map[var] = [var]
        lin_expr, off_expr = substitutions[var]
        for b_var, b_coeff in lin_expr.items():
            linear_total[b_var] += coeff * b_coeff
        offset_total += coeff * off_expr
        
    # Quadratic objective terms
    for key, coeff in spec.objective.quadratic.items():
        if "*" in key:
            parts = key.split("*")
        elif "-" in key:
            parts = key.split("-")
        else:
            parts = [key, key]
            
        if len(parts) == 2:
            var1, var2 = parts[0].strip(), parts[1].strip()
        else:
            var1, var2 = key, key
            
        if var1 not in substitutions:
            substitutions[var1] = ({var1: 1.0}, 0.0)
            variable_map[var1] = [var1]
        if var2 not in substitutions:
            substitutions[var2] = ({var2: 1.0}, 0.0)
            variable_map[var2] = [var2]
            
        lin1, off1 = substitutions[var1]
        lin2, off2 = substitutions[var2]
        
        # Expand: coeff * (sum c1_j y1_j + o1) * (sum c2_l y2_l + o2)
        # Quad terms: sum_j sum_l coeff * c1_j * c2_l y1_j y2_l
        for y1_j, c1_j in lin1.items():
            for y2_l, c2_l in lin2.items():
                val = coeff * c1_j * c2_l
                if y1_j == y2_l:
                    # y^2 = y
                    linear_total[y1_j] += val
                else:
                    k = (y1_j, y2_l) if y1_j < y2_l else (y2_l, y1_j)
                    quadratic_total[k] += val
                    
        # Cross linear terms: coeff * o2 * sum c1_j y1_j
        for y1_j, c1_j in lin1.items():
            linear_total[y1_j] += coeff * off2 * c1_j
            
        # Cross linear terms: coeff * o1 * sum c2_l y2_l
        for y2_l, c2_l in lin2.items():
            linear_total[y2_l] += coeff * off1 * c2_l
            
        # Offset: coeff * o1 * o2
        offset_total += coeff * off1 * off2

    # 3. Process constraints (both spec and encoding constraints)
    all_constraints = []
    
    # Add spec constraints
    for c in spec.constraints:
        all_constraints.append((c.name, {
            "lhs": c.lhs,
            "rhs": c.rhs,
            "relation": c.relation,
            "weight": c.weight,
            "penalty_type": c.penalty_type
        }))
        
    # Add encoding constraints
    for var_name, c in encoding_constraints:
        all_constraints.append((c["name"], {
            "lhs": c["lhs"],
            "rhs": c["rhs"],
            "relation": c["relation"],
            "weight": None, # Will be estimated
            "penalty_type": c.get("penalty_type")
        }))
        
    # Build each constraint
    for idx, (c_name, c_data) in enumerate(all_constraints):
        lhs_raw = c_data["lhs"]
        rhs_raw = c_data["rhs"]
        relation = c_data["relation"]
        weight = c_data["weight"]
        penalty_type = c_data["penalty_type"]
        
        # Estimate weight if not provided
        if weight is None:
            weight = estimate_multiplier(spec, idx)
            
        # Substitute high-level variables in LHS
        lhs_bin = {}
        rhs_bin = rhs_raw
        
        for v_name, w in lhs_raw.items():
            if v_name not in substitutions:
                substitutions[v_name] = ({v_name: 1.0}, 0.0)
                variable_map[v_name] = [v_name]
            lin, off = substitutions[v_name]
            for b_var, b_coeff in lin.items():
                lhs_bin[b_var] = lhs_bin.get(b_var, 0.0) + w * b_coeff
            rhs_bin -= w * off
            
        # Build the penalty terms
        slack_vars = []
        
        # Check domain wall penalty type shortcut
        if penalty_type == "domain_wall":
            # Constraint is of the form y_i - y_{i+1} >= 0.
            # Domain wall uses standard y_{i+1}(1 - y_i) penalty
            # y_{i+1} - y_i * y_{i+1}
            # LHS contains y_i and y_{i+1} with weights 1.0 and -1.0. Let's find them
            vars_in_lhs = list(lhs_bin.keys())
            if len(vars_in_lhs) == 2:
                # Identify which is positive (y_i) and which is negative (y_{i+1})
                y_i = None
                y_ip1 = None
                for v, w in lhs_bin.items():
                    if w > 0:
                        y_i = v
                    elif w < 0:
                        y_ip1 = v
                if y_i and y_ip1:
                    lin_p = {y_ip1: weight}
                    k = (y_i, y_ip1) if y_i < y_ip1 else (y_ip1, y_i)
                    quad_p = {k: -weight}
                    off_p = 0.0
                else:
                    lin_p, quad_p, off_p, slack_vars = build_quadratic_slack(c_name, lhs_bin, rhs_bin, relation, weight)
            else:
                lin_p, quad_p, off_p, slack_vars = build_quadratic_slack(c_name, lhs_bin, rhs_bin, relation, weight)
        else:
            # Standard penalty regimes
            regime = spec.penalty_regime.lower()
            if regime == "quadratic_slack":
                lin_p, quad_p, off_p, slack_vars = build_quadratic_slack(c_name, lhs_bin, rhs_bin, relation, weight)
            elif regime == "slack_free_exponential":
                lin_p, quad_p, off_p = build_slack_free_exponential(lhs_bin, rhs_bin, relation, weight)
            elif regime == "slack_free_heaviside":
                lin_p, quad_p, off_p = build_slack_free_heaviside(lhs_bin, rhs_bin, relation, weight)
            elif regime == "augmented_lagrangian":
                lin_p, quad_p, off_p = build_augmented_lagrangian(lhs_bin, rhs_bin, relation, weight)
            else:
                # Default fallback
                lin_p, quad_p, off_p, slack_vars = build_quadratic_slack(c_name, lhs_bin, rhs_bin, relation, weight)
                
        # Merge penalty terms into total QUBO
        for v, val in lin_p.items():
            linear_total[v] += val
        for k, val in quad_p.items():
            quadratic_total[k] += val
        offset_total += off_p
        
        # Save constraint info
        constraints_info.append({
            "name": c_name,
            "relation": relation,
            "weight": weight,
            "slack_variables": slack_vars,
            "lhs": lhs_raw,
            "rhs": rhs_raw,
            "lhs_bin": lhs_bin,
            "rhs_bin": rhs_bin
        })
        
    return QUBOInstance(
        linear=dict(linear_total),
        quadratic=dict(quadratic_total),
        offset=offset_total,
        variable_map=variable_map,
        constraints_info=constraints_info
    )

def write_build_directory(
    output_dir: str,
    spec: ProblemSpec,
    instance: QUBOInstance
):
    """
    Serialize the QUBOInstance to a directory structure.
    Writes: builder.py, bqm.dimod, Q.npz, varmap.json, constraints.json, penalty_regime.json
    """
    os.makedirs(output_dir, exist_ok=True)
    
    # 1. Save Q.npz (sparse COO matrix)
    Q_sparse = instance.to_sparse(symmetric=False)
    sp.save_npz(os.path.join(output_dir, "Q.npz"), Q_sparse)
    
    # 2. Save bqm.dimod
    bqm = instance.to_bqm()
    with open(os.path.join(output_dir, "bqm.dimod"), "wb") as f:
        f.write(bqm.to_file().read())
        
    # 3. Save varmap.json
    with open(os.path.join(output_dir, "varmap.json"), "w") as f:
        json.dump(instance.variable_map, f, indent=4)
        
    # 4. Save constraints.json
    with open(os.path.join(output_dir, "constraints.json"), "w") as f:
        json.dump(instance.constraints_info, f, indent=4)
        
    # 5. Save penalty_regime.json
    obj_scale = 0.0
    for v in spec.objective.linear.values():
        obj_scale += abs(v)
    for v in spec.objective.quadratic.values():
        obj_scale += abs(v)
        
    penalty_info = {
        "regime": spec.penalty_regime,
        "offset": instance.offset,
        "objective_scale": float(obj_scale),
        "num_binary_variables": len(instance.binary_variables),
        "binary_variables": instance.binary_variables
    }
    with open(os.path.join(output_dir, "penalty_regime.json"), "w") as f:
        json.dump(penalty_info, f, indent=4)
        
    # 6. Generate deterministic builder.py
    # This must recreate the exact same Q.npz
    spec_dict = spec.model_dump()
    spec_repr = repr(spec_dict)
    
    builder_content = f"""# Deterministic builder generated by qtachyon
import os
import json
import numpy as np
import scipy.sparse as sp
from qtachyon.core import ProblemSpec
from qtachyon.encode.builder import build_from_spec, write_build_directory

spec_data = {spec_repr}

def rebuild():
    spec = ProblemSpec(**spec_data)
    instance = build_from_spec(spec)
    # Output to the same directory as this file
    out_dir = os.path.dirname(os.path.abspath(__file__))
    write_build_directory(out_dir, spec, instance)
    print("Rebuilt bit-identical QUBO artifacts in:", out_dir)

if __name__ == "__main__":
    rebuild()
"""
    with open(os.path.join(output_dir, "builder.py"), "w") as f:
        f.write(builder_content)
