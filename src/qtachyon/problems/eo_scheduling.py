from typing import List, Dict, Any
from qtachyon.problems._base import QUBOProblem
from qtachyon.problems._registry import register
from qtachyon.core.spec import VariableSpec, ConstraintSpec, ObjectiveSpec

@register("aerospace.eo_scheduling")
class EOScheduling(QUBOProblem):
    """
    STATUS: SCAFFOLD.
    Reference: SN Computer Science 2025, DOI 10.1007/s42979-025-04252-2.
    
    Earth Observation satellite scheduling problem. Schedules image acquisitions
    to maximize priority value while satisfying conflict, transition time, and
    memory constraints.
    """
    
    def __init__(self, targets: int = 10, **kwargs):
        super().__init__(targets=targets, **kwargs)
        self.targets = int(targets)

    def variables(self) -> List[VariableSpec]:
        # Return a list of binary decision variables (1 if target scheduled, 0 otherwise)
        return [
            VariableSpec(name=f"x_{i}", encoding="binary", lower_bound=0, upper_bound=1)
            for i in range(self.targets)
        ]

    def objective(self) -> ObjectiveSpec:
        # Simple priority maximization objective
        linear = {f"x_{i}": -1.0 for i in range(self.targets)}
        return ObjectiveSpec(linear=linear, quadratic={}, constant=0.0)

    def constraints(self) -> List[ConstraintSpec]:
        # No-conflict constraint (toy version: target 0 and target 1 cannot both be scheduled)
        return [
            ConstraintSpec(
                name="conflict_0_1",
                relation="<=",
                lhs={"x_0": 1.0, "x_1": 1.0},
                rhs=1.0
            )
        ]

    def default_penalty_regime(self) -> str:
        return "quadratic_slack"

    def planted_instance(self, seed: int) -> Dict[str, Any]:
        # Planted instance stub returning a dummy reference solution
        return {
            "targets": self.targets,
            "reference": {f"x_{i}": 0 for i in range(self.targets)}
        }
