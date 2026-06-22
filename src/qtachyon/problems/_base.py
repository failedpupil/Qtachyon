from abc import ABC, abstractmethod
from typing import List, Dict, Any
from qtachyon.core.spec import ProblemSpec, VariableSpec, ConstraintSpec, ObjectiveSpec

class QUBOProblem(ABC):
    def __init__(self, **kwargs):
        self.params = kwargs

    @abstractmethod
    def variables(self) -> List[VariableSpec]:
        """Return the variables specification for the problem."""
        pass

    @abstractmethod
    def objective(self) -> ObjectiveSpec:
        """Return the objective specification for the problem."""
        pass

    @abstractmethod
    def constraints(self) -> List[ConstraintSpec]:
        """Return the constraints specification for the problem."""
        pass

    @abstractmethod
    def default_penalty_regime(self) -> str:
        """Return the default penalty regime for this problem."""
        pass

    @abstractmethod
    def planted_instance(self, seed: int) -> Dict[str, Any]:
        """
        Generate parameters and ground-truth values for a planted instance.
        Returns a dict containing problem parameters and expected ground-truth variables.
        """
        pass

    def to_spec(self) -> ProblemSpec:
        """Convert the problem instance to a complete ProblemSpec."""
        domain_name = f"aerospace.{self.__class__.__name__.lower()}"
        # If class name has underscores, adjust accordingly
        class_name = self.__class__.__name__
        # Convert CamelCase to snake_case for domain
        import re
        snake = re.sub(r'(?<!^)(?=[A-Z])', '_', class_name).lower()
        domain_name = f"aerospace.{snake}"
        
        # Calculate expected number of binary variables
        expected_nvars = 0
        for var in self.variables():
            enc = var.encoding.lower()
            if enc == "one_hot":
                expected_nvars += (var.upper_bound - var.lower_bound + 1)
            elif enc == "binary":
                import math
                expected_nvars += math.ceil(math.log2(var.upper_bound - var.lower_bound + 1))
            elif enc in ("unary", "domain_wall"):
                expected_nvars += (var.upper_bound - var.lower_bound)
        
        # Add slack variables estimate
        # Since slacks are added per inequality constraint, we estimate them roughly or just use base nvars
        
        return ProblemSpec(
            name=f"{class_name} Instance",
            domain=domain_name,
            variables=self.variables(),
            objective=self.objective(),
            constraints=self.constraints(),
            penalty_regime=self.default_penalty_regime(),
            expected_nvars=expected_nvars,
            baseline_reference=self.planted_instance(seed=42).get("reference", {}),
            falsifiable_hypotheses=[
                "Optimal solution satisfies all constraints.",
                "Energy scale matches expected ground truth."
            ]
        )
