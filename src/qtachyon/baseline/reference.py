from typing import Dict, Any, Tuple
import dimod

# Monkey patch numpy for compatibility with older dwave-samplers
import numpy as np
import numpy.random.bit_generator
if not hasattr(numpy.random.bit_generator, "SeedlessSequence"):
    if hasattr(numpy.random, "SeedSequence"):
        numpy.random.bit_generator.SeedlessSequence = numpy.random.SeedSequence
    elif hasattr(numpy.random.bit_generator, "SeedSequence"):
        numpy.random.bit_generator.SeedlessSequence = numpy.random.bit_generator.SeedSequence

# Under section 0 rules, neal and dwave-samplers may ONLY be imported inside this file
try:
    from dwave.samplers import TabuSampler, SimulatedAnnealingSampler
except ImportError:
    # Fallback to legacy imports if necessary
    try:
        from neal import SimulatedAnnealingSampler
    except ImportError:
        # Define mock fallback for environments without them installed
        class SimulatedAnnealingSampler:
            def sample(self, bqm, **kwargs):
                return dimod.ExactSolver().sample(bqm)
    try:
        from tabu import TabuSampler
    except ImportError:
        class TabuSampler:
            def sample(self, bqm, **kwargs):
                return dimod.ExactSolver().sample(bqm)

def compute_reference_energies(
    bqm: dimod.BinaryQuadraticModel,
    num_reads: int = 100
) -> Dict[str, Any]:
    """
    Compute reference energies using Simulated Annealing and Tabu search.
    Strictly for internal auditing use.
    """
    results = {}
    
    # 1. Run Simulated Annealing
    sa = SimulatedAnnealingSampler()
    sa_sampleset = sa.sample(bqm, num_reads=num_reads)
    best_sa = sa_sampleset.first
    results["simulated_annealing"] = {
        "energy": float(best_sa.energy),
        "sample": {k: int(v) for k, v in best_sa.sample.items()}
    }
    
    # 2. Run Tabu Search
    tabu = TabuSampler()
    tabu_sampleset = tabu.sample(bqm, num_reads=num_reads)
    best_tabu = tabu_sampleset.first
    results["tabu"] = {
        "energy": float(best_tabu.energy),
        "sample": {k: int(v) for k, v in best_tabu.sample.items()}
    }
    
    # Find the absolute best solution
    if results["simulated_annealing"]["energy"] <= results["tabu"]["energy"]:
        best_overall = results["simulated_annealing"]
        sampler_used = "simulated_annealing"
    else:
        best_overall = results["tabu"]
        sampler_used = "tabu"
        
    results["best_overall"] = {
        "energy": best_overall["energy"],
        "sample": best_overall["sample"],
        "sampler": sampler_used
    }
    
    return results

def evaluate_energy_decomposition(
    sample: Dict[str, int],
    objective_linear: Dict[str, float],
    objective_quadratic: Dict[Tuple[str, str], float],
    objective_constant: float,
    constraints_info: list
) -> Dict[str, Any]:
    """
    Decompose the energy of a sample into the objective energy and individual
    constraint penalty terms.
    """
    # 1. Calculate objective energy
    obj_energy = objective_constant
    for var, coeff in objective_linear.items():
        obj_energy += coeff * sample.get(var, 0)
    for (u, v), coeff in objective_quadratic.items():
        obj_energy += coeff * sample.get(u, 0) * sample.get(v, 0)
        
    # 2. Calculate penalty energies
    penalty_details = {}
    total_penalty = 0.0
    
    for c in constraints_info:
        # Evaluate the constraint lhs vs rhs in binary variables
        lhs_bin = c.get("lhs_bin", {})
        rhs_bin = c.get("rhs_bin", 0.0)
        relation = c.get("relation", "==")
        weight = c.get("weight", 0.0)
        
        # Evaluate binary LHS value
        lhs_val = sum(w * sample.get(var, 0) for var, w in lhs_bin.items())
        
        # Calculate violation
        violation = 0.0
        if relation == "==":
            violation = abs(lhs_val - rhs_bin)
        elif relation == "<=":
            violation = max(0.0, lhs_val - rhs_bin)
        elif relation == ">=":
            violation = max(0.0, rhs_bin - lhs_val)
            
        penalty_val = weight * (violation ** 2)
        penalty_details[c.get("name", "unnamed")] = float(penalty_val)
        total_penalty += penalty_val
        
    return {
        "objective_energy": float(obj_energy),
        "penalty_energies": penalty_details,
        "total_penalty": float(total_penalty),
        "total_energy": float(obj_energy + total_penalty)
    }
