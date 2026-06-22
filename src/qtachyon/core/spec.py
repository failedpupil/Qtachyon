from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

class VariableSpec(BaseModel):
    name: str
    encoding: str = Field(..., description="one_hot, binary, unary, or domain_wall")
    lower_bound: int = 0
    upper_bound: int = 1
    options: Dict[str, Any] = Field(default_factory=dict)

class ConstraintSpec(BaseModel):
    name: str
    relation: str = Field(..., description="==, <=, or >=")
    lhs: Dict[str, float] = Field(..., description="variable weights on LHS")
    rhs: float
    weight: Optional[float] = None
    penalty_type: Optional[str] = None

class ObjectiveSpec(BaseModel):
    linear: Dict[str, float] = Field(default_factory=dict)
    quadratic: Dict[str, float] = Field(default_factory=dict)  # Keys formatted as 'var1*var2'
    constant: float = 0.0

class ProblemSpec(BaseModel):
    name: str
    domain: str
    variables: List[VariableSpec] = Field(default_factory=list)
    objective: ObjectiveSpec = Field(default_factory=ObjectiveSpec)
    constraints: List[ConstraintSpec] = Field(default_factory=list)
    penalty_regime: str = Field("quadratic_slack", description="quadratic_slack, slack_free_heaviside, slack_free_exponential, or augmented_lagrangian")
    expected_nvars: int = 0
    baseline_reference: Dict[str, Any] = Field(default_factory=dict)
    falsifiable_hypotheses: List[str] = Field(default_factory=list)
