from typing import Dict, Any
from qtachyon.core.spec import ProblemSpec, VariableSpec, ConstraintSpec, ObjectiveSpec

def draft_spec_from_text(text: str) -> ProblemSpec:
    """
    Parse arbitrary user prose description and draft a ProblemSpec.
    This draft is always marked as IMPROVISED and needs user refinement.
    """
    # Low-overhead heuristic keyword checks
    lower_text = text.lower()
    
    # Improvised defaults
    name = "Improvised Spec"
    variables = [
        VariableSpec(name="x_0", encoding="binary", lower_bound=0, upper_bound=1),
        VariableSpec(name="x_1", encoding="binary", lower_bound=0, upper_bound=1)
    ]
    objective = ObjectiveSpec(linear={"x_0": 1.0, "x_1": -1.0}, quadratic={}, constant=0.0)
    constraints = [
        ConstraintSpec(
            name="improvised_limit_0",
            relation="<=",
            lhs={"x_0": 1.0, "x_1": 1.0},
            rhs=1.0
        )
    ]
    
    # Try to customize slightly based on text
    if "satellite" in lower_text:
        name = "Improvised Satellite Spec"
    elif "drone" in lower_text:
        name = "Improvised Drone Spec"
    elif "orbit" in lower_text or "fly" in lower_text:
        name = "Improvised Orbital Spec"
        
    return ProblemSpec(
        name=name,
        domain="improvised.freeform",
        variables=variables,
        objective=objective,
        constraints=constraints,
        penalty_regime="quadratic_slack",
        expected_nvars=2,
        baseline_reference={},
        falsifiable_hypotheses=[
            "IMPROVISED: Verify if x_0 and x_1 are correct variable mappings.",
            "IMPROVISED: Check if the objective function captures the intended cost."
        ]
    )
