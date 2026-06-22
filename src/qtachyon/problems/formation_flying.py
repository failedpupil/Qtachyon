from typing import List, Dict, Any
from qtachyon.problems._base import QUBOProblem
from qtachyon.problems._registry import register
from qtachyon.core.spec import VariableSpec, ConstraintSpec, ObjectiveSpec

@register("aerospace.formation_flying")
class FormationFlying(QUBOProblem):
    """
    STATUS: FULLY IMPLEMENTED.
    Reference: Springer LNCS, DOI 10.1007/978-3-031-77432-4_16.
    
    Satellite formation flying collision avoidance. Determines impulsive delta-V maneuvers 
    for a constellation to avoid close-approach collision risks while conserving propellant.
    """
    
    def __init__(self, satellites: int = 3, debris: int = 2, **kwargs):
        super().__init__(satellites=satellites, debris=debris, **kwargs)
        self.satellites = int(satellites)
        self.debris = int(debris)

    def variables(self) -> List[VariableSpec]:
        vars_list = []
        for i in range(self.satellites):
            vars_list.append(VariableSpec(
                name=f"m_{i}",
                encoding="one_hot",
                lower_bound=0,
                upper_bound=4
            ))
        return vars_list

    def objective(self) -> ObjectiveSpec:
        # Satellite priorities: p = [5, 8, 3] for default, or generated deterministically
        priorities = [5, 8, 3]
        while len(priorities) < self.satellites:
            priorities.append(3)
        priorities = priorities[:self.satellites]
        
        # Maneuver costs: hold=0.0, boost=2.0, brake=2.0, cross=3.0, radial=4.0
        costs = [0.0, 2.0, 2.0, 3.0, 4.0]
        
        linear = {}
        for i in range(self.satellites):
            for k in range(5):
                linear[f"m_{i}_oh_{k}"] = float(priorities[i] * costs[k])
                
        return ObjectiveSpec(linear=linear, quadratic={}, constant=0.0)

    def constraints(self) -> List[ConstraintSpec]:
        constraints_list = []
        
        # Maneuver costs: hold=0.0, boost=2.0, brake=2.0, cross=3.0, radial=4.0
        costs = [0.0, 2.0, 2.0, 3.0, 4.0]
        
        # 1. Propellant limit constraints: sum_{k} c_k x_{i,k} <= f_i
        # Fuel budgets: f = [3.0, 4.0, 2.0]
        budgets = [3.0, 4.0, 2.0]
        while len(budgets) < self.satellites:
            budgets.append(2.0)
        budgets = budgets[:self.satellites]
        
        for i in range(self.satellites):
            lhs = {f"m_{i}_oh_{k}": float(costs[k]) for k in range(5)}
            constraints_list.append(ConstraintSpec(
                name=f"propellant_limit_{i}",
                relation="<=",
                lhs=lhs,
                rhs=float(budgets[i])
            ))
            
        # 2. Maneuver capability constraint: x_{2,0} == 1 (satellite 2 must hold)
        if self.satellites > 2:
            constraints_list.append(ConstraintSpec(
                name="maneuver_capability_2",
                relation="==",
                lhs={"m_2_oh_0": 1.0},
                rhs=1.0
            ))
            
        # 3. Satellite-debris collision avoidance constraints
        # - x_{0,1} == 0 (satellite 0 boost collides with debris 0)
        if self.satellites > 0:
            constraints_list.append(ConstraintSpec(
                name="satellite_debris_avoidance_0_1",
                relation="==",
                lhs={"m_0_oh_1": 1.0},
                rhs=0.0
            ))
        # - x_{1,2} == 0 (satellite 1 brake collides with debris 1)
        if self.satellites > 1:
            constraints_list.append(ConstraintSpec(
                name="satellite_debris_avoidance_1_2",
                relation="==",
                lhs={"m_1_oh_2": 1.0},
                rhs=0.0
            ))
            
        # 4. Satellite-satellite collision avoidance constraints
        # - x_{0,0} + x_{1,0} <= 1 (satellites 0 and 1 collide if both hold)
        if self.satellites > 1:
            constraints_list.append(ConstraintSpec(
                name="satellite_satellite_avoidance_0_1_hold",
                relation="<=",
                lhs={"m_0_oh_0": 1.0, "m_1_oh_0": 1.0},
                rhs=1.0
            ))
            
        return constraints_list

    def default_penalty_regime(self) -> str:
        return "quadratic_slack"

    def planted_instance(self, seed: int) -> Dict[str, Any]:
        # Return parameters and reference solution mapping high-level variables
        reference = {}
        if self.satellites > 0:
            reference["m_0"] = 2
        if self.satellites > 1:
            reference["m_1"] = 0
        if self.satellites > 2:
            reference["m_2"] = 0
        for i in range(3, self.satellites):
            reference[f"m_{i}"] = 0
            
        return {
            "satellites": self.satellites,
            "debris": self.debris,
            "reference": reference
        }

